"""
FastAPI Application Entry Point
"""

import logging
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.database.session import create_tables
from app.rag.indexer import get_indexer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown."""
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")

    # Ensure data directories exist
    os.makedirs(settings.VECTOR_STORE_PATH, exist_ok=True)
    os.makedirs(settings.RAW_DATA_PATH, exist_ok=True)
    os.makedirs(settings.PROCESSED_DATA_PATH, exist_ok=True)

    # Create database tables
    try:
        create_tables()
        logger.info("Database tables initialized")
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")

    # Seed initial admin user
    try:
        _seed_admin()
    except Exception as e:
        logger.warning(f"Admin seed skipped: {e}")

    # Load FAISS index
    try:
        indexer = get_indexer()
        if indexer.is_ready():
            logger.info(f"FAISS index loaded: {indexer.index.ntotal} vectors")
        else:
            logger.info("FAISS index empty - run crawler to build knowledge base")
    except Exception as e:
        logger.warning(f"FAISS index not loaded: {e}")

    yield

    logger.info("Application shutting down")


def _seed_admin():
    """Create default admin user if none exists."""
    from app.database.session import SessionLocal
    from app.models.user import User
    from app.core.security import hash_password

    db = SessionLocal()
    try:
        admin_exists = db.query(User).filter(User.role == "admin").first()
        if not admin_exists:
            admin = User(
                name="VVCOE Admin",
                email="admin@vvcoe.org",
                password_hash=hash_password("Admin@123"),
                role="admin",
                is_active=True,
            )
            db.add(admin)
            db.commit()
            logger.info("Default admin created: admin@vvcoe.org / Admin@123")
    finally:
        db.close()


# Create FastAPI app
app = FastAPI(
    title="VVCOE AI College Chatbot API",
    description="AI-powered college information chatbot for V V College of Engineering",
    version=settings.APP_VERSION,
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
from app.routes import auth, chat, admin

app.include_router(auth.router)
app.include_router(chat.router)
app.include_router(admin.router)


# Health check
@app.get("/api/health", tags=["health"])
def health_check():
    from app.services.gemini_service import get_gemini_service
    indexer = get_indexer()
    gemini = get_gemini_service()

    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "gemini_available": gemini.is_available(),
        "index_ready": indexer.is_ready(),
        "index_vectors": indexer.index.ntotal if indexer.index else 0,
    }


@app.get("/", tags=["root"])
def root():
    return {
        "message": "VVCOE AI College Chatbot API",
        "docs": "/api/docs",
        "health": "/api/health",
    }
