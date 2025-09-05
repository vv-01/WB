from sqlalchemy import case, func
from sqlalchemy.orm import Session
from app.models.assessment import Assessment
from app.models.result import Result
from app.models.theme import Theme
from app.schemas.theme import ThemeCreate, ThemeUpdate

# def get_themes(db: Session, skip: int = 0, limit: int = 100):
#     return db.query(Theme).offset(skip).limit(limit).all()

def get_themes(db: Session, user_id: int, skip: int = 0, limit: int = 100):
    # Subquery to get theme_id and assessment status for this user
    # subq = (
    #     db.query(
    #         Result.theme_id,
    #         Assessment.status.label("assessment_status")
    #     )
    #     .join(Assessment, Result.assessment_id == Assessment.assessment_id)
    #     .filter(Assessment.user_id == user_id)
    #     .subquery()
    # )

    subq = (
        db.query(
            Assessment.theme_id,
            Assessment.status.label("assessment_status"),
            func.row_number().over(
                partition_by=Assessment.theme_id,
                order_by=Assessment.started_at.desc()
            ).label("rnk")
        )
        .filter(Assessment.user_id == user_id)
        .subquery()
    )

    latest_assessments = (
        db.query(
            subq.c.theme_id,
            subq.c.assessment_status
        )
        .filter(subq.c.rnk == 1)
        .subquery()
    )

    # Map assessment status to output status string
    status_case = case(
    (latest_assessments.c.assessment_status == 'completed', 'Done'),
    (latest_assessments.c.assessment_status == 'in_progress', 'In-Progress'),
    (latest_assessments.c.assessment_status == 'abandoned', 'Unavailable'),
    else_='Start'
)

    # Query themes with status (left join on subquery)
    query = (
        db.query(
            Theme.theme_id.label('id'),
            Theme.theme_name.label('title'),
            Theme.description,
            status_case.label('status')
        )
        .outerjoin(latest_assessments, Theme.theme_id == latest_assessments.c.theme_id)
        .order_by(Theme.theme_id.asc())
        .offset(skip)
        .limit(limit)
    )

    results = query.all()
    # Convert SQLAlchemy Row objects to dicts for JSON serialization
    return [dict(r._mapping) for r in results]

def get_theme(db: Session, theme_id: int):
    return db.query(Theme).filter(Theme.theme_id == theme_id).first()

def get_theme_list(db: Session):
    return  db.query(Theme).all()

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
