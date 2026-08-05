from typing import Optional, List
from enum import Enum
from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime

class Priority(str, Enum):
    critical = "critical"
    high = "high"
    normal = "normal"
    low = "low"

class Channel(str, Enum):
    email = "email"
    sms = "sms"
    push = "push"

class Notification(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str
    template: Optional[str] = None
    message: Optional[str] = None
    data: Optional[str] = None
    priority: Priority = Priority.normal
    channels: Optional[str] = None  # comma separated channels
    status: str = "pending"  # pending, processing, sent, failed
    created_at: datetime = Field(default_factory=datetime.utcnow)
    attempts: int = 0
    idempotency_key: Optional[str] = None
    next_attempt_at: Optional[datetime] = None

class Delivery(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    notification_id: int
    channel: Channel
    status: str = "pending"  # pending, sent, failed
    attempt: int = 0
    last_error: Optional[str] = None
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class Preference(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str
    channels: Optional[str] = None  # comma-separated allowed channels

class Template(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    subject: Optional[str] = None
    body: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
