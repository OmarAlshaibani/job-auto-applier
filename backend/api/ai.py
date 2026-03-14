from fastapi import APIRouter, Depends
from models.user import User
from .deps import get_current_user
from .schemas import ATSOptimizeRequest, ATSOptimizeResponse, CoverLetterRequest, CoverLetterResponse
from services.ai_service import AIService
from config import settings

router = APIRouter(prefix="/ai", tags=["AI Tools"])


@router.post("/optimize-cv", response_model=ATSOptimizeResponse)
async def optimize_cv(
    request: ATSOptimizeRequest,
    user: User = Depends(get_current_user),
):
    ai = AIService()
    result = await ai.optimize_cv(
        cv_path=user.cv_path,
        job_description=request.job_description,
        job_title=request.job_title,
    )
    return ATSOptimizeResponse(
        optimized_cv_text=result.get("optimized_text", ""),
        ats_score=result.get("score", 0),
        keywords_matched=result.get("keywords_matched", []),
        keywords_missing=result.get("keywords_missing", []),
        suggestions=result.get("suggestions", []),
    )


@router.post("/generate-cover-letter", response_model=CoverLetterResponse)
async def generate_cover_letter(
    request: CoverLetterRequest,
    user: User = Depends(get_current_user),
):
    ai = AIService()
    letter = await ai.generate_cover_letter(
        user=user,
        job_title=request.job_title,
        company=request.company,
        job_description=request.job_description,
    )
    return CoverLetterResponse(cover_letter=letter)


@router.post("/test")
async def test_ai(user: User = Depends(get_current_user)):
    ai = AIService()
    try:
        result = await ai._call_llm(
            "You are a helpful assistant. Reply with exactly: 'AI is working!'",
            "Say 'AI is working!'"
        )
        return {"success": True, "message": f"AI ({settings.AI_PROVIDER}) responded: {result[:50]}..."}
    except Exception as e:
        return {"success": False, "message": str(e)}
