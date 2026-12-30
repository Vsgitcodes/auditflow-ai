
from app.database.connection import SessionLocal

from app.services.ai.invoice_validation import (
    check_duplicate_invoice,
    check_missing_invoice_fields
)


db = SessionLocal()

try:
    # Test duplicate detection
    duplicate_result = check_duplicate_invoice(
        invoice_number="INV-2026-001",
        engagement_id=1,
        db=db
    )

    print("\n========== DUPLICATE CHECK ==========")
    print(duplicate_result)

    # Test missing field detection
    sample_invoice = {
        "invoice_number": "INV-2026-002",
        "vendor_name": "Demo Vendor",
        "invoice_date": "2026-12-17",
        "subtotal": "5000",
        "tax_amount": None,
        "total_amount": "5900"
    }

    missing_result = check_missing_invoice_fields(
        sample_invoice
    )

    print("\n========== MISSING FIELD CHECK ==========")
    print(missing_result)

finally:
    db.close()
