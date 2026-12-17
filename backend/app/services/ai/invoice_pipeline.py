
import os
import json

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import (
    SystemMessage,
    HumanMessage,
    ToolMessage
)

from app.services.ai.invoice_extractor import (
    extract_pdf_text,
    extract_invoice_details
)

from app.tools.invoice_tools import verify_invoice_arithmetic

load_dotenv()


def process_invoice_pdf(file_path: str) -> dict:
    """
    Complete invoice processing workflow:
    1. Extract PDF text.
    2. Extract structured invoice details.
    3. Invoke arithmetic verification tool through LangChain.
    4. Generate preliminary review result.
    """

    # STEP 1: Extract PDF text
    invoice_text = extract_pdf_text(file_path)

    # STEP 2: Extract structured invoice details
    invoice = extract_invoice_details(invoice_text)

    invoice_data = invoice.model_dump(mode="json")

    # STEP 3: Check required fields
    required_fields = [
        "invoice_number",
        "vendor_name",
        "invoice_date",
        "subtotal",
        "tax_amount",
        "total_amount"
    ]

    missing_fields = [
        field for field in required_fields
        if invoice_data.get(field) is None
    ]

    if missing_fields:
        return {
            "status": "Needs Review",
            "invoice": invoice_data,
            "verification": None,
            "missing_fields": missing_fields,
            "review_summary": (
                "Invoice extraction is incomplete. "
                "Some required fields are missing."
            )
        }

    # STEP 4: Initialize LLM
    llm = ChatOpenAI(
        model=os.getenv("OPENAI_MODEL")
    )

    tools = [verify_invoice_arithmetic]
    llm_with_tools = llm.bind_tools(tools)

    # STEP 5: Provide extracted invoice information
    messages = [
        SystemMessage(
            content="""
            You are an invoice verification assistant.

            You must call the verify_invoice_arithmetic tool
            using the exact financial values provided by the application.

            Do not modify, invent or recalculate these values.
            """
        ),
        HumanMessage(
            content=f"""
            Verify the arithmetic of this extracted invoice.

            Subtotal: {invoice_data['subtotal']}
            Tax amount: {invoice_data['tax_amount']}
            Total amount: {invoice_data['total_amount']}

            Call the verification tool with these exact values.
            """
        )
    ]

    # STEP 6: Request tool call
    response = llm_with_tools.invoke(messages)

    if not response.tool_calls:
        raise RuntimeError(
            "The AI model did not request invoice verification."
        )

    messages.append(response)

    verification_result = None

    # STEP 7: Execute the requested tool
    for tool_call in response.tool_calls:

        if tool_call["name"] != "verify_invoice_arithmetic":
            raise RuntimeError(
                f"Unexpected tool requested: {tool_call['name']}"
            )

        # Use application-extracted values, not untrusted
        # model-generated arguments.
        tool_arguments = {
            "subtotal": invoice.subtotal,
            "tax_amount": invoice.tax_amount,
            "total_amount": invoice.total_amount
        }

        result = verify_invoice_arithmetic.invoke(
            tool_arguments
        )

        verification_result = result

        messages.append(
            ToolMessage(
                content=json.dumps(result, default=str),
                tool_call_id=tool_call["id"]
            )
        )

    # STEP 8: Generate final AI explanation
    final_response = llm_with_tools.invoke(messages)

    # STEP 9: Determine preliminary review status
    is_valid = verification_result["is_valid"]

    review_status = (
        "Passed" if is_valid else "Needs Review"
    )

    return {
        "status": review_status,
        "invoice": invoice_data,
        "verification": verification_result,
        "missing_fields": [],
        "review_summary": final_response.text
    }
