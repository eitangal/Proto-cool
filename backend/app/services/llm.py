import json
import os
import re
from typing import Any, Dict, List, Optional
from ..db import get_conn

DEFAULT_SETTINGS = {
    "provider": os.getenv("PROTOCOOL_PROVIDER", "demo"),
    "gemini_api_key": os.getenv("GEMINI_API_KEY", ""),
    "gemini_model": os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
    "openai_api_key": os.getenv("OPENAI_API_KEY", ""),
    "openai_model": os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
    "org_name_en": "Proto-cool Organization",
    "org_name_he": "פרוטוקול - ניהול ידע ארגוני",
}


def get_settings() -> Dict[str, str]:
    settings = dict(DEFAULT_SETTINGS)
    with get_conn() as conn:
        rows = conn.execute("SELECT key, value FROM app_settings").fetchall()
        for r in rows:
            settings[r["key"]] = r["value"]
    return settings


def save_settings(payload: Dict[str, str]) -> Dict[str, str]:
    with get_conn() as conn:
        for k, v in payload.items():
            conn.execute(
                "INSERT INTO app_settings (key, value) VALUES (?, ?) "
                "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                (k, str(v)),
            )
    return get_settings()


def _active_provider(settings: Dict[str, str]) -> str:
    p = settings.get("provider", "demo").lower()
    if p == "gemini" and settings.get("gemini_api_key"):
        return "gemini"
    if p == "openai" and settings.get("openai_api_key"):
        return "openai"
    return "demo"


def generate_text(prompt: str, system_prompt: str = "") -> str:
    settings = get_settings()
    provider = _active_provider(settings)

    if provider == "gemini":
        try:
            from google import genai
            from google.genai import types

            client = genai.Client(api_key=settings["gemini_api_key"])
            cfg = types.GenerateContentConfig(
                system_instruction=system_prompt or None,
                temperature=0.2,
            )
            resp = client.models.generate_content(
                model=settings.get("gemini_model", "gemini-2.5-flash"),
                contents=prompt,
                config=cfg,
            )
            return resp.text or ""
        except Exception as e:
            return f"[Gemini fallback error: {e}]\n\n" + _demo_generate_text(prompt)

    if provider == "openai":
        try:
            from openai import OpenAI

            client = OpenAI(api_key=settings["openai_api_key"])
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            resp = client.chat.completions.create(
                model=settings.get("openai_model", "gpt-4o-mini"),
                messages=messages,
                temperature=0.2,
            )
            return resp.choices[0].message.content or ""
        except Exception as e:
            return f"[OpenAI fallback error: {e}]\n\n" + _demo_generate_text(prompt)

    return _demo_generate_text(prompt)


def generate_json(prompt: str, system_prompt: str = "") -> Optional[Dict[str, Any]]:
    settings = get_settings()
    provider = _active_provider(settings)
    if provider == "demo":
        return None

    raw = generate_text(
        prompt + "\n\nRespond ONLY with valid JSON, no markdown code fences.",
        system_prompt=system_prompt,
    )
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip(), flags=re.MULTILINE)
    try:
        return json.loads(cleaned)
    except Exception:
        match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
        if match:
            try:
                return json.loads(match.group(0))
            except Exception:
                return None
    return None


def embed_texts(texts: List[str]) -> Optional[List[List[float]]]:
    settings = get_settings()
    provider = _active_provider(settings)
    if provider == "demo" or not texts:
        return None

    if provider == "gemini":
        try:
            from google import genai

            client = genai.Client(api_key=settings["gemini_api_key"])
            res = client.models.embed_content(
                model="text-embedding-004",
                contents=texts,
            )
            return [e.values for e in res.embeddings]
        except Exception:
            return None

    if provider == "openai":
        try:
            from openai import OpenAI

            client = OpenAI(api_key=settings["openai_api_key"])
            res = client.embeddings.create(
                model="text-embedding-3-small",
                input=texts,
            )
            return [d.embedding for d in res.data]
        except Exception:
            return None

    return None


def _demo_generate_text(prompt: str) -> str:
    return (
        "_[Demo Mode — configure Gemini or OpenAI in Settings for full LLM synthesis]_\n\n"
        + prompt[:400]
    )
