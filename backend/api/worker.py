from fastapi import APIRouter, Depends
from models.user import User
from .deps import get_current_user
from services.auto_worker import start_worker, stop_worker, get_worker_status

router = APIRouter(prefix="/worker", tags=["Auto Worker"])


@router.post("/start")
async def start_auto_worker(
    interval: int = 30,
    user: User = Depends(get_current_user),
):
    start_worker(interval_minutes=interval, user_id=user.id)
    return {"message": f"Auto-worker started (every {interval} min)", "status": get_worker_status()}


@router.post("/stop")
async def stop_auto_worker(user: User = Depends(get_current_user)):
    stop_worker()
    return {"message": "Auto-worker stopped", "status": get_worker_status()}


@router.get("/status")
async def worker_status(user: User = Depends(get_current_user)):
    return get_worker_status()
