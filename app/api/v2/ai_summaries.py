from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Dict

from app.core.database import SessionLocal
from app.crud import latent_trait as crud_latent_trait
from app.crud import superpower as crud_superpower

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/calculate")
def calculate_superpower_scores(
    answers: Dict[int, int],
    db: Session = Depends(get_db)
):
    """
    Calculate superpower scores based on user answers using latent trait inference weights.
    Returns both raw weighted scores and percentage scores.
    
    Args:
        answers: Dictionary mapping question_id to answer_score (1-5)
    """
    try:
        if not answers:
            raise HTTPException(status_code=400, detail="No answers provided")
        
        # Get all superpowers
        superpowers = crud_superpower.list_superpowers(db, skip=0, limit=1000)
        
        superpower_scores = {}
        max_possible_score = {}
        
        # Initialize scores
        for sp in superpowers:
            superpower_scores[sp.sub_type] = 0.0
            max_possible_score[sp.sub_type] = 0.0
        
        # Process each answer
        for question_id, answer_score in answers.items():
            traits = crud_latent_trait.get_traits_by_question(db, question_id)
            
            for trait in traits:
                sp = crud_superpower.get_superpower(db, trait.superpower_id)
                if sp:
                    # Add weighted contribution
                    superpower_scores[sp.sub_type] += trait.weight * answer_score
                    # Track maximum possible score
                    max_possible_score[sp.sub_type] += trait.weight * 5  # Assuming max answer is 5
        
        # Calculate percentages
        results = {}
        for sp in superpowers:
            raw_score = superpower_scores[sp.sub_type]
            max_score = max_possible_score[sp.sub_type]
            
            percentage = (raw_score / max_score * 100) if max_score > 0 else 0
            
            results[sp.sub_type] = {
                "raw_weighted_score": round(raw_score, 2),
                "max_possible_score": round(max_score, 2),
                "percentage_score": round(percentage, 2),
                "superpower_details": {
                    "id": sp.id,
                    "type": sp.type,
                    "in_flow": sp.in_flow,
                    "out_of_flow": sp.out_of_flow,
                    "likes": sp.likes,
                    "dislikes": sp.dislikes,
                    "challenges": sp.challenges,
                    "brought_alive_by": sp.brought_alive_by
                }
            }
        
        return {
            "superpower_scores": results,
            "summary": "Superpower scores calculated successfully based on latent trait inference"
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error calculating scores: {str(e)}")
