from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from app.db import get_session
from app.models import User, CheckIn, Journal, Analysis
from app.schemas import DashboardOut, UserOut, CheckInOut, JournalOut, AnalysisOut

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/me/{user_id}", response_model=DashboardOut)
def get_personal_dashboard(user_id: int, session: Session = Depends(get_session)):
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # latest 7 checkins
    stmt = select(CheckIn).where(CheckIn.user_id == user_id).order_by(CheckIn.created_at.desc()).limit(7)
    checkins = session.exec(stmt).all()

    # latest journal + analysis (if exists)
    stmt_j = select(Journal).where(Journal.user_id == user_id).order_by(Journal.created_at.desc()).limit(1)
    latest_journal = session.exec(stmt_j).first()

    analysis_obj = None
    latest_journal_out = None
    if latest_journal:
        analysis_obj = session.exec(select(Analysis).where(Analysis.journal_id == latest_journal.id)).first()
        analysis_out = None
        if analysis_obj:
            analysis_out = AnalysisOut(
                sentiment=analysis_obj.sentiment,
                sentiment_score=analysis_obj.sentiment_score,
                summary=analysis_obj.summary,
                reframe=analysis_obj.reframe,
            )
        latest_journal_out = JournalOut(
            id=latest_journal.id,
            user_id=latest_journal.user_id,
            content=latest_journal.content,
            created_at=latest_journal.created_at,
            analysis=analysis_out,
        )

    return DashboardOut(
        user=UserOut(id=user.id, name=user.name, email=user.email),
        recent_checkins=[CheckInOut.from_orm(c) for c in checkins],
        latest_journal=latest_journal_out,
    )
