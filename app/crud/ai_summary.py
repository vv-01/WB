from sqlalchemy.orm import Session
from app.models.ai_summary import AiSummary
from app.schemas.ai_summary import AiSummaryCreate

def create_ai_summary(db: Session, summary: AiSummaryCreate):
    db_summary = AiSummary(
        assessment_id=summary.assessment_id,
        summary=summary.summary,
        recommendations=summary.recommendations,
        model_used=summary.model_used,
        version=summary.version,
    )
    db.add(db_summary)
    db.commit()
    db.refresh(db_summary)
    return db_summary

def get_ai_summary_by_assessment(db: Session, assessment_id: int):
    return db.query(AiSummary).filter(AiSummary.assessment_id == assessment_id).first()

def list_ai_summaries(db: Session, skip: int = 0, limit: int = 100):
    return db.query(AiSummary).offset(skip).limit(limit).all()
