from sqlalchemy import Boolean, Column, DateTime, Float, Integer, String, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password = Column(String, nullable=False)
    name = Column(String, nullable=False)
    skills = Column(Text, default="")
    preferred_locations = Column(Text, default="")
    salary_expectation = Column(Float, nullable=True)
    experience_level = Column(String, default="mid")
    availability = Column(String, default="open")
    profile_summary = Column(Text, default="")
    resume_text = Column(Text, default="")
    candidate_profile_vector = Column(Text, default="")
    notification_email_opt_in = Column(Boolean, default=False)
    notification_push_opt_in = Column(Boolean, default=False)
    last_notification_check = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    applications = relationship("Application", back_populates="user", cascade="all, delete-orphan")
    feedback_items = relationship("Feedback", back_populates="user", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="user", cascade="all, delete-orphan")
    recommendation_snapshots = relationship(
        "RecommendationSnapshot",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    talent_alerts = relationship("TalentAlert", back_populates="candidate", cascade="all, delete-orphan")
    outreach_logs = relationship("OutreachLog", back_populates="candidate", cascade="all, delete-orphan")
