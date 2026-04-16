from datetime import datetime

from pydantic import BaseModel


class FeedbackCreate(BaseModel):
    user_id: int
    job_id: int
    feedback: str


class FeedbackResponse(BaseModel):
    id: int
    user_id: int
    job_id: int
    feedback: str
    created_at: datetime | None = None

    class Config:
        from_attributes = True
