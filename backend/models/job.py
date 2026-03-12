from sqlalchemy import Column, Integer, String, Text, DateTime, Float
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from database.db import Base


class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False, index=True)
    company = Column(String(255), nullable=False)
    location = Column(String(255))
    country = Column(String(100))
    description = Column(Text)
    requirements = Column(Text)
    salary_min = Column(Integer)
    salary_max = Column(Integer)
    job_type = Column(String(50))
    experience_level = Column(String(50))
    posted_date = Column(DateTime)
    url = Column(String(1000), unique=True, nullable=False)
    platform = Column(String(100))  # linkedin, indeed, glassdoor, etc.
    keywords = Column(Text)  # JSON string of matched keywords
    ats_score = Column(Float)  # AI-computed match score 0-100

    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    applications = relationship("Application", back_populates="job", cascade="all, delete-orphan")
