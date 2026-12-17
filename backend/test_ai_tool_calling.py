
import os
import json

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage, ToolMessage

from app.tools.invoice_tools import verify_invoice_arithmetic

load_dotenv()

# 1. Initialize the LLM
llm = ChatOpenAI(
    model=os.getenv("OPENAI_MODEL")
)

# 2. Make the Python function available to the LLM
tools = [verify_invoice_arithmetic]

llm_with_tools = llm.bind_tools(tools)

# 3. Provide invoice information
messages = [
    SystemMessage(
        content="""
        You are an invoice verification assistant.

        You must use the verify_invoice_arithmetic tool
        to check invoice arithmetic.

        Never calculate or assume the verification result yourself.
        Explain the tool result clearly to the user.
        """
    ),
    HumanMessage(
        content="""
        Please verify this invoice:

        Subtotal: 10000
        Tax: 1800
        Total: 11800

        Is the invoice total correct?
        """
    )
]

# 4. Ask the model
response = llm_with_tools.invoke(messages)

print("\n========== AI TOOL CALL ==========")

if not response.tool_calls:
    raise RuntimeError("The model did not request a tool call.")

# 5. Execute the requested tool
messages.append(response)

for tool_call in response.tool_calls:

    print("Tool requested:", tool_call["name"])
    print("Tool arguments:", tool_call["args"])

    if tool_call["name"] == "verify_invoice_arithmetic":

        result = verify_invoice_arithmetic.invoke(
            tool_call["args"]
        )

        print("\n========== TOOL RESULT ==========")
        print(result)

        messages.append(
            ToolMessage(
                content=json.dumps(result),
                tool_call_id=tool_call["id"]
            )
        )

# 6. Send the tool result back to the model
final_response = llm_with_tools.invoke(messages)

print("\n========== FINAL AI RESPONSE ==========")
print(final_response.text)
