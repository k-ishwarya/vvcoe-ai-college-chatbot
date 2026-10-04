from sqlalchemy import Column, Integer, String, DateTime, Text, JSON, Float
from sqlalchemy.sql import func
from app.database.session import Base


class CrawlerJob(Base):
    __tablename__ = "crawler_jobs"

    id = Column(Integer, primary_key=True, index=True)
    status = Column(String(20), default="idle")  # idle, running, completed, failed, stopped
    pages_discovered = Column(Integer, default=0)
    pages_processed = Column(Integer, default=0)
    pages_failed = Column(Integer, default=0)
    pages_skipped = Column(Integer, default=0)
    pages_duplicate = Column(Integer, default=0)
    base_url = Column(String(500), nullable=True)
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    error_message = Column(Text, nullable=True)
    crawled_urls = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    def __repr__(self):
        return f"<CrawlerJob(id={self.id}, status={self.status}, pages={self.pages_processed})>"
