from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class NotificationPreferenceResponse(BaseModel):
    email_opt_in: bool
    push_opt_in: bool


class NotificationItemResponse(BaseModel):
    id: int
    job_id: int
    channel: str
    message: str
    created_at: Optional[datetime]

    class Config:
        from_attributes = True
