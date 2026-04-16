from sqlalchemy import Column, DateTime, Integer, String, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.database import Base


class Employer(Base):
    __tablename__ = "employers"

    id = Column(Integer, primary_key=True, index=True)
    company_name = Column(String, nullable=False)
    contact_name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password = Column(String, nullable=False, default="")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    talent_alert_summary = Column(Text, default="")

    jobs = relationship("Job", back_populates="employer", cascade="all, delete-orphan")
    talent_alerts = relationship("TalentAlert", back_populates="employer", cascade="all, delete-orphan")
    outreach_logs = relationship("OutreachLog", back_populates="employer", cascade="all, delete-orphan")
