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
        from_attributes = True

class AnswerItem(BaseModel):
    question_id: int
    response_value: int

class BulkAnswerCreate(BaseModel):
    assessment_id: int
    answers: List[AnswerItem]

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
        from_attributes = True


class AssessmentBase(BaseModel):
    user_id: int
    theme_id: int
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
        from_attributes = True

class QuestionOut(BaseModel):
    id: int
    text: str

class SubjectAreaOut(BaseModel):
    id: int
    title: str
    responseKinds: List[str]
    questions: List[QuestionOut]

class AssessmentResponse(BaseModel):
    assessment_id: int
    subject_areas: List[SubjectAreaOut]