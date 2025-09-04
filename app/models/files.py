from sqlalchemy import Column, BigInteger, Text, TIMESTAMP
from sqlalchemy.sql import func
from app.core.database import Base

class Files(Base):
    __tablename__ = "files"

    file_id = Column(BigInteger, primary_key=True, index=True)
    subject_id = Column(BigInteger)
    content_type = Column(Text)
    filename = Column(Text)
    uploaded_at = Column(TIMESTAMP, server_default=func.now())