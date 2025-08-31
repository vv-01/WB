from sqlalchemy import Column, BigInteger, Text, TIMESTAMP, func
from app.core.database import Base
from sqlalchemy.orm import relationship

class Theme(Base):
    __tablename__ = "themes"

    theme_id = Column(BigInteger, primary_key=True, index=True)
    theme_name = Column(Text, nullable=False)
    description = Column(Text, nullable=True)
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    subject_areas = relationship("SubjectArea", back_populates="theme", cascade="all, delete")
