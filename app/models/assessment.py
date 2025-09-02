from sqlalchemy import Column, BigInteger, DateTime, ForeignKey, Integer, Text, TIMESTAMP, Numeric
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base


class Assessment(Base):
    __tablename__ = "assessments"

    assessment_id = Column(BigInteger, primary_key=True, index=True)
    user_id = Column(BigInteger, ForeignKey("users.user_id", ondelete="CASCADE"))
    theme_id = Column(BigInteger, ForeignKey("themes.theme_id", ondelete="CASCADE"))
    started_at = Column(TIMESTAMP, server_default=func.now())
    completed_at = Column(TIMESTAMP, nullable=True)
    status = Column(Text, default="in_progress")
    normalized_score = Column(Numeric(5, 2), nullable=True)

    answers = relationship("Answer", back_populates="assessment", cascade="all, delete-orphan")
    subject_results = relationship("SubjectResult", back_populates="assessment", cascade="all, delete-orphan")


class Answer(Base):
    __tablename__ = "answers"

    answer_id = Column(BigInteger, primary_key=True, index=True)
    assessment_id = Column(BigInteger, ForeignKey("assessments.assessment_id", ondelete="CASCADE"))
    question_id = Column(BigInteger, ForeignKey("questions.question_id"))
    response_value = Column(Integer, nullable=False)
    weight = Column(Numeric(5, 2), nullable=True)
    created_at = Column(TIMESTAMP, server_default=func.now())

    assessment = relationship("Assessment", back_populates="answers")
    question = relationship("Question", back_populates="answers")


class SubjectResult(Base):
    __tablename__ = "subject_results"

    subject_result_id = Column(BigInteger, primary_key=True, index=True)
    assessment_id = Column(BigInteger, ForeignKey("assessments.assessment_id", ondelete="CASCADE"))
    subject_id = Column(BigInteger, ForeignKey("subject_areas.subject_id"))
    raw_score = Column(Numeric(5, 2))
    normalized_score = Column(Numeric(5, 2))
    created_at = Column(TIMESTAMP, server_default=func.now())

    assessment = relationship("Assessment", back_populates="subject_results")
    subject_area = relationship("SubjectArea", back_populates="subject_results")


class SubjectAssessmentAnalysisModel(Base):
    __tablename__ = "subject_assessment_analysis"

    analysis_id = Column(BigInteger, primary_key=True)
    assessment_id = Column(BigInteger, ForeignKey("assessments.assessment_id"))
    subject_id = Column(Text)  # Stored as text per your schema
    summary = Column(Text)
    recommendations = Column(Text)
    created_at = Column(DateTime, default=func.now())
