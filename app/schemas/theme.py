from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class ThemeBase(BaseModel):
    theme_name: str
    description: Optional[str] = None

class ThemeCreate(ThemeBase):
    pass

class ThemeUpdate(BaseModel):
    theme_name: Optional[str] = None
    description: Optional[str] = None

class ThemeResponse(ThemeBase):
    theme_id: int
    created_at: datetime

    class Config:
        orm_mode = True
