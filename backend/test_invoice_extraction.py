from app.services.ai.invoice_extractor import (
    extract_pdf_text,
    extract_invoice_details
)

file_path = "uploads/auditflow_sample_invoice.pdf"

try:
    # Extract PDF text
    invoice_text = extract_pdf_text(file_path)

    # Extract structured invoice details
    invoice = extract_invoice_details(invoice_text)

    print("\n========== STRUCTURED INVOICE ==========")

    print(invoice.model_dump_json(indent=4))

except Exception as e:
    print("Invoice extraction failed:", str(e))