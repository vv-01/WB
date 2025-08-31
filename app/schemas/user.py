from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class UserBase(BaseModel):
    full_name: Optional[str] = None
    phone_number: str
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    role: Optional[str] = None

class UserCreate(UserBase):
    password: str  # accept password in request

class UserUpdate(UserBase):
    password: Optional[str] = None  # allow updating password

class User(UserBase):
    user_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True   # instead of orm_mode in Pydantic v2
