from sqlalchemy import Column, BigInteger, Text, Numeric, Boolean, ForeignKey, TIMESTAMP, func
from sqlalchemy.orm import relationship
from app.core.database import Base

class Question(Base):
    __tablename__ = "questions"

    question_id = Column(BigInteger, primary_key=True, index=True)
    subject_id = Column(BigInteger, ForeignKey("subject_areas.subject_id", ondelete="CASCADE"))
    text = Column(Text, nullable=False)
    weight = Column(Numeric(5, 2), default=1.0)
    scale_min = Column(Numeric, default=1)
    scale_max = Column(Numeric, default=5)
    is_active = Column(Boolean, default=True)
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())

    subject_area = relationship("SubjectArea", back_populates="questions")
    answers = relationship("Answer", back_populates="question")
    trait_inferences = relationship("LatentTraitInference", back_populates="question")
