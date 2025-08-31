from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.core.database import SessionLocal
from app.schemas.question import QuestionCreate, QuestionUpdate, QuestionResponse
from app.crud import question as crud_question

router = APIRouter()

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=QuestionResponse)
def create_question(question: QuestionCreate, db: Session = Depends(get_db)):
    return crud_question.create_question(db, question)

@router.get("/", response_model=List[QuestionResponse])
def list_questions(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud_question.get_questions(db, skip=skip, limit=limit)

@router.get("/{question_id}", response_model=QuestionResponse)
def get_question(question_id: int, db: Session = Depends(get_db)):
    db_q = crud_question.get_question(db, question_id)
    if not db_q:
        raise HTTPException(status_code=404, detail="Question not found")
    return db_q

@router.put("/{question_id}", response_model=QuestionResponse)
def update_question(question_id: int, question_update: QuestionUpdate, db: Session = Depends(get_db)):
    db_q = crud_question.update_question(db, question_id, question_update)
    if not db_q:
        raise HTTPException(status_code=404, detail="Question not found")
    return db_q

@router.delete("/{question_id}", response_model=QuestionResponse)
def delete_question(question_id: int, db: Session = Depends(get_db)):
    db_q = crud_question.delete_question(db, question_id)
    if not db_q:
        raise HTTPException(status_code=404, detail="Question not found")
    return db_q
