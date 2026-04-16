from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class EmployerCreate(BaseModel):
    company_name: str
    contact_name: str
    email: str
    password: str


class EmployerProfileUpdate(BaseModel):
    company_name: str
    contact_name: str
    email: str


class EmployerResponse(BaseModel):
    id: int
    company_name: str
    contact_name: str
    email: str
    created_at: Optional[datetime]
    talent_alert_summary: str = ""

    class Config:
        from_attributes = True


class LoginRequest(BaseModel):
    email: str
    password: str


class TalentAlertCandidateResponse(BaseModel):
    candidate_id: int
    candidate_name: str
    email: str
    match_score: float
    match_label: str
    profile_summary: str
    experience_level: str
    location_preferences: list[str]
    availability: str
    explanation: str


class TalentAlertResponse(BaseModel):
    job_id: int
    job_title: str
    total_candidates: int
    candidates: list[TalentAlertCandidateResponse]


class EmployerMatchFilters(BaseModel):
    min_match_score: float = 0
    experience_level: Optional[str] = None
    location: Optional[str] = None
    availability: Optional[str] = None
    sort_by: str = "match_score"
    descending: bool = True


class OutreachRequest(BaseModel):
    employer_id: int
    candidate_id: int
    job_id: int
    message: str
    channel: str = "email"


class OutreachResponse(BaseModel):
    id: int
    employer_id: int
    candidate_id: int
    job_id: int
    message: str
    channel: str
    created_at: Optional[datetime]

    class Config:
        from_attributes = True
