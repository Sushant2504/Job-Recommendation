from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.database import Base


class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    employer_id = Column(Integer, ForeignKey("employers.id"), nullable=True)
    title = Column(String, nullable=False)
    company = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    location = Column(String, default="Remote")
    salary = Column(Float, nullable=True)
    experience_level = Column(String, default="mid")
    required_skills = Column(Text, default="")
    job_vector = Column(Text, default="")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    employer = relationship("Employer", back_populates="jobs")
    applications = relationship("Application", back_populates="job", cascade="all, delete-orphan")
    feedback_items = relationship("Feedback", back_populates="job", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="job", cascade="all, delete-orphan")
    recommendation_snapshots = relationship(
        "RecommendationSnapshot",
        back_populates="job",
        cascade="all, delete-orphan",
    )
    talent_alerts = relationship("TalentAlert", back_populates="job", cascade="all, delete-orphan")
    outreach_logs = relationship("OutreachLog", back_populates="job", cascade="all, delete-orphan")
