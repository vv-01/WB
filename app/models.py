from datetime import datetime
from typing import Optional, List
from sqlmodel import SQLModel, Field, Column, JSON, Relationship
from datetime import datetime


class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    email: str


class CheckIn(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    energy: int
    mood: int
    confidence: int
    note: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Journal(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    content: str
    embedding: Optional[List[float]] = Field(sa_column=Column(JSON), default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Analysis(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    journal_id: int = Field(foreign_key="journal.id", unique=True)
    sentiment: Optional[str] = None
    sentiment_score: Optional[float] = None
    summary: Optional[str] = None
    reframe: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

class Questionnaire(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    description: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

    questions: List["Question"] = Relationship(back_populates="questionnaire")


class Question(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    questionnaire_id: int = Field(foreign_key="questionnaire.id")
    text: str
    type: str  # e.g. scale, text, choice

    questionnaire: "Questionnaire" = Relationship(back_populates="questions")
    answers: List["Answer"] = Relationship(back_populates="question")


class Answer(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    question_id: int = Field(foreign_key="question.id")
    response: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # AI analysis
    sentiment_label: Optional[str] = None
    sentiment_score: Optional[float] = None
    summary: Optional[str] = None

    question: "Question" = Relationship(back_populates="answers")