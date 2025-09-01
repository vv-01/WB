from sqlalchemy import Column, BigInteger, Text, TIMESTAMP, ForeignKey, Numeric, func
from app.core.database import Base

class AiSummary(Base):
    __tablename__ = "ai_summaries"

    summary_id = Column(BigInteger, primary_key=True, index=True)
    assessment_id = Column(BigInteger, ForeignKey("assessments.assessment_id", ondelete="CASCADE"))
    summary = Column(Text, nullable=False)
    recommendations = Column(Text)
    other = Column(Text)  # New field to store additional info
    model_used = Column(Text, default="ollama-llama3.1")
    created_at = Column(TIMESTAMP, server_default=func.now())
    version = Column(Numeric, default=1)
