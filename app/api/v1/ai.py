from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.schemas.ai_summary import AiSummaryResponse, AiSummaryCreate
from typing import List
from app.crud import ai_summary as crud
from app.services import ai_service

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=AiSummaryResponse)
def create_ai_summary(summary: AiSummaryCreate, db: Session = Depends(get_db)):
    return crud.create_ai_summary(db, summary)

@router.get("/assessment/{assessment_id}", response_model=AiSummaryResponse)
def get_ai_summary(assessment_id: int, db: Session = Depends(get_db)):
    summary = crud.get_ai_summary_by_assessment(db, assessment_id)
    if not summary:
        raise HTTPException(status_code=404, detail="AI summary not found")
    return summary

@router.get("/", response_model=List[AiSummaryResponse])
def list_ai_summaries(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.list_ai_summaries(db, skip=skip, limit=limit)