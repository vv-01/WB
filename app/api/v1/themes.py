from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.core.database import SessionLocal
from app.schemas.theme import ThemeCreate, ThemeResponseGetAll, ThemeUpdate, ThemeResponse
from app.crud import theme as crud_theme

router = APIRouter()

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=ThemeResponse)
def create_theme(theme: ThemeCreate, db: Session = Depends(get_db)):
    return crud_theme.create_theme(db, theme)

@router.get("/", response_model=List[ThemeResponse])
def list_themes(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), user_id: int = 1):
    return crud_theme.get_themes(db, skip=skip, limit=limit, user_id=user_id)

@router.get("/all", response_model=List[ThemeResponseGetAll])
def list_all_themes(db: Session = Depends(get_db)):
    return crud_theme.get_theme_list(db)

# @router.get("/{theme_id}", response_model=ThemeResponse)
# def get_theme(theme_id: int, db: Session = Depends(get_db)):
#     db_theme = crud_theme.get_theme(db, theme_id)
#     if not db_theme:
#         raise HTTPException(status_code=404, detail="Theme not found")
#     return db_theme

# @router.put("/{theme_id}", response_model=ThemeResponse)
# def update_theme(theme_id: int, theme_update: ThemeUpdate, db: Session = Depends(get_db)):
#     db_theme = crud_theme.update_theme(db, theme_id, theme_update)
#     if not db_theme:
#         raise HTTPException(status_code=404, detail="Theme not found")
#     return db_theme

# @router.delete("/{theme_id}", response_model=ThemeResponse)
# def delete_theme(theme_id: int, db: Session = Depends(get_db)):
#     db_theme = crud_theme.delete_theme(db, theme_id)
#     if not db_theme:
#         raise HTTPException(status_code=404, detail="Theme not found")
#     return db_theme
