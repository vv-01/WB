from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Dict
from pydantic import BaseModel
import json
import logging

from app.core.database import SessionLocal
from app.crud import latent_trait as crud_latent_trait
from app.crud import superpower as crud_superpower
from app.models.assessment import Assessment, Answer
from app.models.result import Result
from app.models.ai_summary import AiSummary
from app.models.question import Question
from app.core import ollama_client
import re

# Set up logging
logger = logging.getLogger(__name__)

# Request schema
class AssessmentCompleteRequest(BaseModel):
    user_id: int
    answers: Dict[int, int]
    theme_id: int = None

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def extract_json_block(text: str) -> str:
    """Extract JSON from markdown code blocks or return raw text."""
    match = re.search(r"```json\s*([\s\S]+?)```", text)
    if match:
        return match.group(1).strip()
    return text.strip()


def format_recommendations(recommendations) -> str:
    """Convert recommendations list to string, handling various formats."""
    if isinstance(recommendations, str):
        return recommendations
    if isinstance(recommendations, dict):
        # If dict, convert to JSON string
        return json.dumps(recommendations)
    if isinstance(recommendations, list):
        # Convert all items to strings and filter out empty values
        recs = []
        for rec in recommendations:
            if isinstance(rec, dict):
                # If dict, convert to JSON string
                rec_str = json.dumps(rec)
            else:
                rec_str = str(rec).strip()
            if rec_str:
                recs.append(rec_str)
        return "\n".join(recs)
    return json.dumps(recommendations) if recommendations else ""


def format_ai_response(ai_response: dict) -> dict:
    """Format AI response to ensure all values are JSON strings."""
    return {
        "summary": json.dumps(ai_response.get("summary", "")) if isinstance(ai_response.get("summary"), dict) else str(ai_response.get("summary", "")),
        "recommendations": format_recommendations(ai_response.get("recommendations", [])),
        "insights": json.dumps(ai_response.get("insights", "")) if isinstance(ai_response.get("insights"), dict) else str(ai_response.get("insights", ""))
    }


async def generate_ollama_insights(superpower_scores: Dict, user_id: int):
    """Call Ollama to generate insights based on superpower scores."""
    prompt = f"""You are an expert well-being and personal development coach. 
    
Based on the superpower assessment scores below, provide:
1. A concise summary of the person's key strengths and development areas
2. 3-4 specific, actionable recommendations for growth
3. Insights on how they can leverage their superpowers

Superpower Scores:
{json.dumps(superpower_scores, indent=2)}

Output valid JSON only (no markdown formatting):
{{
  "summary": "...",
  "recommendations": [
    "...",
    "...",
    "..."
  ],
  "insights": "..."
}}"""
    
    try:
        raw_response = await ollama_client.call_ollama(prompt)
        cleaned = extract_json_block(raw_response)
        return json.loads(cleaned)
    except Exception as e:
        # Fallback if Ollama fails
        return {
            "summary": "Assessment completed. Review your superpower scores to identify strengths.",
            "recommendations": [
                "Focus on developing lower-scoring superpowers",
                "Leverage your top superpowers in daily work",
                "Seek feedback from peers on your development areas"
            ],
            "insights": "Your unique combination of superpowers defines your potential."
        }


@router.get("/questions")
def get_all_questions(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all questions available for assessments."""
    try:
        questions = db.query(Question).offset(skip).limit(limit).all()
        
        return {
            "total": len(questions),
            "questions": [
                {
                    "question_id": q.question_id,
                    "text": q.text,
                    "subject_id": q.subject_id,
                    "weight": float(q.weight) if q.weight else 1.0,
                    "scale_min": int(q.scale_min) if q.scale_min else 1,
                    "scale_max": int(q.scale_max) if q.scale_max else 5,
                    "is_active": q.is_active
                }
                for q in questions
            ]
        }
    except Exception as e:
        logger.error(f"Failed to retrieve questions: {str(e)}", exc_info=True)
        raise HTTPException(status_code=400, detail=f"Failed to retrieve questions: {str(e)}")


@router.get("/")
def get_all_assessments(
    user_id: int = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all assessments, optionally filtered by user_id."""
    try:
        query = db.query(Assessment)
        
        if user_id:
            query = query.filter(Assessment.user_id == user_id)
        
        assessments = query.order_by(Assessment.started_at.desc()).offset(skip).limit(limit).all()
        
        return {
            "total": len(assessments),
            "assessments": [
                {
                    "assessment_id": a.assessment_id,
                    "user_id": a.user_id,
                    "theme_id": a.theme_id,
                    "status": a.status,
                    "started_at": a.started_at,
                    "completed_at": a.completed_at,
                    "normalized_score": float(a.normalized_score) if a.normalized_score else None
                }
                for a in assessments
            ]
        }
    except Exception as e:
        logger.error(f"Failed to retrieve assessments: {str(e)}", exc_info=True)
        raise HTTPException(status_code=400, detail=f"Failed to retrieve assessments: {str(e)}")


@router.post("/start")
def start_assessment(
    user_id: int,
    theme_id: int = None,
    db: Session = Depends(get_db)
):
    """Start a new assessment for a user."""
    try:
        assessment = Assessment(
            user_id=user_id,
            theme_id=theme_id,
            status="in_progress"
        )
        db.add(assessment)
        db.commit()
        db.refresh(assessment)
        return {
            "assessment_id": assessment.assessment_id,
            "user_id": user_id,
            "status": "in_progress"
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=f"Failed to start assessment: {str(e)}")


@router.post("/submit-answers")
def submit_answers(
    assessment_id: int,
    answers: Dict[int, int],
    db: Session = Depends(get_db)
):
    """Submit answers for an assessment."""
    try:
        assessment = db.query(Assessment).filter(
            Assessment.assessment_id == assessment_id
        ).first()
        
        if not assessment:
            raise HTTPException(status_code=404, detail="Assessment not found")
        
        # Store each answer
        for question_id, response in answers.items():
            answer = Answer(
                assessment_id=assessment_id,
                question_id=int(question_id),
                response=response
            )
            db.add(answer)
        
        db.commit()
        return {
            "message": "Answers submitted successfully",
            "assessment_id": assessment_id,
            "answers_count": len(answers)
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=f"Failed to submit answers: {str(e)}")


@router.post("/calculate-and-store")
async def calculate_and_store_results(
    assessment_id: int,
    user_id: int,
    answers: Dict[int, int],
    db: Session = Depends(get_db)
):
    """
    Calculate superpower scores, generate AI insights, and store everything.
    
    Args:
        assessment_id: Assessment ID
        user_id: User ID
        answers: Dict of {question_id: score}
    """
    try:
        # Verify assessment exists
        assessment = db.query(Assessment).filter(
            Assessment.assessment_id == assessment_id
        ).first()
        
        if not assessment:
            raise HTTPException(status_code=404, detail="Assessment not found")
        
        # Get all superpowers
        superpowers = crud_superpower.list_superpowers(db, skip=0, limit=1000)
        
        superpower_scores = {}
        max_possible_score = {}
        
        # Initialize scores
        for sp in superpowers:
            superpower_scores[sp.sub_type] = 0.0
            max_possible_score[sp.sub_type] = 0.0
        
        # Calculate weighted scores
        for question_id, answer_score in answers.items():
            traits = crud_latent_trait.get_traits_by_question(db, question_id)
            
            for trait in traits:
                sp = crud_superpower.get_superpower(db, trait.superpower_id)
                if sp:
                    superpower_scores[sp.sub_type] += trait.weight * answer_score
                    max_possible_score[sp.sub_type] += trait.weight * 5
        
        # Calculate percentages and build result
        result_data = {}
        for sp in superpowers:
            raw_score = superpower_scores[sp.sub_type]
            max_score = max_possible_score[sp.sub_type]
            percentage = (raw_score / max_score * 100) if max_score > 0 else 0
            
            result_data[sp.sub_type] = {
                "raw_weighted_score": round(raw_score, 2),
                "max_possible_score": round(max_score, 2),
                "percentage_score": round(percentage, 2),
            }
        
        # Store result record
        result = Result(
            assessment_id=assessment_id,
            theme_id=assessment.theme_id,
            raw_score=sum(s["raw_weighted_score"] for s in result_data.values()),
            normalized_score=sum(s["percentage_score"] for s in result_data.values()) / len(result_data) if result_data else 0
        )
        db.add(result)
        db.commit()
        db.refresh(result)
        
        # Generate AI insights using Ollama
        ai_response = await generate_ollama_insights(result_data, user_id)
        formatted_ai_response = format_ai_response(ai_response)
        
        # Store AI summary
        ai_summary = AiSummary(
            assessment_id=assessment_id,
            summary=formatted_ai_response["summary"],
            recommendations=formatted_ai_response["recommendations"],
            other=formatted_ai_response["insights"],
            model_used="ollama-llama3.1"
        )
        db.add(ai_summary)
        db.commit()
        db.refresh(ai_summary)
        
        # Mark assessment as completed
        assessment.status = "completed"
        assessment.completed_at = __import__('datetime').datetime.utcnow()
        assessment.normalized_score = result.normalized_score
        db.commit()
        
        return {
            "assessment_id": assessment_id,
            "result_id": result.result_id,
            "summary_id": ai_summary.summary_id,
            "superpower_scores": result_data,
            "ai_summary": {
                "summary": ai_response.get("summary"),
                "recommendations": ai_response.get("recommendations"),
                "insights": ai_response.get("insights")
            }
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=f"Failed to calculate and store: {str(e)}")


@router.get("/{assessment_id}")
def get_assessment_summary(
    assessment_id: int,
    db: Session = Depends(get_db)
):
    """Get assessment summary, results, and AI insights."""
    try:
        assessment = db.query(Assessment).filter(
            Assessment.assessment_id == assessment_id
        ).first()
        
        if not assessment:
            raise HTTPException(status_code=404, detail="Assessment not found")
        
        result = db.query(Result).filter(
            Result.assessment_id == assessment_id
        ).first()
        
        ai_summary = db.query(AiSummary).filter(
            AiSummary.assessment_id == assessment_id
        ).first()
        
        answers = db.query(Answer).filter(
            Answer.assessment_id == assessment_id
        ).all()
        
        # Recalculate superpower scores from answers
        superpower_scores = {}
        max_possible_score = {}
        superpowers = crud_superpower.list_superpowers(db, skip=0, limit=1000)
        
        # Initialize scores
        for sp in superpowers:
            superpower_scores[sp.sub_type] = 0.0
            max_possible_score[sp.sub_type] = 0.0
        
        # Calculate weighted scores
        for answer in answers:
            traits = crud_latent_trait.get_traits_by_question(db, answer.question_id)
            for trait in traits:
                sp = crud_superpower.get_superpower(db, trait.superpower_id)
                if sp:
                    weighted_contribution = float(trait.weight) * answer.response
                    superpower_scores[sp.sub_type] += weighted_contribution
                    max_possible_score[sp.sub_type] += float(trait.weight) * 5
        
        # Calculate percentages and build result
        superpower_analysis = {}
        for sp in superpowers:
            raw_score = superpower_scores[sp.sub_type]
            max_score = max_possible_score[sp.sub_type]
            percentage = (raw_score / max_score * 100) if max_score > 0 else 0
            
            superpower_analysis[sp.sub_type] = {
                "raw_weighted_score": round(raw_score, 2),
                "max_possible_score": round(max_score, 2),
                "percentage_score": round(percentage, 2),
                "superpower_id": sp.id
            }
        
        return {
            "assessment": {
                "assessment_id": assessment.assessment_id,
                "user_id": assessment.user_id,
                "status": assessment.status,
                "started_at": assessment.started_at,
                "completed_at": assessment.completed_at
            },
            "result": {
                "raw_score": float(result.raw_score) if result else None,
                "normalized_score": float(result.normalized_score) if result else None,
            } if result else None,
            "ai_summary": {
                "summary": ai_summary.summary,
                "recommendations": ai_summary.recommendations.split("\n") if ai_summary and ai_summary.recommendations else [],
                "insights": ai_summary.other,
                "superpower_analysis": superpower_analysis
            } if ai_summary else None,
            "answers_count": len(answers)
        }
    except Exception as e:
        logger.error(f"Failed to retrieve assessment summary: {str(e)}", exc_info=True)
        raise HTTPException(status_code=400, detail=f"Failed to retrieve summary: {str(e)}")


@router.post("/complete")
async def complete_assessment(
    request: AssessmentCompleteRequest,
    db: Session = Depends(get_db)
):
    """
    Complete an entire assessment in one request.
    
    Creates assessment, stores answers, calculates superpower scores,
    generates AI insights, and returns everything in one response.
    
    Request body:
    {
        "user_id": 1,
        "theme_id": 1,
        "answers": {
            "1": 5,
            "2": 4,
            ...
        }
    }
    
    Returns:
        Complete assessment result with superpower scores and AI analysis
    """
    user_id = request.user_id
    theme_id = request.theme_id
    answers = request.answers
    try:
        # 1. Create assessment
        assessment = Assessment(
            user_id=user_id,
            theme_id=theme_id,
            status="in_progress"
        )
        db.add(assessment)
        db.flush()  # Get assessment_id without committing yet
        assessment_id = assessment.assessment_id
        
        # 2. Store answers
        for question_id, response_value in answers.items():
            answer = Answer(
                assessment_id=assessment_id,
                question_id=int(question_id),
                response=int(response_value)
            )
            db.add(answer)
        
        db.commit()
        
        # 3. Get all superpowers and calculate scores using latent traits
        superpowers = crud_superpower.list_superpowers(db, skip=0, limit=1000)
        
        superpower_scores = {}
        max_possible_score = {}
        
        # Initialize scores
        for sp in superpowers:
            superpower_scores[sp.sub_type] = 0.0
            max_possible_score[sp.sub_type] = 0.0
        
        # Calculate weighted scores based on latent trait weights
        for question_id_raw, answer_score in answers.items():
            question_id = int(question_id_raw)
            traits = crud_latent_trait.get_traits_by_question(db, question_id)
            
            for trait in traits:
                sp = crud_superpower.get_superpower(db, trait.superpower_id)
                if sp:
                    weighted_contribution = float(trait.weight) * int(answer_score)
                    superpower_scores[sp.sub_type] += weighted_contribution
                    max_possible_score[sp.sub_type] += float(trait.weight) * 5
        
        # 4. Calculate percentages and normalize scores
        result_data = {}
        total_percentage = 0
        
        for sp in superpowers:
            raw_score = superpower_scores[sp.sub_type]
            max_score = max_possible_score[sp.sub_type]
            percentage = (raw_score / max_score * 100) if max_score > 0 else 0
            
            result_data[sp.sub_type] = {
                "raw_weighted_score": round(raw_score, 2),
                "max_possible_score": round(max_score, 2),
                "percentage_score": round(percentage, 2),
                "superpower_id": sp.id
            }
            total_percentage += percentage
        
        avg_normalized_score = total_percentage / len(result_data) if result_data else 0
        
        # 5. Store result record
        result = Result(
            assessment_id=assessment_id,
            theme_id=theme_id,
            raw_score=sum(s["raw_weighted_score"] for s in result_data.values()),
            normalized_score=round(avg_normalized_score, 2)
        )
        db.add(result)
        db.commit()
        db.refresh(result)
        
        # 6. Generate AI insights using Ollama with latent traits context
        ai_response = await generate_ollama_insights(result_data, user_id)
        formatted_ai_response = format_ai_response(ai_response)
        
        # 7. Store AI summary
        ai_summary = AiSummary(
            assessment_id=assessment_id,
            summary=formatted_ai_response["summary"],
            recommendations=formatted_ai_response["recommendations"],
            other=formatted_ai_response["insights"],
            model_used="ollama-llama3.1"
        )
        db.add(ai_summary)
        db.commit()
        db.refresh(ai_summary)
        
        # 8. Mark assessment as completed
        assessment.status = "completed"
        assessment.completed_at = __import__('datetime').datetime.utcnow()
        assessment.normalized_score = result.normalized_score
        db.commit()
        
        # 9. Return complete assessment data
        return {
            "assessment_id": assessment_id,
            "user_id": user_id,
            "theme_id": theme_id,
            "status": "completed",
            "answers_submitted": len(answers),
            "superpower_analysis": result_data,
            "overall_score": {
                "raw_total": round(result.raw_score, 2),
                "normalized_average": round(result.normalized_score, 2)
            },
            "ai_analysis": {
                "summary": ai_response.get("summary"),
                "recommendations": ai_response.get("recommendations"),
                "insights": ai_response.get("insights"),
                "model_used": "ollama-llama3.1"
            },
            "database_ids": {
                "result_id": result.result_id,
                "summary_id": ai_summary.summary_id
            }
        }
    except Exception as e:
        db.rollback()
        logger.error(f"Assessment completion failed: {str(e)}", exc_info=True)
        raise HTTPException(status_code=400, detail=f"Failed to complete assessment: {str(e)}")
