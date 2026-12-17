from sqlalchemy import (
    Column, Integer, String, Date, Numeric, ForeignKey, DateTime
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database.connection import Base


class Invoice(Base):
    __tablename__ = "invoices"

    id = Column(Integer, primary_key=True, index=True)

    engagement_id = Column(
        Integer,
        ForeignKey("engagements.id"),
        nullable=False
    )

    document_id = Column(
        Integer,
        ForeignKey("documents.id"),
        unique=True
    )

    invoice_number = Column(String(100), nullable=False)
    vendor_name = Column(String(150))
    invoice_date = Column(Date)
    subtotal = Column(Numeric(12, 2))
    tax_amount = Column(Numeric(12, 2))
    total_amount = Column(Numeric(12, 2))

    review_status = Column(String(30), default="Pending")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    engagement = relationship("Engagement", back_populates="invoices")
    document = relationship("Document", back_populates="invoice")