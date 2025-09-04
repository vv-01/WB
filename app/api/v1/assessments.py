from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.schemas.assessment import Answer, Assessment, AssessmentCreate, AnswerCreate, AssessmentResponse, BulkAnswerCreate, SubjectResult, SubjectResultCreate
from app.core.database import SessionLocal
from app.crud import assessment as crud

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/", response_model=AssessmentResponse)
def create_assessment(assessment: AssessmentCreate, db: Session = Depends(get_db)):
    return crud.create_assessment(db, assessment)


# @router.get("/{assessment_id}", response_model=Assessment)
# def get_assessment(assessment_id: int, db: Session = Depends(get_db)):
#     return crud.get_assessment(db, assessment_id)


# @router.get("/", response_model=List[Assessment])
# def list_assessments(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
#     return crud.list_assessments(db, skip, limit)


# @router.post("/{assessment_id}/answers", response_model=Answer)
# def add_answer(assessment_id: int, answer: AnswerCreate, db: Session = Depends(get_db)):
#     return crud.create_answer(db, answer, assessment_id)

@router.post("/answers")
async def submit_bulk_answers(
    bulk_answers: BulkAnswerCreate,
    db: Session = Depends(get_db)
):
    results = await crud.create_bulk_answers(db, bulk_answers)
    return results

@router.post("/chat")
async def chat_with_bot(prompt: str):
    response = await crud.chat_with_bot(prompt)
    return {"response": response}

# @router.post("/{assessment_id}/subject-results", response_model=SubjectResult)
# def add_subject_result(assessment_id: int, result: SubjectResultCreate, db: Session = Depends(get_db)):
#     return crud.create_subject_result(db, result, assessment_id)

# @router.post("/{assessment_id}/complete")
# async def complete_assessment(assessment_id: int, db: Session = Depends(get_db)):
#     results = await crud.complete_assessment(db, assessment_id)
#     return {"status": "completed", "results": results}
