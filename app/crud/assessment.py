from sqlalchemy import func
from sqlalchemy.orm import Session
from typing import List
from app.models.assessment import Assessment as AssessmentModel, Answer as AnswerModel, SubjectResult as SubjectResultModel
from app.models.question import Question as QuestionModel
from app.schemas.assessment import AssessmentCreate, AnswerCreate, SubjectResultCreate
from app.services.ai_service import generate_ai_summary
from app.models.ai_summary import AiSummary
from app.models.result import Result as ResultModel
from app.models.subject_area import SubjectArea as SubjectAreaModel



def create_assessment(db: Session, assessment: AssessmentCreate):
    db_assessment = AssessmentModel(user_id=assessment.user_id)
    db.add(db_assessment)
    db.commit()
    db.refresh(db_assessment)
    return db_assessment

def list_assessments(db: Session, skip: int = 0, limit: int = 100) -> List[AssessmentModel]:
    return db.query(AssessmentModel).offset(skip).limit(limit).all()

def get_assessment(db: Session, assessment_id: int):
    return db.query(AssessmentModel).filter(AssessmentModel.assessment_id == assessment_id).first()


def create_answer(db: Session, answer: AnswerCreate, assessment_id: int):
    db_answer = AnswerModel(
        assessment_id=assessment_id,
        question_id=answer.question_id,
        response_value=answer.response_value,
    )
    db.add(db_answer)
    db.commit()
    db.refresh(db_answer)
    return db_answer


def create_subject_result(db: Session, result: SubjectResultCreate, assessment_id: int):
    db_result = SubjectResultModel(
        assessment_id=assessment_id,
        subject_id=result.subject_id,
        raw_score=result.raw_score,
        normalized_score=result.normalized_score,
    )
    db.add(db_result)
    db.commit()
    db.refresh(db_result)
    return db_result

# mark it async
async def complete_assessment(db: Session, assessment_id: int):
    # 1. Fetch and validate
    assessment = db.query(AssessmentModel).filter(AssessmentModel.assessment_id == assessment_id).first()
    if not assessment:
        raise Exception("Assessment not found")

    # 2. Compute subject results
    rows = (
        db.query(
            QuestionModel.subject_id,
            func.sum(AnswerModel.response_value).label("raw_score"),
            func.count(AnswerModel.answer_id).label("answered_count")
        )
        .join(QuestionModel, QuestionModel.question_id == AnswerModel.question_id)
        .filter(AnswerModel.assessment_id == assessment_id)
        .group_by(QuestionModel.subject_id)
        .all()
    )

    results = []
    for row in rows:
        raw_score = row.raw_score or 0
        max_score = row.answered_count * 5
        normalized_score = (raw_score / max_score) * 10 if max_score > 0 else 0

        result = SubjectResultModel(
            assessment_id=assessment_id,
            subject_id=row.subject_id,
            raw_score=raw_score,
            normalized_score=normalized_score,
        )
        db.add(result)
        results.append(result)

    assessment.status = "completed"
    db.commit()

    # 3. ✅ Await the async AI call
    summary_text = await generate_ai_summary(assessment_id, results)

    ai_summary = AiSummary(
        assessment_id=assessment_id,   # ✅ now tied to assessment, not result
        summary=summary_text,
        recommendations=None,
        model_used="ollama-llama3.1",
        version=1
    )
    db.add(ai_summary)
    db.commit()

    return results
