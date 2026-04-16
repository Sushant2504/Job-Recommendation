from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class RecommendationItem(BaseModel):
    job_id: int
    title: str
    company: str
    location: str
    salary: Optional[float]
    match_percentage: float
    match_label: str
    explanation: str
    created_at: Optional[datetime] = None


class RecommendationResponse(BaseModel):
    generated_at: datetime
    refreshed: bool
    recommendations: list[RecommendationItem]
