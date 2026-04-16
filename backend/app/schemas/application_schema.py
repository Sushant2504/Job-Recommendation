from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class ApplicationCreate(BaseModel):
    user_id: int
    job_id: int
    status: str = "applied"


class ApplicationResponse(BaseModel):
    id: int
    user_id: int
    job_id: int
    status: str
    created_at: Optional[datetime]

    class Config:
        from_attributes = True
