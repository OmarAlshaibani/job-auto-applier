from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from database import get_db
from models.user import User
from models.credential import Credential
from utils.security import encrypt_value, decrypt_value
from .deps import get_current_user
from .schemas import CredentialCreate, CredentialResponse

router = APIRouter(prefix="/credentials", tags=["Credentials"])


@router.post("/", response_model=CredentialResponse)
async def add_credential(
    data: CredentialCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    cred = Credential(
        user_id=user.id,
        platform=data.platform,
        platform_url=data.platform_url,
        email=data.email,
        encrypted_password=encrypt_value(data.password),
    )
    db.add(cred)
    await db.commit()
    await db.refresh(cred)
    return cred


@router.get("/", response_model=list[CredentialResponse])
async def list_credentials(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Credential).where(Credential.user_id == user.id)
    )
    return result.scalars().all()


@router.delete("/{cred_id}")
async def delete_credential(
    cred_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Credential).where(Credential.id == cred_id, Credential.user_id == user.id)
    )
    cred = result.scalar_one_or_none()
    if not cred:
        raise HTTPException(status_code=404, detail="Credential not found")
    await db.delete(cred)
    await db.commit()
    return {"message": "Credential deleted"}
