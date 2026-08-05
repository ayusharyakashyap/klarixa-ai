import asyncio
import random
from datetime import datetime, timedelta
from typing import List
from models import Notification, Delivery, Channel
from db import get_session
from sqlmodel import select
from sqlalchemy import case

MAX_RETRIES = 3


async def send_to_provider(channel: Channel, to: str, message: str) -> bool:
    # Simulate a real provider call with random failures
    await asyncio.sleep(0.3)
    return random.random() > 0.2


async def process_notification(notification_id: int):
    session = get_session()
    notif = session.get(Notification, notification_id)
    if not notif:
        session.close()
        return
    notif.status = "processing"
    session.add(notif)
    session.commit()

    channels = (notif.channels or "email").split(",")
    all_sent = True
    for ch in channels:
        ch_enum = Channel(ch)
        # check if a delivery exists for this channel
        existing = session.exec(select(Delivery).where(Delivery.notification_id == notification_id, Delivery.channel == ch_enum)).first()
        if existing:
            delivery = existing
        else:
            delivery = Delivery(notification_id=notification_id, channel=ch_enum)
            session.add(delivery)
            session.commit()

        success = await send_to_provider(ch_enum, notif.user_id, notif.message or "")
        if success:
            delivery.status = "sent"
        else:
            delivery.status = "failed"
            delivery.attempt += 1
            delivery.last_error = "simulated failure"
            all_sent = False
            # schedule next attempt with exponential backoff
            backoff = min(60, 2 ** delivery.attempt)
            notif.next_attempt_at = datetime.utcnow() + timedelta(seconds=backoff)
        delivery.updated_at = datetime.utcnow()
        session.add(delivery)
        session.commit()

    notif.attempts += 1
    # determine final status
    if all_sent:
        notif.status = "sent"
        notif.next_attempt_at = None
    else:
        # if we've exhausted attempts across deliveries, mark failed
        max_attempts_reached = True
        deliveries = session.exec(select(Delivery).where(Delivery.notification_id == notification_id)).all()
        for d in deliveries:
            if d.attempt < MAX_RETRIES:
                max_attempts_reached = False
                break
        notif.status = "failed" if max_attempts_reached else "pending"
    session.add(notif)
    session.commit()
    session.close()


async def worker_loop(poll_interval: float = 1.0):
    while True:
        try:
            session = get_session()
            # pick pending notifications, prioritize critical/high using SQL expressions
            priority_order = case(
                (Notification.priority == "critical", 1),
                (Notification.priority == "high", 2),
                (Notification.priority == "normal", 3),
                else_=4,
            )
            now = datetime.utcnow()
            stmt = select(Notification).where(
                (
                    (Notification.status == "pending")
                    | (
                        (Notification.next_attempt_at != None)
                        & (Notification.next_attempt_at <= now)
                    )
                )
            ).order_by(priority_order, Notification.created_at).limit(5)
            notifs = session.exec(stmt).all()
            for notif in notifs:
                if notif.status == "pending":
                    asyncio.create_task(process_notification(notif.id))
            session.close()
        except Exception as e:
            print("Worker error", e)
        await asyncio.sleep(poll_interval)


def start_worker(loop):
    loop.create_task(worker_loop())
