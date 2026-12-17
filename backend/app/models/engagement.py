from sqlalchemy import Column, Integer, String, Date, ForeignKey
from sqlalchemy.orm import relationship

from app.database.connection import Base


class Engagement(Base):
    __tablename__ = "engagements"

    id = Column(Integer, primary_key=True, index=True)

    client_id = Column(Integer, ForeignKey("clients.id"), nullable=False)

    name = Column(String(150), nullable=False)
    period_start = Column(Date)
    period_end = Column(Date)
    status = Column(String(30), default="In Progress")

    client = relationship("Client", back_populates="engagements")

    documents = relationship("Document", back_populates="engagement")
    invoices = relationship("Invoice", back_populates="engagement")