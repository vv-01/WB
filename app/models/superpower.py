from sqlalchemy import Column, Integer, String, Text
from app.core.database import Base


class Superpower(Base):
    __tablename__ = "superpowers"

    id = Column(Integer, primary_key=True, index=True)
    sub_type = Column(String(255), unique=True, index=True)
    type = Column(String(100))
    in_flow = Column(Text)
    out_of_flow = Column(Text)
    likes = Column(Text)
    dislikes = Column(Text)
    challenges = Column(Text)
    brought_alive_by = Column(Text)
