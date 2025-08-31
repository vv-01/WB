from sqlalchemy import Column, BigInteger, Numeric, TIMESTAMP, ForeignKey, func
from app.core.database import Base

class Result(Base):
    __tablename__ = "results"

    result_id = Column(BigInteger, primary_key=True, index=True)
    assessment_id = Column(BigInteger, ForeignKey("assessments.assessment_id", ondelete="CASCADE"))
    theme_id = Column(BigInteger, ForeignKey("themes.theme_id"))
    raw_score = Column(Numeric(5, 2))
    normalized_score = Column(Numeric(5, 2))
    created_at = Column(TIMESTAMP, server_default=func.now())
