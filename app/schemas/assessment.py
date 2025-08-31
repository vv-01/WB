from typing import Optional, List
from pydantic import BaseModel
from datetime import datetime


class AnswerBase(BaseModel):
    question_id: int
    response_value: int
    weight: Optional[float] = None


class AnswerCreate(AnswerBase):
    pass


class Answer(AnswerBase):
    answer_id: int
    assessment_id: int
    created_at: datetime

    class Config:
        orm_mode = True


class SubjectResultBase(BaseModel):
    subject_id: int
    raw_score: Optional[float] = None
    normalized_score: Optional[float] = None


class SubjectResultCreate(SubjectResultBase):
    pass


class SubjectResult(SubjectResultBase):
    subject_result_id: int
    assessment_id: int
    created_at: datetime

    class Config:
        orm_mode = True


class AssessmentBase(BaseModel):
    user_id: int
    status: Optional[str] = "in_progress"


class AssessmentCreate(AssessmentBase):
    pass


class Assessment(AssessmentBase):
    assessment_id: int
    started_at: datetime
    completed_at: Optional[datetime]
    normalized_score: Optional[float]

    answers: List[Answer] = []
    subject_results: List[SubjectResult] = []

    class Config:
        orm_mode = True
