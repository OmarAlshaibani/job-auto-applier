from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Float
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from database.db import Base


class Application(Base):
    __tablename__ = "applications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=False)

    status = Column(String(50), default="applied")  # applied, interview, rejected, offer, withdrawn
    applied_date = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    platform = Column(String(100))
    applied_url = Column(String(1000))

    tailored_cv_path = Column(String(500))
    tailored_cover_letter = Column(Text)
    ats_score = Column(Float)
    ats_keywords_matched = Column(Text)  # JSON string

    credential_id = Column(Integer, ForeignKey("credentials.id"))
    notes = Column(Text)
    response_date = Column(DateTime)
    follow_up_date = Column(DateTime)

    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="applications")
    job = relationship("Job", back_populates="applications")
    credential = relationship("Credential", back_populates="applications")
