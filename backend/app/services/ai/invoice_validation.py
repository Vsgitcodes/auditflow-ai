
from sqlalchemy.orm import Session

from app.models.invoice import Invoice


def check_duplicate_invoice(
    invoice_number: str,
    engagement_id: int,
    db: Session,
    exclude_invoice_id: int | None = None
) -> dict:
    """
    Check whether an invoice number already exists
    within the same engagement.
    """

    query = db.query(Invoice).filter(
        Invoice.invoice_number == invoice_number,
        Invoice.engagement_id == engagement_id
    )

    if exclude_invoice_id is not None:
        query = query.filter(
            Invoice.id != exclude_invoice_id
        )

    existing_invoice = query.first()

    if existing_invoice:
        return {
            "is_duplicate": True,
            "existing_invoice_id": existing_invoice.id,
            "invoice_number": invoice_number,
            "message": (
                "Potential duplicate invoice detected "
                "within this engagement."
            )
        }

    return {
        "is_duplicate": False,
        "existing_invoice_id": None,
        "invoice_number": invoice_number,
        "message": "No duplicate invoice found."
    }


def check_missing_invoice_fields(invoice_data: dict) -> dict:
    """
    Identify missing mandatory invoice fields.
    """

    required_fields = [
        "invoice_number",
        "vendor_name",
        "invoice_date",
        "subtotal",
        "tax_amount",
        "total_amount"
    ]

    missing_fields = [
        field
        for field in required_fields
        if invoice_data.get(field) is None
    ]

    return {
        "has_missing_fields": len(missing_fields) > 0,
        "missing_fields": missing_fields,
        "message": (
            "Required invoice information is missing."
            if missing_fields
            else "All required invoice fields are available."
        )
    }
