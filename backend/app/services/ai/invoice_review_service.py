
from datetime import date
from decimal import Decimal

from sqlalchemy.orm import Session

from app.models.document import Document
from app.models.invoice import Invoice
from app.services.ai.invoice_pipeline import process_invoice_pdf


def process_and_save_invoice(
    document_id: int,
    db: Session
):
    # 1. Find uploaded document
    document = db.query(Document).filter(
        Document.id == document_id
    ).first()

    if not document:
        raise ValueError("Document not found")

    if not document.file_path:
        raise ValueError("Document file path is missing")

    # 2. Process the PDF
    result = process_invoice_pdf(document.file_path)

    invoice_data = result["invoice"]

    # The current database schema requires an invoice number.
    if not invoice_data.get("invoice_number"):
        raise ValueError(
            "Invoice number is missing. Cannot save this invoice "
            "with the current database schema."
        )

    # 3. Convert extracted values to database-compatible types
    invoice_date = invoice_data.get("invoice_date")

    if invoice_date:
        invoice_date = date.fromisoformat(invoice_date)

    def to_decimal(value):
        return Decimal(str(value)) if value is not None else None

    # 4. Check whether this document already has an invoice record
    invoice = db.query(Invoice).filter(
        Invoice.document_id == document_id
    ).first()

    if invoice is None:
        invoice = Invoice(
            document_id=document_id,
            engagement_id=document.engagement_id
        )
        db.add(invoice)

    # 5. Save extracted invoice information
    invoice.invoice_number = invoice_data["invoice_number"]
    invoice.vendor_name = invoice_data.get("vendor_name")
    invoice.invoice_date = invoice_date
    invoice.subtotal = to_decimal(invoice_data.get("subtotal"))
    invoice.tax_amount = to_decimal(invoice_data.get("tax_amount"))
    invoice.total_amount = to_decimal(invoice_data.get("total_amount"))
    invoice.review_status = result["status"]

    try:
        db.commit()
        db.refresh(invoice)
    except Exception:
        db.rollback()
        raise

    # 6. Return processing result and database ID
    return {
        "message": "Invoice processed and saved successfully",
        "invoice_id": invoice.id,
        "document_id": document_id,
        "engagement_id": document.engagement_id,
        "review_status": invoice.review_status,
        "invoice": result["invoice"],
        "verification": result["verification"],
        "missing_fields": result["missing_fields"],
        "review_summary": result["review_summary"]
    }
