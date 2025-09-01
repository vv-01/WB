import json
from sqlalchemy import func
from sqlalchemy.orm import Session
from typing import List
from app.models.assessment import Assessment as AssessmentModel, Answer as AnswerModel, SubjectResult as SubjectResultModel
from app.models.question import Question as QuestionModel
from app.schemas.assessment import AssessmentCreate, AnswerCreate, SubjectResultCreate
from app.services.ai_service import generate_ai_summary
from app.models.ai_summary import AiSummary
from app.models.theme import Theme as ThemeModel
from app.models.subject_area import SubjectArea as SubjectAreaModel
from collections import defaultdict
from typing import Any
from datetime import datetime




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

    # Optional: Remove old subject results to ensure clean recalculation
    db.query(SubjectResultModel).filter_by(assessment_id=assessment_id).delete()
    db.flush()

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

    # Update assessment metadata
    assessment.status = "completed"
    assessment.completed_at = datetime.utcnow()
    db.commit()

    # 3. Generate AI Summary
    ai_response_raw = await generate_ai_summary(assessment_id, db)

    try:
        ai_data = parse_ai_response(ai_response_raw)
        summary_text = ai_data["summary"]
        recommendations = ai_data["recommendations"]
        other_info = ai_data["other"]
    except json.JSONDecodeError:
        summary_text = ai_response_raw
        recommendations = []
        other_info = []

    ai_summary = AiSummary(
        assessment_id=assessment_id,
        summary=summary_text,
        recommendations=json.dumps(recommendations),
        other=json.dumps(other_info),
        model_used="ollama-llama3.1",
        version=1,
    )
    db.add(ai_summary)
    db.commit()

    return results


def parse_ai_response(raw_response: str):
    try:
        parsed = json.loads(raw_response)
    except json.JSONDecodeError as e:
        print("❌ Failed to parse AI response:", e)
        print("Raw AI Response (trimmed):", raw_response[:500])
        return {
            "summary": raw_response,
            "recommendations": [],
            "other": []
        }

    summary = parsed.get("summary", "")
    recommendations = parsed.get("recommendations", [])
    other = []

    for key, value in parsed.items():
        if key not in {"summary", "recommendations"}:
            if isinstance(value, (list, dict)):
                other.append(json.dumps({key: value}))
            else:
                other.append(f"{key}: {value}")

    return {
        "summary": summary,
        "recommendations": recommendations,
        "other": other
    }

# async def get_assessment_context(db: Session, assessment_id: int):
#     assessment = db.query(AssessmentModel).filter_by(assessment_id=assessment_id).first()
    
#     subject_results = (
#         db.query(SubjectResultModel)
#         .join(SubjectAreaModel)
#         .join(ThemeModel)
#         .filter(SubjectResultModel.assessment_id == assessment_id)
#         .all()
#     )

#     context = defaultdict(lambda: {"theme_name": "", "modules": []})
#     for result in subject_results:
#         subject = result.subject_area
#         theme = subject.theme
#         answers = (
#             db.query(AnswerModel)
#             .join(QuestionModel, AnswerModel.question_id == QuestionModel.question_id)
#             .filter(
#                 QuestionModel.subject_id == subject.subject_id,
#                 AnswerModel.assessment_id == assessment_id
#             )
#             .all()
#         )

#         context[theme.theme_id]["theme_name"] = theme.theme_name
#         context[theme.theme_id]["modules"].append({
#             "name": subject.name,
#             "description": subject.description,
#             "normalized_score": float(result.normalized_score),
#             "answers": [a.response_value for a in answers]  # or response_text if exists
#         })

#     return {
#         "assessment_id": assessment.assessment_id,
#         "user_id": assessment.user_id,
#         "themes": list(context.values())
#     }

async def get_assessment_context(db: Session, assessment_id: int) -> dict[str, Any]:
    assessment = db.query(AssessmentModel).filter_by(assessment_id=assessment_id).first()

    subject_results = (
        db.query(SubjectResultModel)
        .join(SubjectAreaModel)
        .join(ThemeModel)
        .filter(SubjectResultModel.assessment_id == assessment_id)
        .all()
    )

    context = defaultdict(lambda: {"theme_name": "", "modules": []})

    for result in subject_results:
        subject = result.subject_area
        theme = subject.theme

        # Fetch answers and associated questions
        answers = (
            db.query(AnswerModel)
            .join(QuestionModel, AnswerModel.question_id == QuestionModel.question_id)
            .filter(
                QuestionModel.subject_id == subject.subject_id,
                AnswerModel.assessment_id == assessment_id
            )
            .all()
        )

        # Extract the question texts (no duplicates)
        question_texts = list({
            a.question.text for a in answers
        })

        context[theme.theme_id]["theme_name"] = theme.theme_name
        context[theme.theme_id]["modules"].append({
            "name": subject.name,
            "description": subject.description,
            "normalized_score": float(result.normalized_score),
            "answers": [a.response_value for a in answers],
            "questions": question_texts
        })

    return {
        "assessment_id": assessment.assessment_id,
        "user_id": assessment.user_id,
        "themes": list(context.values())
    }
