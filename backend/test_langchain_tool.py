from decimal import Decimal

from app.tools.invoice_tools import verify_invoice_arithmetic

result = verify_invoice_arithmetic.invoke({
    "subtotal": Decimal("10000"),
    "tax_amount": Decimal("1800"),
    "total_amount": Decimal("11800")
})

print(result)