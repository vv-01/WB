from pydantic import BaseModel
from datetime import datetime

class FileBase(BaseModel):
    filename: str
    subject_id: int
    content_type: str

class FileCreate(FileBase):
    pass

class FileResponse(FileBase):
    file_id: int
    uploaded_at: datetime

    class Config:
        from_attributes = True
