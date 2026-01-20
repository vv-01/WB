from sqlalchemy.orm import Session
from app.models.latent_trait import LatentTraitInference
from app.schemas.latent_trait import LatentTraitInferenceCreate


def create_latent_trait(db: Session, trait: LatentTraitInferenceCreate):
    db_trait = LatentTraitInference(**trait.dict())
    db.add(db_trait)
    db.commit()
    db.refresh(db_trait)
    return db_trait


def get_traits_by_question(db: Session, question_id: int):
    return db.query(LatentTraitInference).filter(LatentTraitInference.question_id == question_id).all()


def get_traits_by_superpower(db: Session, superpower_id: int):
    return db.query(LatentTraitInference).filter(LatentTraitInference.superpower_id == superpower_id).all()


def delete_all_traits(db: Session):
    db.query(LatentTraitInference).delete()
    db.commit()
