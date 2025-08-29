from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr


# ---------- User ----------
class UserCreate(BaseModel):
    name: str
    email: EmailStr


class UserOut(BaseModel):
    id: int
    name: str
    email: EmailStr

    class Config:
        from_attributes = True


# ---------- CheckIn ----------
class CheckInIn(BaseModel):
    user_id: int
    energy: int
    mood: int
    confidence: int
    note: Optional[str] = None


class CheckInOut(CheckInIn):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# ---------- Analysis ----------
class AnalysisOut(BaseModel):
    sentiment: Optional[str]
    sentiment_score: Optional[float]
    summary: Optional[str]
    reframe: Optional[str]

    class Config:
        from_attributes = True


# ---------- Journal ----------
class JournalIn(BaseModel):
    user_id: int
    content: str


class JournalOut(BaseModel):
    id: int
    user_id: int
    content: str
    created_at: datetime
    analysis: Optional[AnalysisOut] = None

    class Config:
        from_attributes = True


# ---------- Dashboard ----------
class DashboardOut(BaseModel):
    user: UserOut
    recent_checkins: List[CheckInOut]
    latest_journal: Optional[JournalOut]


# --------- Questionnaires ----------
class QuestionIn(BaseModel):
    text: str
    type: str


class QuestionOut(QuestionIn):
    id: int
    class Config:
        from_attributes = True


class QuestionnaireIn(BaseModel):
    title: str
    description: Optional[str] = None
    questions: List[QuestionIn]


class QuestionnaireOut(BaseModel):
    id: int
    title: str
    description: Optional[str]
    created_at: datetime
    questions: List[QuestionOut] = []

    class Config:
        from_attributes = True


class AnswerIn(BaseModel):
    user_id: int
    question_id: int
    response: str


class AnswerOut(AnswerIn):
    id: int
    created_at: datetime
    sentiment_label: Optional[str] = None
    sentiment_score: Optional[float] = None
    summary: Optional[str] = None

    class Config:
        from_attributes = True

class AnswerContent(BaseModel):
    question_id: int
    response: str


class BulkAnswerIn(BaseModel):
    user_id: int
    questionnaire_id: int
    answers: List[AnswerContent]