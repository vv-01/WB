from sqlalchemy.orm import Session
from app.models.superpower import Superpower
from app.schemas.superpower import SuperpowerCreate


def create_superpower(db: Session, superpower: SuperpowerCreate):
    db_superpower = Superpower(**superpower.dict())
    db.add(db_superpower)
    db.commit()
    db.refresh(db_superpower)
    return db_superpower


def get_superpower(db: Session, superpower_id: int):
    return db.query(Superpower).filter(Superpower.id == superpower_id).first()


def get_superpower_by_subtype(db: Session, sub_type: str):
    return db.query(Superpower).filter(Superpower.sub_type == sub_type).first()


def list_superpowers(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Superpower).offset(skip).limit(limit).all()


def delete_all_superpowers(db: Session):
    db.query(Superpower).delete()
    db.commit()
