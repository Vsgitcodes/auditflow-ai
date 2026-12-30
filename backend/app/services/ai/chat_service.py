
import os

from dotenv import load_dotenv

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.runnables import RunnableLambda
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_core.messages import ToolMessage

from app.tools.auditflow_tools import get_all_clients

load_dotenv()

# Conversation memory
chat_histories = {}


def get_session_history(session_id: str):
    if session_id not in chat_histories:
        chat_histories[session_id] = InMemoryChatMessageHistory()

    return chat_histories[session_id]


# Initialize model
model = ChatOpenAI(
    model=os.getenv("OPENAI_MODEL")
)

# Register tools
tools = [get_all_clients]
tools_by_name = {tool.name: tool for tool in tools}

model_with_tools = model.bind_tools(tools)


# Chat prompt
prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        You are AuditFlow AI, an assistant for audit engagement management.

        You can retrieve application data using the available tools.

        When a user asks about clients, use get_all_clients.

        Never invent client information.
        Never assume database records.
        Answer clearly and professionally.
        """
    ),
    MessagesPlaceholder(variable_name="history"),
    ("human", "{question}")
])


# Execute AI and tool calls
def run_chat(inputs: dict):

    messages = prompt.invoke(inputs).to_messages()

    response = model_with_tools.invoke(messages)

    while response.tool_calls:

        messages.append(response)

        for tool_call in response.tool_calls:

            tool_name = tool_call["name"]

            if tool_name not in tools_by_name:
                raise ValueError(f"Unknown tool: {tool_name}")

            tool_result = tools_by_name[tool_name].invoke(
                tool_call["args"]
            )

            messages.append(
                ToolMessage(
                    content=str(tool_result),
                    tool_call_id=tool_call["id"]
                )
            )

        response = model_with_tools.invoke(messages)

    return {"answer": response}


# Create runnable chain
chat_chain = RunnableLambda(run_chat)


# Add conversation memory
chat_with_memory = RunnableWithMessageHistory(
    chat_chain,
    get_session_history,
    input_messages_key="question",
    history_messages_key="history",
    output_messages_key="answer"
)


# Main chat function
def chat_with_auditflow(message: str, conversation_id: str):

    response = chat_with_memory.invoke(
        {"question": message},
        config={
            "configurable": {
                "session_id": conversation_id
            }
        }
    )

    return response["answer"].text
