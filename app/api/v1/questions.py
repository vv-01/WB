from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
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

@router.post("/create-questions", response_model=QuestionResponse)
def create_questions(questions: List[QuestionCreate], db: Session = Depends(get_db)):
    return crud_question.create_questions(db, questions)

# @router.get("/", response_model=List[QuestionResponse])
# def list_questions(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
#     return crud_question.get_questions(db, skip=skip, limit=limit)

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

# @router.delete("/{question_id}", response_model=QuestionResponse)
# def delete_question(question_id: int, db: Session = Depends(get_db)):
#     db_q = crud_question.delete_question(db, question_id)
#     if not db_q:
#         raise HTTPException(status_code=404, detail="Question not found")
#     return db_q

@router.post("/generate-and-save/")
async def generate_and_save_questions(
    file: UploadFile = File(...),
    subject_id: int = Form(...),
    subject_name: str = Form(...),
    num_questions: int = Form(...),
):
    try:
        # 1. Save PDF to disk
        filename = await crud_question.save_uploaded_file(file)
        print(f"Saved file to {filename}")

        # 2. Process PDF and add to vectorstore
        await crud_question.process_pdf_chunks(filename)

        # 3. Generate questions using RAG
        question_list = await crud_question.generate_questions_from_file(
            filename=filename,
            subject_id=subject_id,
            subject_name=subject_name,
            number_of_questions=num_questions
        )
        print(f"Generated questions: {question_list}")

        # 4. Save to PostgreSQL via your existing endpoint (optional)
        # You can make an internal request or call your CRUD
        db = SessionLocal()
        crud_question.create_questions(db, question_list)  # or bulk insert

        db.close()

        # 5. Return generated questions to frontend
        return {"questions": question_list}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
