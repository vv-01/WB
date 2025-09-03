import json
import requests
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload
from typing import List
from app.models.assessment import  Assessment as AssessmentModel, Answer as AnswerModel, SubjectAssessmentAnalysisModel, SubjectResult as SubjectResultModel
from app.models.question import Question as QuestionModel
from app.models.result import Result
from app.schemas.assessment import AnswerCreate, AssessmentResponse, BulkAnswerCreate, QuestionOut, SubjectAreaOut, SubjectResultCreate
from app.services.ai_service import generate_ai_summary
from app.models.ai_summary import AiSummary
from app.models.theme import Theme as ThemeModel
from app.models.subject_area import SubjectArea as SubjectAreaModel
from collections import defaultdict
from typing import Any
from datetime import datetime
from app.core import ollama_client
OLLAMA_API_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "ollama-llama3.1"

RESPONSE_KIND_MAP = {
    "response_kind": [
        "Strongly Agree", "Agree", "Neutral", "Disagree", "Strongly Disagree"
    ]
}



# def create_assessment(db: Session, assessment: AssessmentCreate):
#     db_assessment = AssessmentModel(
#         user_id=assessment.user_id,
#         theme_id=assessment.theme_id,
#         status=assessment.status
#     )
#     db.add(db_assessment)
#     db.commit()
#     db.refresh(db_assessment)
#     return db_assessment

def create_assessment(db: Session, assessment: AssessmentResponse):
    # 1. Create the assessment
    db_assessment = AssessmentModel(
        user_id=assessment.user_id or 1,
        theme_id=assessment.theme_id or 1,
        status="in_progress"
    )
    db.add(db_assessment)
    db.commit()
    db.refresh(db_assessment)

    # 2. Fetch all subject areas for the theme
    subject_areas = (
        db.query(SubjectAreaModel)
        .filter(SubjectAreaModel.theme_id == assessment.theme_id)
        .options(joinedload(SubjectAreaModel.questions))  # eager-load questions
        .all()
    )

    # 3. Transform into output format
    response_data = []
    for sa in subject_areas:
        active_questions = [
            QuestionOut(id=q.question_id, text=q.text)
            for q in sa.questions
            if q.is_active
        ]

        responseKinds = RESPONSE_KIND_MAP.get("response_kind", ["Agree", "Neutral", "Disagree"])  # default fallback

        response_data.append(SubjectAreaOut(
            id=sa.subject_id,
            title=sa.name,
            responseKinds=responseKinds,
            questions=active_questions
        ))

    return {
        "assessment_id": db_assessment.assessment_id, "subject_areas": response_data
        }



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

# def create_bulk_answers(db: Session, bulk_answers: BulkAnswerCreate):
#     db_answers = []

#     for answer in bulk_answers.answers:
#         db_answer = AnswerModel(
#             assessment_id=bulk_answers.assessment_id,
#             question_id=answer.question_id,
#             response_value=answer.response_value,
#             weight=1.0
#         )
#         db.add(db_answer)
#         db_answers.append(db_answer)

#     db.commit()

#     for answer in db_answers:
#         db.refresh(answer)

#     return db_answers


async def create_bulk_answers(db: Session, bulk_answers: BulkAnswerCreate):
    # 1. Store all answers
    db_answers = []
    for answer in bulk_answers.answers:
        db_answer = AnswerModel(
            assessment_id=bulk_answers.assessment_id,
            question_id=answer.question_id,
            response_value=answer.response_value,
            weight=1.0
        )
        db.add(db_answer)
        print("\n\nAnswers :", db_answers)
        db_answers.append(db_answer)


    db.commit()
    for answer in db_answers:
        db.refresh(answer)

    assessment_id = bulk_answers.assessment_id
    print("\n\nAssessment ID :", assessment_id)

    # 2. Recompute subject scores (raw and normalized)
    db.query(SubjectResultModel).filter_by(assessment_id=assessment_id).delete()
    db.flush()

    subject_scores = (
        db.query(
            QuestionModel.subject_id,
            func.sum(AnswerModel.response_value).label("raw_score"),
            func.count(AnswerModel.question_id).label("answered_count")
        )
        .join(QuestionModel, AnswerModel.question_id == QuestionModel.question_id)
        .filter(AnswerModel.assessment_id == assessment_id)
        .group_by(QuestionModel.subject_id)
        .all()
    )

    for row in subject_scores:
        raw_score = row.raw_score or 0
        max_score = row.answered_count * 5
        normalized_score = (raw_score / max_score) * 10 if max_score else 0

        subject_result = SubjectResultModel(
            assessment_id=assessment_id,
            subject_id=row.subject_id,
            raw_score=raw_score,
            normalized_score=normalized_score
        )
        db.add(subject_result)

        print(f"\n\nSubject {row.subject_id}: Raw={raw_score}, Normalized={normalized_score}")

    db.commit()

    # 3. Build assessment context for AI
    context = build_assessment_context(db, assessment_id)

    print("\n\nAssessment Context for AI:", json.dumps(context, indent=2))

    # 4. Send to Ollama for AI summary
    prompt = build_prompt(context)

    print("\n\nAI Prompt:", prompt)
    ai_response = await ollama_client.chat_ollama(prompt)

    print("\n\nRaw AI Response:", ai_response)
    parsed = parse_ai_response(ai_response)

    print("\n\nParsed AI Response:", parsed)

    # 5. Store overall assessment summary
    ai_summary = AiSummary(
        assessment_id=assessment_id,
        summary=parsed["summary"],
        recommendations=json.dumps(parsed["recommendations"]),
        other=json.dumps(parsed["other"]),
        model_used="ollama-llama3.1",
        version=1
    )
    print("\n\nAI Summary Record:", ai_summary)
    db.add(ai_summary)
    db.commit()
    db.refresh(ai_summary)

    # 6. Store subject summaries with titles
    subject_summaries = []
    for subject in context["themes"][0]["modules"]:  # all modules under a theme
        subject_prompt = build_subject_prompt(subject)
        subject_ai_raw = await ollama_client.chat_ollama(subject_prompt)
        subject_ai = parse_ai_response(subject_ai_raw)

        subject_obj = db.query(SubjectAreaModel).filter_by(name=subject["name"]).first()

        summary_record = SubjectAssessmentAnalysisModel(
            assessment_id=assessment_id,
            subject_id=str(subject_obj.subject_id),
            summary=subject_ai["summary"],
            recommendations=json.dumps(subject_ai["recommendations"])
        )
        db.add(summary_record)
        subject_summaries.append({
            "subject_id": subject_obj.subject_id,
            "subject_name": subject_obj.name,
            "summary": subject_ai["summary"],
            "recommendations": subject_ai["recommendations"]
        })
        print("\n\nSubject Summary Record:", subject_summaries)

    db.commit()

     # ✅ 7. Mark assessment as completed (to reflect 'done' in get_themes)
    assessment = db.query(AssessmentModel).filter_by(assessment_id=assessment_id).first()
    status = ""
    if assessment:
        assessment.status = "completed"
        status = assessment.status
        db.commit()

    return {
        "assessment_summary": {
            "assessment_id": assessment_id,
            "assessment_status": status,
            "summary": parsed["summary"],
            "recommendations": parsed["recommendations"],
            "model_used": "ollama-llama3.1",
            "version": 1,
            "created_at": ai_summary.created_at
        },
        "subject_summaries": subject_summaries
    }


def build_assessment_context(db: Session, assessment_id: int):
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

        answers = (
            db.query(AnswerModel)
            .join(QuestionModel, AnswerModel.question_id == QuestionModel.question_id)
            .filter(
                QuestionModel.subject_id == subject.subject_id,
                AnswerModel.assessment_id == assessment_id
            )
            .all()
        )

        question_texts = list({a.question.text for a in answers})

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

def build_prompt(context: dict) -> str:
    return f"""
You are an expert educational psychologist.

Analyze the user's psychological assessment across themes and modules. Provide:
- A concise **summary** of their strengths and improvement areas.
- 2-3 specific, actionable **recommendations**.

Output valid raw JSON only. Do NOT use markdown formatting or explanations.

Format:
{{
  "summary": "...",
  "recommendations": [
    "Recommendation 1",
    "Recommendation 2"
  ]
}}

Assessment Data:
{json.dumps(context)}
"""

def build_subject_prompt(subject_module: dict) -> str:
    return f"""
You are an expert educational psychologist.

Analyze the following subject module based on the normalized score, answers, and questions.

Provide:
- A short yet analytical summary (2–3 sentences).
- 1-2 specific, actionable recommendations.

Output JSON only.

Format:
{{
  "summary": "...",
  "recommendations": ["...", "..."]
}}

Module Data:
{json.dumps(subject_module)}
"""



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


# def parse_ai_response(raw_response: str):
#     try:
#         parsed = json.loads(raw_response)
#     except json.JSONDecodeError as e:
#         print("❌ Failed to parse AI response:", e)
#         print("Raw AI Response (trimmed):", raw_response[:500])
#         return {
#             "summary": raw_response,
#             "recommendations": [],
#             "other": []
#         }

#     summary = parsed.get("summary", "")
#     recommendations = parsed.get("recommendations", [])
#     other = []

#     for key, value in parsed.items():
#         if key not in {"summary", "recommendations"}:
#             if isinstance(value, (list, dict)):
#                 other.append(json.dumps({key: value}))
#             else:
#                 other.append(f"{key}: {value}")

#     return {
#         "summary": summary,
#         "recommendations": recommendations,
#         "other": other
#     }

def parse_ai_response(raw_response: str):
    try:
        parsed = json.loads(raw_response)
    except json.JSONDecodeError:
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
            other.append(json.dumps({key: value}) if isinstance(value, (list, dict)) else f"{key}: {value}")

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
