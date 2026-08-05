from pydantic import BaseModel
from typing import List, Optional
from models import Priority, Channel

class NotificationCreate(BaseModel):
    user_id: str
    message: Optional[str] = None
    template_id: Optional[int] = None
    data: Optional[dict] = None
    priority: Priority = Priority.normal
    channels: Optional[List[Channel]] = None
    idempotency_key: Optional[str] = None

class PreferenceUpdate(BaseModel):
    channels: List[Channel]
