from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.core.database import SessionLocal
from app.schemas.subject_area import SubjectAreaCreate, SubjectAreaUpdate, SubjectAreaResponse
from app.crud import subject_area as crud_area

router = APIRouter()

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=SubjectAreaResponse)
def create_subject_area(subject_area: SubjectAreaCreate, db: Session = Depends(get_db)):
    return crud_area.create_subject_area(db, subject_area)

@router.get("/", response_model=List[SubjectAreaResponse])
def list_subject_areas(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud_area.get_subject_areas(db, skip=skip, limit=limit)

@router.get("/{subject_id}", response_model=SubjectAreaResponse)
def get_subject_area(subject_id: int, db: Session = Depends(get_db)):
    db_area = crud_area.get_subject_area(db, subject_id)
    if not db_area:
        raise HTTPException(status_code=404, detail="Subject area not found")
    return db_area

@router.get("/theme/{theme_id}", response_model=List[SubjectAreaResponse])
def get_subject_area_by_theme_id(theme_id: int, db: Session = Depends(get_db)):
    db_area = crud_area.get_all_subject_area_by_theme_id(db, theme_id=theme_id)
    if not db_area:
        raise HTTPException(status_code=404, detail="Subject areas not found for theme ID: {theme_id}")
    return db_area

@router.put("/{subject_id}", response_model=SubjectAreaResponse)
def update_subject_area(subject_id: int, subject_update: SubjectAreaUpdate, db: Session = Depends(get_db)):
    db_area = crud_area.update_subject_area(db, subject_id, subject_update)
    if not db_area:
        raise HTTPException(status_code=404, detail="Subject area not found")
    return db_area

@router.delete("/{subject_id}", response_model=SubjectAreaResponse)
def delete_subject_area(subject_id: int, db: Session = Depends(get_db)):
    db_area = crud_area.delete_subject_area(db, subject_id)
    if not db_area:
        raise HTTPException(status_code=404, detail="Subject area not found")
    return db_area
