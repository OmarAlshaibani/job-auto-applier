from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from database import get_db
from models.user import User
from models.job import Job
from .deps import get_current_user
from .schemas import JobResponse, JobSearchRequest
from services.scraper import JobScraper
from services.company_scraper import get_all_company_career_urls
from services.ai_service import AIService

router = APIRouter(prefix="/jobs", tags=["Jobs"])


@router.get("/companies")
async def list_saudi_companies(user: User = Depends(get_current_user)):
    return get_all_company_career_urls()


@router.post("/search", response_model=list[JobResponse])
async def search_jobs(
    request: JobSearchRequest,
    background_tasks: BackgroundTasks,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    scraper = JobScraper()
    jobs = await scraper.search(
        keywords=request.keywords,
        location=request.location,
        country=request.country,
        job_type=request.job_type,
        platform=request.platform,
    )

    saved_jobs = []
    for job_data in jobs:
        existing = await db.execute(select(Job).where(Job.url == job_data["url"]))
        if existing.scalar_one_or_none():
            continue
        job = Job(**job_data)
        db.add(job)
        saved_jobs.append(job)

    await db.commit()
    for j in saved_jobs:
        await db.refresh(j)

    result = await db.execute(
        select(Job).order_by(desc(Job.created_at)).limit(50)
    )
    return result.scalars().all()


@router.post("/smart-search", response_model=list[JobResponse])
async def smart_search_jobs(
    request: JobSearchRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    scraper = JobScraper()
    jobs = await scraper.search(
        keywords=request.keywords,
        location=request.location,
        country=request.country,
        job_type=request.job_type,
        platform=request.platform,
    )

    saved_jobs = []
    for job_data in jobs:
        existing = await db.execute(select(Job).where(Job.url == job_data["url"]))
        if existing.scalar_one_or_none():
            continue
        job = Job(**job_data)
        db.add(job)
        saved_jobs.append(job)
    await db.commit()
    for j in saved_jobs:
        await db.refresh(j)

    result = await db.execute(
        select(Job).order_by(desc(Job.created_at)).limit(50)
    )
    all_jobs = list(result.scalars().all())

    if not all_jobs:
        return []

    ai = AIService()
    jobs_for_ai = [
        {"title": j.title, "company": j.company, "description": j.description or ""}
        for j in all_jobs
    ]

    try:
        scores = await ai.smart_match_jobs(user, jobs_for_ai)
        score_map = {}
        for s in scores:
            idx = s.get("index")
            if idx is not None and 0 <= idx < len(all_jobs):
                score_map[idx] = s

        for i, job in enumerate(all_jobs):
            if i in score_map:
                job.ats_score = float(score_map[i].get("score", 0))
                job.keywords = score_map[i].get("reason", "")
        await db.commit()

        all_jobs.sort(key=lambda j: j.ats_score or 0, reverse=True)
    except Exception:
        pass

    return all_jobs


@router.get("/", response_model=list[JobResponse])
async def list_jobs(
    skip: int = 0,
    limit: int = 50,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Job).order_by(desc(Job.created_at)).offset(skip).limit(limit)
    )
    return result.scalars().all()


@router.get("/{job_id}", response_model=JobResponse)
async def get_job(
    job_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Job).where(Job.id == job_id))
    job = result.scalar_one_or_none()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job
