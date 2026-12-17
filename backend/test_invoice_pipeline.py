
import json

from app.services.ai.invoice_pipeline import process_invoice_pdf

file_path = "uploads/auditflow_sample_invoice.pdf"

try:
    result = process_invoice_pdf(file_path)

    print("\n========== AUDITFLOW AI INVOICE REVIEW ==========\n")

    print(json.dumps(result, indent=4, ensure_ascii=False))

except Exception as e:
    print("\nInvoice processing failed:")
    print(str(e))
