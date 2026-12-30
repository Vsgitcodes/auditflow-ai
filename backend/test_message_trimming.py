
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.messages.utils import trim_messages
from langchain_openai import ChatOpenAI
import os
from dotenv import load_dotenv

load_dotenv()

model = ChatOpenAI(model=os.getenv("OPENAI_MODEL"))

history = [
    HumanMessage(content="Hi, how are you?"),
    AIMessage(content="I'm doing well."),
    HumanMessage(content="What is AuditFlow AI?"),
    AIMessage(content="AuditFlow AI helps process invoices."),
    HumanMessage(content="How many clients are registered?"),
    AIMessage(content="There is one registered client."),
]

trimmed_history = trim_messages(
    history,
    max_tokens=30,
    token_counter=model,
    strategy="last",
    start_on="human",
    include_system=False
)

print("\n--- ORIGINAL HISTORY ---")
for message in history:
    print(message.type, ":", message.content)

print("\n--- TRIMMED HISTORY ---")
for message in trimmed_history:
    print(message.type, ":", message.content)
