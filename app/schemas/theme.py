from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class ThemeBase(BaseModel):
    title: str
    description: Optional[str] = None

class ThemeCreate(ThemeBase):
    pass

class ThemeUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None

class ThemeResponse(ThemeBase):
    id: int
    status: Optional[str] = None

    class Config:
        from_attributes = True

class ThemeResponseGetAll(BaseModel):
    theme_id: int
    theme_name: str
    description: str

    class Config:
        from_attributes = True
