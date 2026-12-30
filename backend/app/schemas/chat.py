
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    conversation_id: str = Field(
        min_length=1,
        description="Unique ID for the conversation"
    )

    message: str = Field(
        min_length=1,
        description="User's message"
    )
