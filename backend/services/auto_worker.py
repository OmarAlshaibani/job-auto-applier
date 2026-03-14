import asyncio
import json
import logging
from datetime import datetime, timezone
from sqlalchemy import select, desc
from database import async_session
from models.user import User
from models.job import Job
from models.application import Application
from services.scraper import JobScraper
from services.ai_service import AIService

logger = logging.getLogger("auto_worker")
_worker_task = None
_worker_running = False
_worker_user_id = None
_worker_status = {"running": False, "last_run": None, "jobs_found": 0, "jobs_applied": 0, "errors": []}


def get_worker_status():
    return _worker_status.copy()


async def _run_cycle():
    global _worker_status, _worker_user_id
    try:
        async with async_session() as db:
            if not _worker_user_id:
                return
            result = await db.execute(select(User).where(User.id == _worker_user_id))
            user = result.scalar_one_or_none()
            if not user:
                return

            users = [user]

            for user in users:
                if not user.target_job_titles:
                    continue

                titles = [t.strip() for t in user.target_job_titles.split(",") if t.strip()]
                countries = [c.strip() for c in (user.target_countries or "").split(",") if c.strip()] or [None]

                scraper = JobScraper()
                ai = AIService()
                total_found = 0
                total_applied = 0

                for title in titles:
                    for country in countries:
                        try:
                            jobs_data = await scraper.search(
                                keywords=title,
                                country=country,
                                job_type=user.job_type,
                            )
                            total_found += len(jobs_data)

                            for job_data in jobs_data:
                                existing_job = await db.execute(
                                    select(Job).where(Job.url == job_data["url"])
                                )
                                job = existing_job.scalar_one_or_none()
                                if not job:
                                    job = Job(**job_data)
                                    db.add(job)
                                    await db.flush()

                                already_applied = await db.execute(
                                    select(Application).where(
                                        Application.user_id == user.id,
                                        Application.job_id == job.id,
                                    )
                                )
                                if already_applied.scalar_one_or_none():
                                    continue

                                try:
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
                                        notes=f"Auto-applied | ATS Score: {ats_result.get('score', 0)}",
                                    )
                                    db.add(application)
                                    total_applied += 1
                                except Exception as e:
                                    logger.error(f"Failed to apply to {job.title}: {e}")

                        except Exception as e:
                            logger.error(f"Search failed for {title} in {country}: {e}")

                await db.commit()
                _worker_status["jobs_found"] = total_found
                _worker_status["jobs_applied"] = total_applied

        _worker_status["last_run"] = datetime.now(timezone.utc).isoformat()
    except Exception as e:
        logger.error(f"Worker cycle error: {e}")
        _worker_status["errors"].append(str(e))
        if len(_worker_status["errors"]) > 20:
            _worker_status["errors"] = _worker_status["errors"][-20:]


async def _worker_loop(interval_minutes: int = 30):
    global _worker_running, _worker_status
    _worker_running = True
    _worker_status["running"] = True
    logger.info(f"Auto-worker started, interval: {interval_minutes} minutes")

    while _worker_running:
        await _run_cycle()
        for _ in range(interval_minutes * 60):
            if not _worker_running:
                break
            await asyncio.sleep(1)

    _worker_status["running"] = False
    logger.info("Auto-worker stopped")


def start_worker(interval_minutes: int = 30, user_id: int = None):
    global _worker_task, _worker_running, _worker_user_id
    if _worker_task and not _worker_task.done():
        return
    _worker_running = True
    _worker_user_id = user_id
    _worker_task = asyncio.create_task(_worker_loop(interval_minutes))


def stop_worker():
    global _worker_running
    _worker_running = False
