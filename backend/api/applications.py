import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func
from sqlalchemy.orm import selectinload
from database import get_db

logger = logging.getLogger(__name__)
from models.user import User
from models.job import Job
from models.application import Application
from .deps import get_current_user
from .schemas import ApplicationResponse, ApplicationUpdate, DashboardStats
from services.ai_service import AIService
from services.applier import AutoApplier

router = APIRouter(prefix="/applications", tags=["Applications"])


@router.post("/apply/{job_id}", response_model=ApplicationResponse)
async def apply_to_job(
    job_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Job).where(Job.id == job_id))
    job = result.scalar_one_or_none()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    existing = await db.execute(
        select(Application).where(
            Application.user_id == user.id,
            Application.job_id == job_id,
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Already applied to this job")

    ats_result = {"score": 0, "keywords_matched": [], "cv_path": None}
    cover_letter = ""
    try:
        ai = AIService()
        ats_result = await ai.optimize_cv(
            cv_path=user.cv_path,
            job_description=job.description or "",
            job_title=job.title,
        )
    except Exception as e:
        logger.error(f"ATS optimization failed: {e}")

    try:
        ai = AIService()
        cover_letter = await ai.generate_cover_letter(
            user=user,
            job_title=job.title,
            company=job.company,
            job_description=job.description or "",
        )
    except Exception as e:
        logger.error(f"Cover letter generation failed: {e}")
        cover_letter = ""

    apply_result = {"credential_id": None, "notes": f"Application link: {job.url}"}
    try:
        applier = AutoApplier()
        apply_result = await applier.apply(user=user, job=job, db=db)
    except Exception as e:
        logger.error(f"Auto-applier failed: {e}")

    try:
        cred_id = apply_result.get("credential_id")
        application = Application(
            user_id=user.id,
            job_id=job_id,
            status="applied",
            platform=job.platform,
            applied_url=job.url,
            tailored_cv_path=ats_result.get("cv_path"),
            tailored_cover_letter=cover_letter,
            ats_score=float(ats_result.get("score", 0) or 0),
            ats_keywords_matched=str(ats_result.get("keywords_matched", [])),
            credential_id=int(cred_id) if cred_id else None,
            notes=apply_result.get("notes", ""),
        )
        db.add(application)
        await db.commit()

        result = await db.execute(
            select(Application)
            .where(Application.id == application.id)
            .options(selectinload(Application.job))
        )
        return result.scalar_one()
    except Exception as e:
        logger.error(f"Failed to save application: {e}", exc_info=True)
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to save application: {str(e)}")


@router.post("/auto-apply")
async def auto_apply_all(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Job).order_by(desc(Job.ats_score)).limit(20))
    jobs = result.scalars().all()

    applied = []
    errors = []
    for job in jobs:
        try:
            existing = await db.execute(
                select(Application).where(
                    Application.user_id == user.id,
                    Application.job_id == job.id,
                )
            )
            if existing.scalar_one_or_none():
                continue

            ai = AIService()
            ats_result = await ai.optimize_cv(
                cv_path=user.cv_path,
                job_description=job.description or "",
                job_title=job.title,
            )
            cover_letter = await ai.generate_cover_letter(
                user=user,
                job_title=job.title,
                company=job.company,
                job_description=job.description or "",
            )

            application = Application(
                user_id=user.id,
                job_id=job.id,
                status="applied",
                platform=job.platform,
                applied_url=job.url,
                tailored_cv_path=ats_result.get("cv_path"),
                tailored_cover_letter=cover_letter,
                ats_score=ats_result.get("score", 0),
                ats_keywords_matched=str(ats_result.get("keywords_matched", [])),
            )
            db.add(application)
            applied.append({"job_id": job.id, "title": job.title, "company": job.company})
        except Exception as e:
            errors.append({"job_id": job.id, "error": str(e)})

    await db.commit()
    return {"applied": applied, "errors": errors, "total": len(applied)}


@router.get("/", response_model=list[ApplicationResponse])
async def list_applications(
    skip: int = 0,
    limit: int = 100,
    status: str | None = None,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    query = select(Application).where(Application.user_id == user.id)
    if status:
        query = query.where(Application.status == status)
    query = query.options(selectinload(Application.job))
    query = query.order_by(desc(Application.applied_date)).offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


@router.put("/{app_id}", response_model=ApplicationResponse)
async def update_application(
    app_id: int,
    data: ApplicationUpdate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Application).where(Application.id == app_id, Application.user_id == user.id)
    )
    app = result.scalar_one_or_none()
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(app, key, value)
    await db.commit()
    await db.refresh(app)
    return app


@router.get("/dashboard", response_model=DashboardStats)
async def dashboard_stats(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    base = select(func.count(Application.id)).where(Application.user_id == user.id)

    total = (await db.execute(base)).scalar() or 0
    applied = (await db.execute(base.where(Application.status == "applied"))).scalar() or 0
    interviews = (await db.execute(base.where(Application.status == "interview"))).scalar() or 0
    offers = (await db.execute(base.where(Application.status == "offer"))).scalar() or 0
    rejected = (await db.execute(base.where(Application.status == "rejected"))).scalar() or 0
    follow_ups = (await db.execute(
        base.where(Application.follow_up_date.isnot(None))
    )).scalar() or 0

    return DashboardStats(
        total_applications=total,
        applied=applied,
        interviews=interviews,
        offers=offers,
        rejected=rejected,
        pending_follow_ups=follow_ups,
    )
