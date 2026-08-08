from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    conversation_id: str | None = None
    document_id: str | None = None


class Citation(BaseModel):
    document_id: str
    page_number: int | None = None
    snippet: str


class ChatResponse(BaseModel):
    conversation_id: str
    message: str
    citations: list[Citation] = []


class ConversationRead(BaseModel):
    id: str
    title: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class MessageRead(BaseModel):
    id: str
    role: str
    content: str
    citations_json: list[dict[str, Any]] | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
