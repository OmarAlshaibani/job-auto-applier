import os
import json
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from models.user import User
from config import settings
from services.ai_service import AIService
from services.pdf_generator import generate_cv_pdf
from .deps import get_current_user
from .schemas import ProfileUpdate, ProfileResponse, JobTargetUpdate

router = APIRouter(prefix="/profile", tags=["Profile"])


@router.get("/", response_model=ProfileResponse)
async def get_profile(user: User = Depends(get_current_user)):
    return user


@router.put("/", response_model=ProfileResponse)
async def update_profile(
    data: ProfileUpdate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(user, key, value)
    await db.commit()
    await db.refresh(user)
    return user


@router.put("/targets", response_model=ProfileResponse)
async def update_job_targets(
    data: JobTargetUpdate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(user, key, value)
    await db.commit()
    await db.refresh(user)
    return user


@router.post("/upload-cv")
async def upload_cv(
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if file.size and file.size > settings.MAX_UPLOAD_SIZE:
        raise HTTPException(status_code=400, detail="File too large (max 10MB)")
    allowed = [".pdf", ".docx", ".doc"]
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in allowed:
        raise HTTPException(status_code=400, detail=f"File type not allowed. Use: {allowed}")

    upload_dir = os.path.join(settings.UPLOAD_DIR, str(user.id))
    os.makedirs(upload_dir, exist_ok=True)
    file_path = os.path.join(upload_dir, f"cv{ext}")

    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)

    user.cv_path = file_path
    await db.commit()

    ai = AIService()
    parsed = await ai.parse_cv(file_path)
    if "error" not in parsed:
        for field in ["full_name", "phone", "address", "city", "country",
                       "linkedin_url", "github_url", "portfolio_url",
                       "skills", "experience", "education", "languages", "certifications"]:
            val = parsed.get(field, "")
            if val and not getattr(user, field, None):
                setattr(user, field, val)
        await db.commit()
        await db.refresh(user)

    return {"message": "CV uploaded and profile auto-filled!", "path": file_path, "parsed_fields": parsed}


@router.post("/upload-photo")
async def upload_photo(
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if file.size and file.size > settings.MAX_UPLOAD_SIZE:
        raise HTTPException(status_code=400, detail="File too large (max 10MB)")
    allowed = [".jpg", ".jpeg", ".png", ".webp"]
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in allowed:
        raise HTTPException(status_code=400, detail=f"File type not allowed. Use: {allowed}")

    upload_dir = os.path.join(settings.UPLOAD_DIR, str(user.id))
    os.makedirs(upload_dir, exist_ok=True)
    file_path = os.path.join(upload_dir, f"photo{ext}")

    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)

    user.photo_path = file_path
    await db.commit()
    return {"message": "Photo uploaded successfully", "path": file_path}


@router.post("/review-field")
async def review_profile_field(
    data: dict,
    user: User = Depends(get_current_user),
):
    field_name = data.get("field_name", "")
    field_value = data.get("field_value", "")
    if not field_value:
        raise HTTPException(status_code=400, detail="No content to review")
    ai = AIService()
    result = await ai.review_profile_field(
        field_name=field_name,
        field_value=field_value,
        user_skills=user.skills or "",
        user_experience=user.experience or "",
    )
    return result


@router.get("/generate-cv")
async def generate_cv(user: User = Depends(get_current_user)):
    ai = AIService()
    cv_text = await ai.generate_full_cv(user)
    return {"generated_cv": cv_text}


@router.post("/generate-cv-pdf")
async def generate_cv_as_pdf(
    data: dict,
    user: User = Depends(get_current_user),
):
    cv_text = data.get("cv_text", "")
    if not cv_text:
        ai = AIService()
        cv_text = await ai.generate_full_cv(user)

    pdf_bytes = generate_cv_pdf(cv_text, user=user)
    safe_name = (user.full_name or "CV").replace(" ", "_")
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{safe_name}_CV.pdf"'},
    )
