from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.database.connection import Base


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)

    engagement_id = Column(
        Integer,
        ForeignKey("engagements.id"),
        nullable=False
    )

    filename = Column(String(255), nullable=False)
    file_type = Column(String(50))
    file_path = Column(String(500))
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now())

    engagement = relationship("Engagement", back_populates="documents")

    invoice = relationship("Invoice", back_populates="document", uselist=False)