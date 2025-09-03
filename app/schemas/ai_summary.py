from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class AiSummaryBase(BaseModel):
    summary: str
    recommendations: Optional[str] = None
    model_used: Optional[str] = "ollama-llama3.1"
    version: Optional[int] = 1

class AiSummaryCreate(AiSummaryBase):
    assessment_id: int

class AiSummaryResponse(AiSummaryBase):
    summary_id: int
    assessment_id: int
    created_at: datetime

    class Config:
        from_attributes = True
