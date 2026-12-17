
from pydantic import BaseModel, Field
from datetime import date
from decimal import Decimal


class InvoiceExtraction(BaseModel):
    invoice_number: str | None = Field(
        default=None,
        description="Invoice number"
    )

    vendor_name: str | None = Field(
        default=None,
        description="Name of the vendor issuing the invoice"
    )

    invoice_date: date | None = Field(
        default=None,
        description="Invoice issue date in YYYY-MM-DD format"
    )

    subtotal: Decimal | None = Field(
        default=None,
        description="Invoice subtotal before tax"
    )

    tax_amount: Decimal | None = Field(
        default=None,
        description="Total tax amount"
    )

    total_amount: Decimal | None = Field(
        default=None,
        description="Final invoice amount including tax"
    )
