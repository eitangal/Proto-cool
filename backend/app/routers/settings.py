from fastapi import APIRouter
from ..models import SettingsPayload
from ..services.llm import get_settings, save_settings

router = APIRouter(prefix="/api/settings", tags=["settings"])


@router.get("")
def read_settings():
    s = get_settings()
    return {
        "provider": s.get("provider", "demo"),
        "gemini_api_key_set": bool(s.get("gemini_api_key")),
        "gemini_model": s.get("gemini_model", "gemini-2.5-flash"),
        "openai_api_key_set": bool(s.get("openai_api_key")),
        "openai_model": s.get("openai_model", "gpt-4o-mini"),
        "org_name_en": s.get("org_name_en", "Proto-cool Organization"),
        "org_name_he": s.get("org_name_he", "פרוטוקול - ניהול ידע ארגוני"),
    }


@router.put("")
def update_settings(payload: SettingsPayload):
    to_save = {
        "provider": payload.provider,
        "gemini_model": payload.gemini_model,
        "openai_model": payload.openai_model,
        "org_name_en": payload.org_name_en,
        "org_name_he": payload.org_name_he,
    }
    if payload.gemini_api_key:
        to_save["gemini_api_key"] = payload.gemini_api_key
    if payload.openai_api_key:
        to_save["openai_api_key"] = payload.openai_api_key
    save_settings(to_save)
    return read_settings()
