from sqlalchemy.orm import Session
from app.models.question import Question
from app.schemas.question import QuestionCreate, QuestionUpdate

def get_questions(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Question).offset(skip).limit(limit).all()

def get_question(db: Session, question_id: int):
    return db.query(Question).filter(Question.question_id == question_id).first()

def create_question(db: Session, question: QuestionCreate):
    db_q = Question(**question.dict())
    db.add(db_q)
    db.commit()
    db.refresh(db_q)
    return db_q

def update_question(db: Session, question_id: int, question_update: QuestionUpdate):
    db_q = get_question(db, question_id)
    if not db_q:
        return None
    update_data = question_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_q, key, value)
    db.commit()
    db.refresh(db_q)
    return db_q

def delete_question(db: Session, question_id: int):
    db_q = get_question(db, question_id)
    if not db_q:
        return None
    db.delete(db_q)
    db.commit()
    return db_q
