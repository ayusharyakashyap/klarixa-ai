from fastapi import FastAPI, HTTPException
from db import init_db, get_session
from models import Notification, Preference, Template, Delivery
from schemas import NotificationCreate, PreferenceUpdate
from worker import start_worker
from sqlmodel import select
import asyncio
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pathlib import Path

app = FastAPI(title="Notification Service")
# Serve static UI at /static and expose index at /
static_dir = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=static_dir), name="static")


@app.get("/", include_in_schema=False)
async def root():
    return HTMLResponse((static_dir / "index.html").read_text())

@app.on_event("startup")
async def startup():
    init_db()
    loop = asyncio.get_event_loop()
    start_worker(loop)

@app.post("/notifications")
def create_notification(payload: NotificationCreate):
    session = get_session()
    # idempotency
    if payload.idempotency_key:
        q = select(Notification).where(Notification.idempotency_key == payload.idempotency_key)
        existing = session.exec(q).first()
        if existing:
            session.close()
            return {"id": existing.id}
    channels = ",".join([c.value for c in payload.channels]) if payload.channels else None
    notif = Notification(user_id=payload.user_id, message=payload.message, data=str(payload.data), priority=payload.priority, channels=channels, idempotency_key=payload.idempotency_key)
    session.add(notif)
    session.commit()
    session.refresh(notif)
    session.close()
    return {"id": notif.id}

@app.get("/notifications/{notif_id}")
def get_notification(notif_id: int):
    session = get_session()
    notif = session.get(Notification, notif_id)
    if not notif:
        raise HTTPException(status_code=404, detail="Not found")
    # fetch deliveries
    deliveries = session.exec(select(Delivery).where(Delivery.notification_id == notif_id)).all()
    # convert models to dicts for JSON
    notif_dict = notif.dict()
    deliveries_list = [d.dict() for d in deliveries]
    session.close()
    return {"notification": notif_dict, "deliveries": deliveries_list}

@app.get("/users/{user_id}/notifications")
def list_user_notifications(user_id: str):
    session = get_session()
    notifs = session.exec(select(Notification).where(Notification.user_id == user_id).order_by(Notification.created_at.desc())).all()
    session.close()
    return {"notifications": notifs}

@app.post("/users/{user_id}/preferences")
def set_preferences(user_id: str, payload: PreferenceUpdate):
    session = get_session()
    pref = session.exec(select(Preference).where(Preference.user_id == user_id)).first()
    channels = ",".join([c.value for c in payload.channels])
    if pref:
        pref.channels = channels
        session.add(pref)
        session.commit()
    else:
        pref = Preference(user_id=user_id, channels=channels)
        session.add(pref)
        session.commit()
    session.close()
    return {"ok": True}

@app.get("/users/{user_id}/preferences")
def get_preferences(user_id: str):
    session = get_session()
    pref = session.exec(select(Preference).where(Preference.user_id == user_id)).first()
    session.close()
    return {"preferences": pref}

@app.post("/templates")
def create_template(t: Template):
    session = get_session()
    session.add(t)
    session.commit()
    session.refresh(t)
    session.close()
    return {"id": t.id}

@app.get("/templates/{template_id}")
def get_template(template_id: int):
    session = get_session()
    t = session.get(Template, template_id)
    session.close()
    if not t:
        raise HTTPException(status_code=404)
    return t
