from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Any
from datetime import datetime
import re


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=2000)
    conversation_id: Optional[int] = Field(default=None, ge=1)

    @field_validator("question")
    @classmethod
    def sanitize_question(cls, v: str) -> str:
        cleaned = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", v).strip()
        if not cleaned:
            raise ValueError("Question cannot be empty")
        return cleaned


class SourceInfo(BaseModel):
    title: str
    url: Optional[str] = None
    category: Optional[str] = None


class ChatResponse(BaseModel):
    answer: str
    sources: List[SourceInfo] = []
    conversation_id: int
    message_id: int
    is_answered: bool = True


class MessageResponse(BaseModel):
    id: int
    sender: str
    message: str
    sources: Optional[List[Any]] = None
    created_at: datetime

    class Config:
        from_attributes = True


class ConversationResponse(BaseModel):
    id: int
    title: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    message_count: Optional[int] = 0

    class Config:
        from_attributes = True


class ConversationDetail(BaseModel):
    id: int
    title: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    messages: List[MessageResponse] = []

    class Config:
        from_attributes = True
