from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from config import settings
from models.user import User
from .deps import get_current_user
import os

router = APIRouter(prefix="/settings", tags=["Settings"])


class AISettings(BaseModel):
    provider: str
    openai_key: str = ""
    ollama_model: str = ""
    ollama_url: str = ""


class AISettingsResponse(BaseModel):
    provider: str
    ollama_model: str
    ollama_url: str
    openai_key_set: bool
    available_models: list[str]


ENV_PATH = os.path.join(os.path.dirname(__file__), "..", ".env")


@router.get("/ai", response_model=AISettingsResponse)
async def get_ai_settings(user: User = Depends(get_current_user)):
    return AISettingsResponse(
        provider=settings.AI_PROVIDER,
        ollama_model=settings.OLLAMA_MODEL,
        ollama_url=settings.OLLAMA_BASE_URL,
        openai_key_set=bool(settings.OPENAI_API_KEY),
        available_models=["llama3.1:8b-instruct-q8_0", "llama3.1", "llama3", "mistral", "codellama", "gemma"],
    )


@router.post("/ai")
async def update_ai_settings(data: AISettings, user: User = Depends(get_current_user)):
    if data.provider not in ["openai", "ollama"]:
        raise HTTPException(status_code=400, detail="Provider must be 'openai' or 'ollama'")

    env_vars = {}

    if os.path.exists(ENV_PATH):
        with open(ENV_PATH, "r") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, val = line.split("=", 1)
                    env_vars[key.strip()] = val.strip()

    # Only mutate AI-related settings while preserving other env entries.
    env_vars["AI_PROVIDER"] = data.provider

    if data.provider == "openai" and data.openai_key:
        env_vars["OPENAI_API_KEY"] = data.openai_key
    elif data.provider == "ollama":
        if data.ollama_model:
            env_vars["OLLAMA_MODEL"] = data.ollama_model
        if data.ollama_url:
            env_vars["OLLAMA_BASE_URL"] = data.ollama_url

    with open(ENV_PATH, "w") as f:
        for key, val in env_vars.items():
            f.write(f"{key}={val}\n")

    settings.AI_PROVIDER = data.provider
    if data.provider == "openai" and data.openai_key:
        settings.OPENAI_API_KEY = data.openai_key
    elif data.provider == "ollama":
        if data.ollama_model:
            settings.OLLAMA_MODEL = data.ollama_model
        if data.ollama_url:
            settings.OLLAMA_BASE_URL = data.ollama_url

    return {"status": "ok", "message": f"AI provider set to {data.provider}. Restart server for full effect."}
