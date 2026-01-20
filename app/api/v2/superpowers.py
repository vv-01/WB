from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.core.database import SessionLocal
from app.schemas.superpower import Superpower
from app.crud import superpower as crud_superpower

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/", response_model=List[Superpower])
def list_superpowers(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """List all superpowers"""
    return crud_superpower.list_superpowers(db, skip=skip, limit=limit)


@router.get("/{superpower_id}", response_model=Superpower)
def get_superpower(
    superpower_id: int,
    db: Session = Depends(get_db)
):
    """Get specific superpower"""
    db_superpower = crud_superpower.get_superpower(db, superpower_id)
    if not db_superpower:
        raise HTTPException(status_code=404, detail="Superpower not found")
    return db_superpower
