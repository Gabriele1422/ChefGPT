from typing import Literal

from pydantic import BaseModel, Field


class TokenUsage(BaseModel):
    input: int = 0
    output: int = 0


class ChatEvent(BaseModel):
    type: Literal["tool", "image", "text", "usage", "error"]
    data: str | TokenUsage


class ChatRequest(BaseModel):
    conversation_id: str
    message: str = Field(min_length=1)
    model: str
    photo: str | None = Field(
        default=None,
        pattern=r"^data:image/",
        description="Photo as a base64 data URL",
    )


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    events: list[ChatEvent]


class ConversationSummary(BaseModel):
    id: str
    title: str
