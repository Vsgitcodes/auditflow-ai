
from decimal import Decimal
from langchain.tools import tool


@tool
def verify_invoice_arithmetic(
    subtotal: Decimal,
    tax_amount: Decimal,
    total_amount: Decimal
) -> dict:
    """
    Verify whether an invoice total equals subtotal plus tax.
    Use this tool to check invoice arithmetic.
    """

    expected_total = subtotal + tax_amount
    difference = abs(expected_total - total_amount)

    return {
        "is_valid": difference == Decimal("0.00"),
        "expected_total": str(expected_total),
        "actual_total": str(total_amount),
        "difference": str(difference),
        "message": (
            "Invoice arithmetic matches."
            if difference == Decimal("0.00")
            else "Invoice arithmetic mismatch detected."
        )
    }
