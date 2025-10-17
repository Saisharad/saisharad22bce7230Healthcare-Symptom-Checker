from __future__ import annotations

from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
load_dotenv()

from app.models import SymptomCheckRequest, SymptomCheckResponse
from app.settings import get_settings
from app.llm import call_openai_llm

# Optional history
from app import db as hist_db
import os


settings = get_settings()
app = FastAPI(title="Healthcare Symptom Checker", version="0.1.0")
print("Loaded API key:", os.getenv("OPENAI_API_KEY"))

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_engine = None
_session_factory = None


@app.on_event("startup")
async def on_startup() -> None:
    global _engine, _session_factory
    if settings.ENABLE_HISTORY:
        _engine, _session_factory = await hist_db.init_db(settings.DATABASE_URL)


@app.on_event("shutdown")
async def on_shutdown() -> None:
    global _engine
    if _engine is not None:
        await _engine.dispose()


@app.post("/api/symptom-check", response_model=SymptomCheckResponse)
async def symptom_check(payload: SymptomCheckRequest) -> SymptomCheckResponse:
    try:
        llm_data = call_openai_llm(
            symptom_text=payload.symptom_text,
            age=payload.age,
            sex=payload.sex,
            model_name=settings.MODEL_NAME,
        )
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"LLM error: {exc}") from exc

    response = SymptomCheckResponse(**llm_data)

    if settings.ENABLE_HISTORY and _session_factory is not None:
        # save best-effort, don't block
        try:
            await hist_db.save_history(
                _session_factory, request=payload.model_dump(), response=response.model_dump()
            )
        except Exception:
            pass

    return response


@app.get("/api/history")
async def get_history(limit: int = 20):
    if not settings.ENABLE_HISTORY:
        raise HTTPException(status_code=404, detail="History disabled")
    if _session_factory is None:
        raise HTTPException(status_code=500, detail="History not initialized")
    items = await hist_db.list_history(_session_factory, limit=limit)
    return {"items": items}
