"""
FastAPI Application Entry Point - VVCOE Chatbot
"""

import logging
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.core.config import settings
from app.core.limiter import limiter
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

    if settings.is_production and (
        settings.JWT_SECRET == "your-super-secret-jwt-key-change-this-in-production"
        or len(settings.JWT_SECRET) < 32
    ):
        raise RuntimeError("Unsafe JWT_SECRET in production. Set a strong random JWT_SECRET (>= 32 chars).")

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
            default_pw = settings.ADMIN_DEFAULT_PASSWORD or "Admin@123"
            if settings.is_production and not settings.ADMIN_DEFAULT_PASSWORD:
                logger.warning("ADMIN_DEFAULT_PASSWORD not set; using fallback default admin password. Change it immediately after login!")
            admin = User(
                name="VVCOE Admin",
                email=settings.ADMIN_DEFAULT_EMAIL.strip().lower(),
                password_hash=hash_password(default_pw),
                role="admin",
                is_active=True,
            )
            db.add(admin)
            db.commit()
            logger.info(f"Default admin created: {admin.email}")
    finally:
        db.close()


# Create FastAPI app (disable interactive docs in production)
app = FastAPI(
    title="VVCOE AI College Chatbot API",
    description="AI-powered college information chatbot for V V College of Engineering",
    version=settings.APP_VERSION,
    lifespan=lifespan,
    docs_url=None if settings.is_production else "/api/docs",
    redoc_url=None if settings.is_production else "/api/redoc",
    openapi_url=None if settings.is_production else "/api/openapi.json",
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    response.headers["X-XSS-Protection"] = "0"
    if settings.is_production:
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return response


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception(f"Unhandled error on {request.method} {request.url.path}")
    detail = "Internal server error" if settings.is_production else str(exc)
    return JSONResponse(status_code=500, content={"detail": detail})


# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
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
