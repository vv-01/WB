import os
import shutil
from sqlalchemy.orm import Session
from app.models.files import Files as FileModel
from app.schemas.files import FileCreate
from fastapi import UploadFile, HTTPException

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

ALLOWED_EXTENSIONS = {".pdf", ".txt"}

def save_file(subject_id: int, file: UploadFile, db: Session) -> FileModel:
    filename = file.filename
    ext = os.path.splitext(filename)[1].lower()

    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Only .pdf and .txt files are allowed.")

    # Save file to disk
    file_location = os.path.join(UPLOAD_DIR, filename)
    with open(file_location, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Save metadata in DB
    db_file = FileModel(
        filename=filename,
        subject_id=subject_id,
        content_type=file.content_type
    )
    db.add(db_file)
    db.commit()
    db.refresh(db_file)
    return db_file

def get_file_by_id(db: Session, file_id: int) -> FileModel | None:
    return db.query(FileModel).filter(FileModel.file_id == file_id).first()
