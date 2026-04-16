from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class UserCreate(BaseModel):
    name: str
    email: str
    password: str
    skills: list[str] = []


class NotificationPreferenceUpdate(BaseModel):
    email_opt_in: bool = False
    push_opt_in: bool = False


class CandidateProfileUpdate(BaseModel):
    name: str
    email: str
    skills: list[str] = []
    preferred_locations: list[str] = []
    salary_expectation: Optional[float] = None
    experience_level: str = "mid"
    availability: str = "open"
    profile_summary: str = ""
    resume_text: str = ""
    notification_email_opt_in: bool = False
    notification_push_opt_in: bool = False


class CandidateProfileResponse(BaseModel):
    id: int
    name: str
    email: str
    skills: list[str]
    preferred_locations: list[str]
    salary_expectation: Optional[float]
    experience_level: str
    availability: str
    profile_summary: str
    resume_text: str
    notification_email_opt_in: bool
    notification_push_opt_in: bool
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    skills: list[str]
    preferred_locations: list[str]
    salary_expectation: Optional[float]
    experience_level: str
    availability: str
    profile_summary: str
    notification_email_opt_in: bool
    notification_push_opt_in: bool

    class Config:
        from_attributes = True
