from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class SubjectAreaBase(BaseModel):
    name: str
    description: Optional[str] = None
    theme_id: int

class SubjectAreaCreate(SubjectAreaBase):
    pass

class SubjectAreaUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    theme_id: Optional[int] = None

class SubjectAreaResponse(SubjectAreaBase):
    subject_id: int
    created_at: datetime

    class Config:
        from_attributes = True
