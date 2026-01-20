from sqlalchemy import Column, Integer, Float, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base


class LatentTraitInference(Base):
    __tablename__ = "latent_trait_inferences"

    id = Column(Integer, primary_key=True, index=True)
    # Match FK to actual column name in questions table
    question_id = Column(Integer, ForeignKey("questions.question_id"), index=True)
    superpower_id = Column(Integer, ForeignKey("superpowers.id"), index=True)
    weight = Column(Float)

    question = relationship("Question", back_populates="trait_inferences")
    superpower = relationship("Superpower")
