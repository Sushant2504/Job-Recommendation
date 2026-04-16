from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class JobCreate(BaseModel):
    employer_id: Optional[int] = None
    title: str
    company: str
    description: str
    location: str = "Remote"
    salary: Optional[float] = None
    experience_level: str = "mid"
    required_skills: list[str] = []


class JobResponse(BaseModel):
    id: int
    employer_id: Optional[int]
    title: str
    company: str
    description: str
    location: str
    salary: Optional[float]
    experience_level: str
    required_skills: list[str]
    created_at: Optional[datetime]

    class Config:
        from_attributes = True
