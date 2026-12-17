
import os
import pymupdf

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

from app.schemas.invoice import InvoiceExtraction

load_dotenv()


def extract_pdf_text(file_path: str) -> str:
    """Extract text from a text-based PDF."""

    extracted_text = ""

    with pymupdf.open(file_path) as document:
        for page in document:
            extracted_text += page.get_text() + "\n"

    if not extracted_text.strip():
        raise ValueError(
            "No readable text found. OCR is not supported yet."
        )

    return extracted_text


def extract_invoice_details(invoice_text: str) -> InvoiceExtraction:
    """Extract structured invoice information using LangChain."""

    model_name = os.getenv("OPENAI_MODEL", "gpt-6-luna")

    llm = ChatOpenAI(
        model=model_name,
        temperature=1
    )

    structured_llm = llm.with_structured_output(
        InvoiceExtraction
    )

    prompt = f"""
    You are an invoice data extraction assistant.

    Extract the following information from the invoice:

    - Invoice number
    - Vendor name
    - Invoice date
    - Subtotal
    - Tax amount
    - Total amount

    Rules:
    1. Only extract information explicitly present in the document.
    2. Do not invent missing values.
    3. Return null for missing fields.
    4. Do not perform financial calculations.
    5. Extract the vendor issuing the invoice, not the customer.

    Invoice text:

    {invoice_text}
    """

    return structured_llm.invoke(prompt)
