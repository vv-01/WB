from sqlalchemy.orm import Session
from app.models.subject_area import SubjectArea
from app.schemas.subject_area import SubjectAreaCreate, SubjectAreaUpdate

def get_subject_areas(db: Session, skip: int = 0, limit: int = 100):
    return db.query(SubjectArea).offset(skip).limit(limit).all()

def get_subject_area(db: Session, subject_id: int):
    return db.query(SubjectArea).filter(SubjectArea.subject_id == subject_id).first()

def get_all_subject_area_by_theme_id(db: Session, theme_id: int):
    return db.query(SubjectArea).filter(SubjectArea.theme_id == theme_id).all()

def create_subject_area(db: Session, subject_area: SubjectAreaCreate):
    db_area = SubjectArea(
        name=subject_area.name,
        description=subject_area.description,
        theme_id=subject_area.theme_id
    )
    db.add(db_area)
    db.commit()
    db.refresh(db_area)
    return db_area

def update_subject_area(db: Session, subject_id: int, subject_update: SubjectAreaUpdate):
    db_area = get_subject_area(db, subject_id)
    if not db_area:
        return None
    if subject_update.name is not None:
        db_area.name = subject_update.name
    if subject_update.description is not None:
        db_area.description = subject_update.description
    if subject_update.theme_id is not None:
        db_area.theme_id = subject_update.theme_id
    db.commit()
    db.refresh(db_area)
    return db_area

def delete_subject_area(db: Session, subject_id: int):
    db_area = get_subject_area(db, subject_id)
    if not db_area:
        return None
    db.delete(db_area)
    db.commit()
    return db_area
