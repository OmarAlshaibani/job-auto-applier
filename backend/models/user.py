from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from database.db import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    phone = Column(String(50))
    address = Column(Text)
    city = Column(String(100))
    state = Column(String(100))
    country = Column(String(100))
    zip_code = Column(String(20))
    linkedin_url = Column(String(500))
    portfolio_url = Column(String(500))
    github_url = Column(String(500))

    photo_path = Column(String(500))
    cv_path = Column(String(500))
    cover_letter_template = Column(Text)

    education = Column(Text)  # JSON string
    experience = Column(Text)  # JSON string
    skills = Column(Text)  # JSON string
    languages = Column(Text)  # JSON string
    certifications = Column(Text)  # JSON string

    target_job_titles = Column(Text)  # JSON string
    target_countries = Column(Text)  # JSON string
    target_industries = Column(Text)  # JSON string
    min_salary = Column(Integer)
    max_salary = Column(Integer)
    job_type = Column(String(50))  # full-time, part-time, contract, remote

    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    applications = relationship("Application", back_populates="user", cascade="all, delete-orphan")
    credentials = relationship("Credential", back_populates="user", cascade="all, delete-orphan")
