
from datetime import date
from decimal import Decimal
from sqlalchemy.orm import Session

from app.models.document import Document
from app.models.invoice import Invoice

from app.services.ai.invoice_pipeline import process_invoice_pdf
from app.services.ai.invoice_validation import (
    check_duplicate_invoice,
    check_missing_invoice_fields
)


def process_and_save_invoice(document_id: int, db: Session):

    document = db.query(Document).filter(
        Document.id == document_id
    ).first()

    if not document:
        raise ValueError("Document not found")

    if not document.file_path:
        raise ValueError("Document file path is missing")

    # Step 1: Extract and verify invoice
    result = process_invoice_pdf(document.file_path)
    invoice_data = result["invoice"]

    # Step 2: Check missing fields
    missing_check = check_missing_invoice_fields(invoice_data)

    # Step 3: Find an existing invoice for this document
    invoice = db.query(Invoice).filter(
        Invoice.document_id == document_id
    ).first()

    # Step 4: Check duplicate invoice number within engagement
    duplicate_check = None

    if invoice_data.get("invoice_number"):
        duplicate_check = check_duplicate_invoice(
            invoice_number=invoice_data["invoice_number"],
            engagement_id=document.engagement_id,
            db=db,
            exclude_invoice_id=invoice.id if invoice else None
        )

    # Step 5: Do not save if invoice number is missing
    if not invoice_data.get("invoice_number"):
        return {
            "message": "Invoice requires manual review.",
            "document_id": document_id,
            "review_status": "Needs Review",
            "invoice": invoice_data,
            "missing_fields": missing_check["missing_fields"],
            "duplicate_check": duplicate_check,
            "verification": result["verification"],
            "review_summary": (
                "Invoice number is missing. "
                "The invoice could not be saved."
            )
        }

    # Step 6: Determine review status
    review_status = result["status"]

    if missing_check["has_missing_fields"]:
        review_status = "Needs Review"

    if duplicate_check and duplicate_check["is_duplicate"]:
        review_status = "Needs Review"

    # Step 7: Convert extracted date and amounts
    invoice_date = invoice_data.get("invoice_date")

    if invoice_date:
        invoice_date = date.fromisoformat(invoice_date)

    def to_decimal(value):
        return Decimal(str(value)) if value is not None else None

    # Step 8: Create or update invoice
    if invoice is None:
        invoice = Invoice(
            document_id=document_id,
            engagement_id=document.engagement_id
        )
        db.add(invoice)

    invoice.invoice_number = invoice_data["invoice_number"]
    invoice.vendor_name = invoice_data.get("vendor_name")
    invoice.invoice_date = invoice_date
    invoice.subtotal = to_decimal(invoice_data.get("subtotal"))
    invoice.tax_amount = to_decimal(invoice_data.get("tax_amount"))
    invoice.total_amount = to_decimal(invoice_data.get("total_amount"))
    invoice.review_status = review_status

    # Step 9: Save to database
    try:
        db.commit()
        db.refresh(invoice)
    except Exception:
        db.rollback()
        raise

    return {
        "message": "Invoice processed and saved successfully",
        "invoice_id": invoice.id,
        "document_id": document_id,
        "engagement_id": document.engagement_id,
        "review_status": invoice.review_status,
        "invoice": invoice_data,
        "verification": result["verification"],
        "missing_fields": missing_check["missing_fields"],
        "duplicate_check": duplicate_check,
        "review_summary": result["review_summary"]
    }
