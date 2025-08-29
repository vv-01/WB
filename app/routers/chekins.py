from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from app.schemas import CheckInIn, CheckInOut
from app.db import get_session
from app.models import CheckIn, User

router = APIRouter(prefix="/checkins", tags=["checkins"])


@router.post("/", response_model=CheckInOut)
def create_checkin(payload: CheckInIn, session: Session = Depends(get_session)):
    # Basic validation: user must exist
    user = session.get(User, payload.user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    checkin = CheckIn(
        user_id=payload.user_id,
        energy=payload.energy,
        mood=payload.mood,
        confidence=payload.confidence,
        note=payload.note,
    )
    session.add(checkin)
    session.commit()
    session.refresh(checkin)
    return checkin
