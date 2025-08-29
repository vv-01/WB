from sqlmodel import SQLModel, create_engine, Session

DATABASE_URL = "sqlite:///./wellbeing.db"
engine = create_engine(DATABASE_URL, echo=True)


def init_db():
    """Create database tables"""
    SQLModel.metadata.create_all(engine)


def get_session():
    """Provide DB session for dependency injection"""
    with Session(engine) as session:
        yield session
