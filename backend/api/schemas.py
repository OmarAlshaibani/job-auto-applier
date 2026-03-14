from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional


class UserRegister(BaseModel):
    email: EmailStr
    password: str
    full_name: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class ProfileUpdate(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    zip_code: Optional[str] = None
    linkedin_url: Optional[str] = None
    portfolio_url: Optional[str] = None
    github_url: Optional[str] = None
    cover_letter_template: Optional[str] = None
    education: Optional[str] = None
    experience: Optional[str] = None
    skills: Optional[str] = None
    languages: Optional[str] = None
    certifications: Optional[str] = None


class ProfileResponse(BaseModel):
    id: int
    email: str
    full_name: str
    phone: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    zip_code: Optional[str] = None
    linkedin_url: Optional[str] = None
    portfolio_url: Optional[str] = None
    github_url: Optional[str] = None
    photo_path: Optional[str] = None
    cv_path: Optional[str] = None
    cover_letter_template: Optional[str] = None
    education: Optional[str] = None
    experience: Optional[str] = None
    skills: Optional[str] = None
    languages: Optional[str] = None
    certifications: Optional[str] = None
    target_job_titles: Optional[str] = None
    target_countries: Optional[str] = None
    target_industries: Optional[str] = None
    min_salary: Optional[int] = None
    max_salary: Optional[int] = None
    job_type: Optional[str] = None

    class Config:
        from_attributes = True


class JobTargetUpdate(BaseModel):
    target_job_titles: Optional[str] = None  # JSON array string
    target_countries: Optional[str] = None
    target_industries: Optional[str] = None
    min_salary: Optional[int] = None
    max_salary: Optional[int] = None
    job_type: Optional[str] = None


class JobResponse(BaseModel):
    id: int
    title: str
    company: str
    location: Optional[str] = None
    country: Optional[str] = None
    description: Optional[str] = None
    requirements: Optional[str] = None
    salary_min: Optional[int] = None
    salary_max: Optional[int] = None
    job_type: Optional[str] = None
    experience_level: Optional[str] = None
    url: str
    platform: Optional[str] = None
    ats_score: Optional[float] = None
    posted_date: Optional[datetime] = None

    class Config:
        from_attributes = True


class JobSearchRequest(BaseModel):
    keywords: str
    location: Optional[str] = None
    country: Optional[str] = None
    job_type: Optional[str] = None
    platform: Optional[str] = None  # specific platform or "all"


class ApplicationResponse(BaseModel):
    id: int
    user_id: int
    job_id: int
    status: str
    applied_date: Optional[datetime] = None
    platform: Optional[str] = None
    applied_url: Optional[str] = None
    ats_score: Optional[float] = None
    ats_keywords_matched: Optional[str] = None
    notes: Optional[str] = None
    follow_up_date: Optional[datetime] = None
    job: Optional[JobResponse] = None

    class Config:
        from_attributes = True


class ApplicationUpdate(BaseModel):
    status: Optional[str] = None
    notes: Optional[str] = None
    follow_up_date: Optional[datetime] = None


class CredentialCreate(BaseModel):
    platform: str
    platform_url: Optional[str] = None
    email: str
    password: str


class CredentialResponse(BaseModel):
    id: int
    platform: str
    platform_url: Optional[str] = None
    email: str
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ATSOptimizeRequest(BaseModel):
    job_description: str
    job_title: str


class ATSOptimizeResponse(BaseModel):
    optimized_cv_text: str
    ats_score: float
    keywords_matched: list[str]
    keywords_missing: list[str]
    suggestions: list[str]


class CoverLetterRequest(BaseModel):
    job_title: str
    company: str
    job_description: str


class CoverLetterResponse(BaseModel):
    cover_letter: str


class DashboardStats(BaseModel):
    total_applications: int
    applied: int
    interviews: int
    offers: int
    rejected: int
    pending_follow_ups: int


class ReviewFieldRequest(BaseModel):
    field_name: str
    field_value: str


class ReviewFieldResponse(BaseModel):
    rating: str
    score: float
    feedback: str
    improved_version: str
    tips: list[str]
