"""
Admin routes - user management, knowledge management, analytics.
"""

import asyncio
import logging
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks, UploadFile, File, Form
from sqlalchemy.orm import Session
from sqlalchemy import func, desc

from app.core.dependencies import get_current_admin, get_current_user
from app.core.config import settings
from app.database.session import get_db
from app.models.user import User
from app.models.conversation import Conversation
from app.models.message import ChatMessage
from app.models.knowledge import KnowledgeDocument, KnowledgeChunk, UnansweredQuestion, ActivityLog
from app.models.crawler import CrawlerJob
from app.schemas.user import UserResponse, UserUpdate
from app.schemas.knowledge import (
    KnowledgeDocumentCreate, KnowledgeDocumentUpdate, KnowledgeDocumentResponse,
    UnansweredQuestionResponse, UnansweredQuestionUpdate,
    ActivityLogResponse, CrawlerStatusResponse
)
from app.rag.chunker import TextChunker
from app.rag.indexer import get_indexer
from app.services.embedding_service import get_embedding_service
from app.services.document_service import extract_text, clean_text
from app.crawler.scraper import VVCOECrawler

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/admin", tags=["admin"])

# Track active crawl task
_active_crawl_task = None
_stop_event: Optional[asyncio.Event] = None


def log_activity(db: Session, admin_id: int, action: str, description: str):
    """Helper to log admin activities."""
    log = ActivityLog(admin_id=admin_id, action=action, description=description)
    db.add(log)
    db.commit()


# ===== DASHBOARD =====

@router.get("/dashboard")
def get_dashboard(db: Session = Depends(get_db), admin: User = Depends(get_current_admin)):
    total_users = db.query(User).count()
    total_conversations = db.query(Conversation).count()
    total_questions = db.query(ChatMessage).filter(ChatMessage.sender == "user").count()
    total_docs = db.query(KnowledgeDocument).count()

    # Knowledge sources breakdown
    sources_count = db.query(
        KnowledgeDocument.document_type,
        func.count(KnowledgeDocument.id)
    ).group_by(KnowledgeDocument.document_type).all()

    last_crawl = db.query(CrawlerJob).order_by(desc(CrawlerJob.completed_at)).first()

    # Recent questions
    recent_questions = db.query(ChatMessage).filter(
        ChatMessage.sender == "user"
    ).order_by(desc(ChatMessage.created_at)).limit(10).all()

    # Recent users
    recent_users = db.query(User).order_by(desc(User.created_at)).limit(5).all()

    # Indexer status
    indexer = get_indexer()
    index_stats = indexer.get_stats()

    unanswered_count = db.query(UnansweredQuestion).filter(
        UnansweredQuestion.status == "UNRESOLVED"
    ).count()

    return {
        "stats": {
            "total_users": total_users,
            "total_conversations": total_conversations,
            "total_questions": total_questions,
            "total_documents": total_docs,
            "knowledge_sources": dict(sources_count),
            "unanswered_questions": unanswered_count,
        },
        "last_crawl": {
            "status": last_crawl.status if last_crawl else "never",
            "completed_at": last_crawl.completed_at if last_crawl else None,
            "pages_processed": last_crawl.pages_processed if last_crawl else 0,
        },
        "index_status": index_stats,
        "recent_questions": [
            {"question": m.message[:200], "created_at": m.created_at.isoformat()}
            for m in recent_questions
        ],
        "recent_users": [
            {"id": u.id, "name": u.name, "email": u.email, "created_at": u.created_at.isoformat()}
            for u in recent_users
        ],
    }


# ===== USER MANAGEMENT =====

@router.get("/users", response_model=List[dict])
def list_users(
    search: Optional[str] = None,
    page: int = 1,
    limit: int = 20,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    query = db.query(User)
    if search:
        query = query.filter(
            (User.name.ilike(f"%{search}%")) | (User.email.ilike(f"%{search}%"))
        )
    page = max(1, page)
    limit = max(1, min(limit, 100))
    total = query.count()
    users = query.offset((page - 1) * limit).limit(limit).all()

    # Get last activity per user
    result = []
    for u in users:
        last_msg = db.query(ChatMessage).join(Conversation).filter(
            Conversation.user_id == u.id
        ).order_by(desc(ChatMessage.created_at)).first()

        result.append({
            "id": u.id,
            "name": u.name,
            "email": u.email,
            "role": u.role,
            "is_active": u.is_active,
            "created_at": u.created_at.isoformat() if u.created_at else None,
            "last_activity": last_msg.created_at.isoformat() if last_msg else None,
        })

    return result


@router.patch("/users/{user_id}")
def update_user(
    user_id: int,
    payload: UserUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Protect last admin
    if payload.role == "user" or payload.is_active is False:
        if user.role == "admin":
            admin_count = db.query(User).filter(User.role == "admin", User.is_active == True).count()
            if admin_count <= 1 and user.id != admin.id:
                pass
            elif admin_count <= 1 and payload.is_active is False:
                raise HTTPException(status_code=400, detail="Cannot disable the last active admin")

    if payload.role is not None:
        user.role = payload.role
    if payload.is_active is not None:
        user.is_active = payload.is_active
    if payload.name is not None:
        user.name = payload.name

    db.commit()
    log_activity(db, admin.id, "USER_UPDATE", f"Updated user {user.email}: {payload.model_dump(exclude_none=True)}")
    return {"message": "User updated successfully"}


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    if user_id == admin.id:
        raise HTTPException(status_code=400, detail="Cannot delete your own account")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if user.role == "admin":
        admin_count = db.query(User).filter(User.role == "admin", User.is_active == True).count()
        if admin_count <= 1:
            raise HTTPException(status_code=400, detail="Cannot delete the last admin")

    email = user.email
    db.delete(user)
    db.commit()
    log_activity(db, admin.id, "USER_DELETE", f"Deleted user {email}")


# ===== KNOWLEDGE MANAGEMENT =====

@router.get("/knowledge")
def list_knowledge(
    search: Optional[str] = None,
    category: Optional[str] = None,
    doc_type: Optional[str] = None,
    page: int = 1,
    limit: int = 20,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    query = db.query(KnowledgeDocument)
    if search:
        query = query.filter(KnowledgeDocument.title.ilike(f"%{search}%"))
    if category:
        query = query.filter(KnowledgeDocument.category == category)
    if doc_type:
        query = query.filter(KnowledgeDocument.document_type == doc_type)

    total = query.count()
    docs = query.order_by(desc(KnowledgeDocument.created_at)).offset((page - 1) * limit).limit(limit).all()

    result = []
    for doc in docs:
        chunk_count = db.query(KnowledgeChunk).filter(KnowledgeChunk.document_id == doc.id).count()
        result.append({
            "id": doc.id,
            "title": doc.title,
            "source_url": doc.source_url,
            "category": doc.category,
            "document_type": doc.document_type,
            "status": doc.status,
            "chunk_count": chunk_count,
            "created_at": doc.created_at.isoformat() if doc.created_at else None,
            "updated_at": doc.updated_at.isoformat() if doc.updated_at else None,
        })

    return {"items": result, "total": total, "page": page, "limit": limit}


@router.post("/knowledge", status_code=status.HTTP_201_CREATED)
def create_knowledge(
    payload: KnowledgeDocumentCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    doc = KnowledgeDocument(
        title=payload.title,
        source_url=payload.source_url,
        category=payload.category,
        document_type=payload.document_type or "manual",
        content=payload.content,
        status="processing",
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    background_tasks.add_task(_index_document, doc.id, payload.content, {
        "title": payload.title,
        "source_url": payload.source_url or "",
        "category": payload.category or "general",
        "document_type": "manual",
    })
    log_activity(db, admin.id, "KNOWLEDGE_CREATE", f"Created knowledge: {payload.title}")
    return {"id": doc.id, "message": "Knowledge document created and indexing started"}


@router.patch("/knowledge/{doc_id}")
def update_knowledge(
    doc_id: int,
    payload: KnowledgeDocumentUpdate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    doc = db.query(KnowledgeDocument).filter(KnowledgeDocument.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    if payload.title is not None:
        doc.title = payload.title
    if payload.source_url is not None:
        doc.source_url = payload.source_url
    if payload.category is not None:
        doc.category = payload.category
    if payload.content is not None:
        doc.content = payload.content
    if payload.status is not None:
        doc.status = payload.status

    db.commit()

    if payload.content:
        background_tasks.add_task(_reindex_document, doc_id)

    log_activity(db, admin.id, "KNOWLEDGE_UPDATE", f"Updated knowledge: {doc.title}")
    return {"message": "Knowledge document updated"}


@router.delete("/knowledge/{doc_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_knowledge(
    doc_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    doc = db.query(KnowledgeDocument).filter(KnowledgeDocument.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    title = doc.title
    db.delete(doc)
    db.commit()
    background_tasks.add_task(_rebuild_index_from_db)
    log_activity(db, admin.id, "KNOWLEDGE_DELETE", f"Deleted knowledge: {title}")


# ===== DOCUMENT UPLOAD =====

@router.post("/documents/upload")
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    title: str = Form(...),
    category: str = Form("general"),
    source_url: str = Form(""),
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    # Validate file type
    allowed_types = [".pdf", ".docx", ".txt", ".csv"]
    import os
    safe_filename = os.path.basename(file.filename or "")
    ext = os.path.splitext(safe_filename)[1].lower()
    if not safe_filename or ext not in allowed_types:
        raise HTTPException(status_code=400, detail=f"File type not allowed. Allowed: {allowed_types}")

    # Validate file size
    content = await file.read()
    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if len(content) > max_bytes:
        raise HTTPException(status_code=400, detail=f"File too large. Maximum: {settings.MAX_UPLOAD_SIZE_MB}MB")

    # Extract text
    try:
        text = extract_text(content, file.filename)
        text = clean_text(text)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    if not text.strip():
        raise HTTPException(status_code=400, detail="No text content found in the document")

    # Save document
    doc = KnowledgeDocument(
        title=title,
        source_url=source_url or None,
        category=category,
        document_type=ext.lstrip("."),
        content=text[:50000],  # Limit stored content
        status="processing",
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    background_tasks.add_task(_index_document, doc.id, text, {
        "title": title,
        "source_url": source_url or "",
        "category": category,
        "document_type": ext.lstrip("."),
    })

    log_activity(db, admin.id, "DOCUMENT_UPLOAD", f"Uploaded document: {file.filename} → {title}")
    return {"id": doc.id, "message": "Document uploaded and indexing started"}


# ===== CRAWLER =====

@router.post("/crawler/start")
async def start_crawler(
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    global _active_crawl_task, _stop_event

    # Clean up stale running jobs if stop_event is not set/running
    if _stop_event is None or _stop_event.is_set():
        stale = db.query(CrawlerJob).filter(CrawlerJob.status == "running").all()
        for s in stale:
            s.status = "stopped"
        db.commit()

    # Check if already running
    running = db.query(CrawlerJob).filter(CrawlerJob.status == "running").first()
    if running:
        raise HTTPException(status_code=400, detail="Crawler is already running")

    from datetime import datetime, timezone
    job = CrawlerJob(
        status="running",
        base_url=settings.CRAWL_BASE_URL,
        started_at=datetime.now(timezone.utc),
    )
    db.add(job)
    db.commit()
    db.refresh(job)

    _stop_event = asyncio.Event()
    background_tasks.add_task(_run_crawler, job.id, _stop_event)
    log_activity(db, admin.id, "CRAWLER_START", f"Started website crawl: {settings.CRAWL_BASE_URL}")
    return {"job_id": job.id, "message": "Crawler started"}


@router.post("/crawler/stop")
def stop_crawler(
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    global _stop_event
    if _stop_event:
        _stop_event.set()

    running = db.query(CrawlerJob).filter(CrawlerJob.status == "running").first()
    if running:
        from datetime import datetime, timezone
        running.status = "stopped"
        running.completed_at = datetime.now(timezone.utc)
        db.commit()

    log_activity(db, admin.id, "CRAWLER_STOP", "Stopped website crawl")
    return {"message": "Stop signal sent"}


@router.get("/crawler/status", response_model=CrawlerStatusResponse)
def get_crawler_status(
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    job = db.query(CrawlerJob).order_by(desc(CrawlerJob.created_at)).first()
    if not job:
        return CrawlerStatusResponse(status="idle")
    return CrawlerStatusResponse.model_validate(job)


@router.post("/crawler/reindex")
async def reindex_knowledge(
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    background_tasks.add_task(_rebuild_index_from_db)
    log_activity(db, admin.id, "REINDEX", "Triggered knowledge base reindex")
    return {"message": "Reindexing started in background"}


# ===== ANALYTICS =====

@router.get("/analytics")
def get_analytics(
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    from sqlalchemy import text
    from datetime import datetime, timedelta, timezone

    total_questions = db.query(ChatMessage).filter(ChatMessage.sender == "user").count()
    total_convs = db.query(Conversation).count()
    total_users = db.query(User).filter(User.role == "user").count()
    unanswered = db.query(UnansweredQuestion).count()

    # Questions per day (last 7 days)
    seven_days_ago = datetime.now(timezone.utc) - timedelta(days=7)
    recent_msgs = db.query(ChatMessage).filter(
        ChatMessage.sender == "user",
        ChatMessage.created_at >= seven_days_ago,
    ).all()

    questions_per_day = {}
    for msg in recent_msgs:
        day = msg.created_at.date().isoformat()
        questions_per_day[day] = questions_per_day.get(day, 0) + 1

    # Most recent unanswered questions
    unanswered_recent = db.query(UnansweredQuestion).order_by(
        desc(UnansweredQuestion.created_at)
    ).limit(10).all()

    return {
        "totals": {
            "questions": total_questions,
            "conversations": total_convs,
            "users": total_users,
            "unanswered": unanswered,
        },
        "questions_per_day": questions_per_day,
        "unanswered_questions": [
            {"question": q.question, "created_at": q.created_at.isoformat(), "status": q.status}
            for q in unanswered_recent
        ],
    }


# ===== UNANSWERED QUESTIONS =====

@router.get("/unanswered")
def list_unanswered(
    status_filter: Optional[str] = None,
    page: int = 1,
    limit: int = 20,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    query = db.query(UnansweredQuestion)
    if status_filter:
        query = query.filter(UnansweredQuestion.status == status_filter)
    total = query.count()
    items = query.order_by(desc(UnansweredQuestion.created_at)).offset((page - 1) * limit).limit(limit).all()

    result = []
    for q in items:
        user = db.query(User).filter(User.id == q.user_id).first() if q.user_id else None
        result.append({
            "id": q.id,
            "question": q.question,
            "status": q.status,
            "created_at": q.created_at.isoformat(),
            "user_name": user.name if user else "Anonymous",
            "user_email": user.email if user else None,
        })

    return {"items": result, "total": total}


@router.patch("/unanswered/{question_id}")
def update_unanswered(
    question_id: int,
    payload: UnansweredQuestionUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    q = db.query(UnansweredQuestion).filter(UnansweredQuestion.id == question_id).first()
    if not q:
        raise HTTPException(status_code=404, detail="Question not found")
    q.status = payload.status
    db.commit()
    return {"message": "Status updated"}


# ===== ACTIVITY LOGS =====

@router.get("/activity-logs")
def get_activity_logs(
    page: int = 1,
    limit: int = 20,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    total = db.query(ActivityLog).count()
    logs = db.query(ActivityLog).order_by(
        desc(ActivityLog.created_at)
    ).offset((page - 1) * limit).limit(limit).all()

    result = []
    for log in logs:
        admin_user = db.query(User).filter(User.id == log.admin_id).first() if log.admin_id else None
        result.append({
            "id": log.id,
            "action": log.action,
            "description": log.description,
            "created_at": log.created_at.isoformat(),
            "admin_name": admin_user.name if admin_user else "System",
        })

    return {"items": result, "total": total}


# ===== SETTINGS =====

@router.get("/settings")
def get_settings(admin: User = Depends(get_current_admin)):
    from app.services.gemini_service import get_gemini_service
    gemini = get_gemini_service()
    indexer = get_indexer()

    return {
        "crawl_base_url": settings.CRAWL_BASE_URL,
        "crawl_max_pages": settings.CRAWL_MAX_PAGES,
        "crawl_max_depth": settings.CRAWL_MAX_DEPTH,
        "rag_top_k": settings.RAG_TOP_K,
        "rag_similarity_threshold": settings.RAG_SIMILARITY_THRESHOLD,
        "max_upload_size_mb": settings.MAX_UPLOAD_SIZE_MB,
        "gemini_model": settings.GEMINI_MODEL,
        "api_status": "connected" if gemini.is_available() else "disconnected",
        "vector_db_status": "ready" if indexer.is_ready() else "not_ready",
        "vector_total": indexer.index.ntotal if indexer.index else 0,
    }


# ===== BACKGROUND TASKS =====

def _index_document(doc_id: int, content: str, metadata: dict):
    """Index a document into FAISS (runs as background task)."""
    from app.database.session import SessionLocal
    db = SessionLocal()
    try:
        chunker = TextChunker()
        emb_service = get_embedding_service()
        indexer = get_indexer()

        if not emb_service.is_available():
            doc = db.query(KnowledgeDocument).filter(KnowledgeDocument.id == doc_id).first()
            if doc:
                doc.status = "failed"
                db.commit()
            return

        chunks = chunker.chunk_text(content, metadata)
        if not chunks:
            return

        # Delete old chunks
        db.query(KnowledgeChunk).filter(KnowledgeChunk.document_id == doc_id).delete()

        texts = [c["content"] for c in chunks]
        embeddings = emb_service.embed_batch(texts)

        valid_embeddings = []
        valid_metadata = []
        for chunk, emb in zip(chunks, embeddings):
            if emb:
                chunk_record = KnowledgeChunk(
                    document_id=doc_id,
                    chunk_index=chunk["chunk_index"],
                    content=chunk["content"],
                    meta_data=chunk["metadata"],
                )
                db.add(chunk_record)
                valid_embeddings.append(emb)
                valid_metadata.append({
                    **chunk["metadata"],
                    "content": chunk["content"],
                    "document_id": doc_id,
                })

        if valid_embeddings:
            indexer.add_embeddings(valid_embeddings, valid_metadata)

        doc = db.query(KnowledgeDocument).filter(KnowledgeDocument.id == doc_id).first()
        if doc:
            doc.status = "active"
        db.commit()
        logger.info(f"Indexed document {doc_id}: {len(valid_embeddings)} chunks")
    except Exception as e:
        logger.error(f"Index error for doc {doc_id}: {e}")
        db.query(KnowledgeDocument).filter(KnowledgeDocument.id == doc_id).update({"status": "failed"})
        db.commit()
    finally:
        db.close()


def _reindex_document(doc_id: int):
    """Re-index an existing document."""
    from app.database.session import SessionLocal
    db = SessionLocal()
    try:
        doc = db.query(KnowledgeDocument).filter(KnowledgeDocument.id == doc_id).first()
        if not doc or not doc.content:
            return
        metadata = {
            "title": doc.title,
            "source_url": doc.source_url or "",
            "category": doc.category or "general",
            "document_type": doc.document_type,
        }
        db.close()
        _index_document(doc_id, doc.content, metadata)
    except Exception as e:
        logger.error(f"Reindex error for doc {doc_id}: {e}")
    finally:
        db.close()


def _rebuild_index_from_db():
    """Rebuild the entire FAISS index from database chunks."""
    from app.database.session import SessionLocal
    db = SessionLocal()
    try:
        emb_service = get_embedding_service()
        indexer = get_indexer()

        if not emb_service.is_available():
            return

        docs = db.query(KnowledgeDocument).filter(KnowledgeDocument.status == "active").all()
        all_embeddings = []
        all_metadata = []

        for doc in docs:
            chunks = db.query(KnowledgeChunk).filter(KnowledgeChunk.document_id == doc.id).all()
            texts = [c.content for c in chunks]
            embeddings = emb_service.embed_batch(texts)

            for chunk, emb in zip(chunks, embeddings):
                if emb:
                    all_embeddings.append(emb)
                    all_metadata.append({
                        "title": doc.title,
                        "source_url": doc.source_url or "",
                        "category": doc.category or "",
                        "content": chunk.content,
                        "document_id": doc.id,
                    })

        indexer.rebuild(all_embeddings, all_metadata)
        logger.info(f"Rebuilt index with {len(all_embeddings)} vectors")
    except Exception as e:
        logger.error(f"Rebuild error: {e}")
    finally:
        db.close()


async def _run_crawler(job_id: int, stop_event: asyncio.Event):
    """Run the web crawler as a background task."""
    from app.database.session import SessionLocal
    from datetime import datetime, timezone
    db = SessionLocal()
    try:
        crawler = VVCOECrawler(stop_event=stop_event)

        async def progress_cb(stats, page_data):
            try:
                j = db.query(CrawlerJob).filter(CrawlerJob.id == job_id).first()
                if j:
                    j.pages_discovered = stats.get("discovered", 0)
                    j.pages_processed = stats.get("processed", 0)
                    j.pages_failed = stats.get("failed", 0)
                    j.pages_skipped = stats.get("skipped", 0)
                    j.pages_duplicate = stats.get("duplicate", 0)
                    db.commit()
            except Exception as err:
                logger.warning(f"Error in progress_cb: {err}")

        results = await crawler.crawl(progress_callback=progress_cb)

        emb_service = get_embedding_service()
        chunker = TextChunker()
        indexer = get_indexer()

        total_embeddings = []
        total_metadata = []

        for page_data in results:
            # Save to DB
            doc = KnowledgeDocument(
                title=page_data.get("title", page_data["url"]),
                source_url=page_data["url"],
                category=page_data.get("category", "general"),
                document_type="website",
                content=page_data["content"][:20000],
                status="processing",
            )
            db.add(doc)
            db.flush()

            if emb_service.is_available():
                chunks = chunker.chunk_text(page_data["content"], {
                    "title": doc.title,
                    "source_url": page_data["url"],
                    "category": page_data.get("category", "general"),
                    "document_type": "website",
                })

                texts = [c["content"] for c in chunks]
                embeddings = emb_service.embed_batch(texts)

                for chunk, emb in zip(chunks, embeddings):
                    if emb:
                        chunk_record = KnowledgeChunk(
                            document_id=doc.id,
                            chunk_index=chunk["chunk_index"],
                            content=chunk["content"],
                            meta_data=chunk["metadata"],
                        )
                        db.add(chunk_record)
                        total_embeddings.append(emb)
                        total_metadata.append({
                            **chunk["metadata"],
                            "content": chunk["content"],
                            "document_id": doc.id,
                        })

            doc.status = "active"

        # Update FAISS index
        if total_embeddings:
            indexer.add_embeddings(total_embeddings, total_metadata)

        # Update job
        job = db.query(CrawlerJob).filter(CrawlerJob.id == job_id).first()
        if job:
            status_val = "stopped" if stop_event.is_set() else "completed"
            job.status = status_val
            job.pages_discovered = crawler.stats["discovered"]
            job.pages_processed = crawler.stats["processed"]
            job.pages_failed = crawler.stats["failed"]
            job.pages_skipped = crawler.stats["skipped"]
            job.pages_duplicate = crawler.stats["duplicate"]
            job.completed_at = datetime.now(timezone.utc)
            job.crawled_urls = [r["url"] for r in results]

        db.commit()
        logger.info(f"Crawler job {job_id} complete: {len(results)} pages indexed")

    except Exception as e:
        logger.error(f"Crawler job {job_id} failed: {e}")
        job = db.query(CrawlerJob).filter(CrawlerJob.id == job_id).first()
        if job:
            job.status = "failed"
            job.error_message = str(e)
            from datetime import datetime, timezone
            job.completed_at = datetime.now(timezone.utc)
            db.commit()
    finally:
        db.close()
