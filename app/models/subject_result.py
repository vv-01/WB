from sqlalchemy import Column, BigInteger, Numeric, TIMESTAMP, ForeignKey, func
from sqlalchemy.orm import relationship
from app.core.database import Base

class SubjectResult(Base):
    __tablename__ = "subject_results"

    subject_result_id = Column(BigInteger, primary_key=True, index=True)
    assessment_id = Column(BigInteger, ForeignKey("assessments.assessment_id", ondelete="CASCADE"))
    subject_id = Column(BigInteger, ForeignKey("subject_areas.subject_id"))
    raw_score = Column(Numeric(5, 2))
    normalized_score = Column(Numeric(5, 2))
    created_at = Column(TIMESTAMP, server_default=func.now())

    # ✅ Correct relationships:
    subject_area = relationship("SubjectArea", back_populates="subject_results")
    assessment = relationship("Assessment", back_populates="subject_results")
