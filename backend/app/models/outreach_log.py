from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.database import Base


class OutreachLog(Base):
    __tablename__ = "outreach_logs"

    id = Column(Integer, primary_key=True, index=True)
    employer_id = Column(Integer, ForeignKey("employers.id"), nullable=False)
    candidate_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=False)
    message = Column(Text, nullable=False)
    channel = Column(String, default="email")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    employer = relationship("Employer", back_populates="outreach_logs")
    candidate = relationship("User", back_populates="outreach_logs")
    job = relationship("Job", back_populates="outreach_logs")
