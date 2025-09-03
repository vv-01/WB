from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class QuestionBase(BaseModel):
    subject_id: int
    text: str
    weight: Optional[float] = 1.0
    scale_min: Optional[int] = 1
    scale_max: Optional[int] = 5
    is_active: Optional[bool] = True

class QuestionCreate(QuestionBase):
    pass

class QuestionUpdate(BaseModel):
    text: Optional[str] = None
    weight: Optional[float] = None
    scale_min: Optional[int] = None
    scale_max: Optional[int] = None
    is_active: Optional[bool] = None

class QuestionResponse(QuestionBase):
    question_id: int
    created_at: datetime

    class Config:
        from_attributes = True
