from sqlalchemy import Column, BigInteger, Text, ForeignKey, TIMESTAMP, func
from sqlalchemy.orm import relationship
from app.core.database import Base

class SubjectArea(Base):
    __tablename__ = "subject_areas"

    subject_id = Column(BigInteger, primary_key=True, index=True)
    theme_id = Column(BigInteger, ForeignKey("themes.theme_id", ondelete="CASCADE"))
    name = Column(Text, nullable=False)
    description = Column(Text, nullable=True)
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())

    theme = relationship("Theme", back_populates="subject_areas")
    questions = relationship("Question", back_populates="subject_area", cascade="all, delete-orphan")
    subject_results = relationship("SubjectResult", back_populates="subject_area")