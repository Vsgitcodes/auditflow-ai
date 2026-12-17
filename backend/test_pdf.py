from app.services.ai.invoice_extractor import extract_pdf_text

file_path = "uploads/auditflow_sample_invoice.pdf"

try:
    text = extract_pdf_text(file_path)

    print("\n========== EXTRACTED INVOICE TEXT ==========\n")
    print(text)

except Exception as e:
    print("PDF extraction failed:", str(e))