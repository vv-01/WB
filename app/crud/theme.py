from sqlalchemy.orm import Session
from app.models.theme import Theme
from app.schemas.theme import ThemeCreate, ThemeUpdate

def get_themes(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Theme).offset(skip).limit(limit).all()

def get_theme(db: Session, theme_id: int):
    return db.query(Theme).filter(Theme.theme_id == theme_id).first()

def create_theme(db: Session, theme: ThemeCreate):
    db_theme = Theme(theme_name=theme.theme_name, description=theme.description)
    db.add(db_theme)
    db.commit()
    db.refresh(db_theme)
    return db_theme

def update_theme(db: Session, theme_id: int, theme_update: ThemeUpdate):
    db_theme = get_theme(db, theme_id)
    if not db_theme:
        return None
    if theme_update.theme_name is not None:
        db_theme.theme_name = theme_update.theme_name
    if theme_update.description is not None:
        db_theme.description = theme_update.description
    db.commit()
    db.refresh(db_theme)
    return db_theme

def delete_theme(db: Session, theme_id: int):
    db_theme = get_theme(db, theme_id)
    if not db_theme:
        return None
    db.delete(db_theme)
    db.commit()
    return db_theme
