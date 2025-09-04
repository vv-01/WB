from fastapi import APIRouter, File, UploadFile, Depends, HTTPException
from app.crud import files as crud
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.schemas.files import FileResponse

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
@router.post("/upload", response_model=FileResponse)
def upload_file(subject_id: int, file: UploadFile = File(...), db: Session = Depends(get_db)):
    return crud.save_file(subject_id, file, db)

@router.get("/{file_id}", response_model=FileResponse)
def get_file(file_id: int, db: Session = Depends(get_db)):
    file = crud.get_file_by_id(db, file_id)
    if not file:
        raise HTTPException(status_code=404, detail="File not found")
    return file