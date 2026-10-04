from pydantic import BaseModel
from typing import Optional, List, Any
from datetime import datetime


class ChatRequest(BaseModel):
    question: str
    conversation_id: Optional[int] = None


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
