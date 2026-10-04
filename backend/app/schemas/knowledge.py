from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class KnowledgeDocumentCreate(BaseModel):
    title: str
    source_url: Optional[str] = None
    category: Optional[str] = None
    document_type: str = "manual"
    content: str
    status: str = "active"


class KnowledgeDocumentUpdate(BaseModel):
    title: Optional[str] = None
    source_url: Optional[str] = None
    category: Optional[str] = None
    content: Optional[str] = None
    status: Optional[str] = None


class KnowledgeDocumentResponse(BaseModel):
    id: int
    title: str
    source_url: Optional[str] = None
    category: Optional[str] = None
    document_type: str
    status: str
    chunk_count: Optional[int] = 0
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class UnansweredQuestionResponse(BaseModel):
    id: int
    user_id: Optional[int] = None
    question: str
    status: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    user_name: Optional[str] = None

    class Config:
        from_attributes = True


class UnansweredQuestionUpdate(BaseModel):
    status: str


class ActivityLogResponse(BaseModel):
    id: int
    admin_id: Optional[int] = None
    action: str
    description: Optional[str] = None
    created_at: datetime
    admin_name: Optional[str] = None

    class Config:
        from_attributes = True


class CrawlerStatusResponse(BaseModel):
    id: Optional[int] = None
    status: str
    pages_discovered: int = 0
    pages_processed: int = 0
    pages_failed: int = 0
    pages_skipped: int = 0
    pages_duplicate: int = 0
    base_url: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None

    class Config:
        from_attributes = True
