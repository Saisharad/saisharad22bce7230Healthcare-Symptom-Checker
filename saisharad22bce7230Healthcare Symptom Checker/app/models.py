from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class SymptomCheckRequest(BaseModel):
    symptom_text: str = Field(min_length=5, description="Free-text symptom description from user")
    age: Optional[int] = Field(default=None, ge=0, le=120)
    sex: Optional[str] = Field(default=None, description="optional: 'male' | 'female' | 'other' | 'prefer_not_to_say'")


class ProbableCondition(BaseModel):
    name: str
    likelihood: str = Field(description="one of: low | medium | high")
    rationale: str


class Recommendation(BaseModel):
    action: str
    urgency: str = Field(description="one of: self-care | routine | prompt | urgent | emergency")


class SymptomCheckResponse(BaseModel):
    disclaimer: str
    conditions: List[ProbableCondition]
    recommendations: List[Recommendation]


class HistoryRecord(BaseModel):
    id: int
    created_at: datetime
    request: SymptomCheckRequest
    response: SymptomCheckResponse
