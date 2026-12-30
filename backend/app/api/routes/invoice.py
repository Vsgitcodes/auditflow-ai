
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.services.ai.invoice_review_service import (
    process_and_save_invoice
)

router = APIRouter(
    prefix="/api/invoices",
    tags=["Invoices"]
)


@router.post("/process/{document_id}")
def process_invoice(
    document_id: int,
    db: Session = Depends(get_db)
):
    try:
        return process_and_save_invoice(document_id, db)

    except ValueError as e:
        raise HTTPException(
            status_code=422,
            detail=str(e)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Invoice processing failed."
        )


@router.get("/{invoice_id}")
def get_invoice(
    invoice_id: int,
    db: Session = Depends(get_db)
):
    from app.models.invoice import Invoice

    invoice = db.query(Invoice).filter(
        Invoice.id == invoice_id
    ).first()

    if not invoice:
        raise HTTPException(
            status_code=404,
            detail="Invoice not found"
        )

    return invoice



@router.get("/engagement/{engagement_id}")
def get_engagement_invoices(
    engagement_id: int,
    db: Session = Depends(get_db)
):
    from app.models.invoice import Invoice

    invoices = (
        db.query(Invoice)
        .filter(Invoice.engagement_id == engagement_id)
        .order_by(Invoice.created_at.desc())
        .all()
    )

    return {
        "engagement_id": engagement_id,
        "total_invoices": len(invoices),
        "invoices": invoices
    }
