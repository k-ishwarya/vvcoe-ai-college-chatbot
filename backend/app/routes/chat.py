from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from typing import List

from app.core.dependencies import get_current_user
from app.core.limiter import limiter
from app.database.session import get_db
from app.models.user import User
from app.models.conversation import Conversation
from app.models.message import ChatMessage
from app.models.knowledge import UnansweredQuestion
from app.rag.retriever import get_retriever
from app.schemas.chat import (
    ChatRequest, ChatResponse, ConversationResponse, ConversationDetail, MessageResponse
)

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
@limiter.limit("30/minute")
def chat(
    request: Request,
    payload: ChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    question = payload.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Question cannot be empty")

    # Get or create conversation
    conversation = None
    if payload.conversation_id:
        conversation = db.query(Conversation).filter(
            Conversation.id == payload.conversation_id,
            Conversation.user_id == current_user.id,
        ).first()
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")

    if not conversation:
        # Create new conversation with question as title
        title = question[:100] if len(question) > 100 else question
        conversation = Conversation(user_id=current_user.id, title=title)
        db.add(conversation)
        db.flush()

    # Get conversation history
    history = []
    if conversation.id:
        messages = db.query(ChatMessage).filter(
            ChatMessage.conversation_id == conversation.id
        ).order_by(ChatMessage.created_at.desc()).limit(10).all()
        history = [{"sender": m.sender, "message": m.message} for m in reversed(messages)]

    # Save user message
    user_msg = ChatMessage(
        conversation_id=conversation.id,
        sender="user",
        message=question,
    )
    db.add(user_msg)

    # RAG pipeline
    retriever = get_retriever()
    result = retriever.answer(question, conversation_history=history)

    answer = result["answer"]
    sources = result["sources"]
    is_answered = result["is_answered"]

    # Save AI message
    ai_msg = ChatMessage(
        conversation_id=conversation.id,
        sender="ai",
        message=answer,
        sources=sources,
    )
    db.add(ai_msg)

    # Track unanswered questions
    if not is_answered:
        uq = UnansweredQuestion(
            user_id=current_user.id,
            question=question,
            status="UNRESOLVED",
        )
        db.add(uq)

    db.commit()
    db.refresh(ai_msg)

    return ChatResponse(
        answer=answer,
        sources=[s for s in sources],
        conversation_id=conversation.id,
        message_id=ai_msg.id,
        is_answered=is_answered,
    )


@router.get("/history", response_model=List[ConversationResponse])
def get_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    conversations = db.query(Conversation).filter(
        Conversation.user_id == current_user.id
    ).order_by(Conversation.updated_at.desc()).all()

    result = []
    for conv in conversations:
        msg_count = db.query(ChatMessage).filter(ChatMessage.conversation_id == conv.id).count()
        result.append(ConversationResponse(
            id=conv.id,
            title=conv.title,
            created_at=conv.created_at,
            updated_at=conv.updated_at,
            message_count=msg_count,
        ))
    return result


@router.get("/{conversation_id}", response_model=ConversationDetail)
def get_conversation(
    conversation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.user_id == current_user.id,
    ).first()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    messages = db.query(ChatMessage).filter(
        ChatMessage.conversation_id == conversation_id
    ).order_by(ChatMessage.created_at).all()

    return ConversationDetail(
        id=conversation.id,
        title=conversation.title,
        created_at=conversation.created_at,
        updated_at=conversation.updated_at,
        messages=[MessageResponse.model_validate(m) for m in messages],
    )


@router.delete("/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_conversation(
    conversation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.user_id == current_user.id,
    ).first()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    db.delete(conversation)
    db.commit()
