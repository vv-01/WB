from app.db import init_db, engine
from app.models import User, SQLModel
from sqlmodel import Session, select

def seed():
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        existing = session.exec(select(User).where(User.email == "test@example.com")).first()
        if not existing:
            user = User(name="Test User", email="test@example.com")
            session.add(user)
            session.commit()
            session.refresh(user)
            print(f"✅ Created user: {user.id} - {user.name} ({user.email})")
        else:
            print(f"ℹ️ User already exists: {existing.id} - {existing.name}")

if __name__ == "__main__":
    seed()
