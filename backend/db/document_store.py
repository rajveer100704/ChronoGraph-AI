"""
ChronoGraph AI — Document Metadata Store
PostgreSQL-backed relational metadata management.
"""
from typing import List, Optional
from datetime import datetime
from sqlmodel import SQLModel, Field, create_engine, Session, select
from backend.config import settings
import logging

logger = logging.getLogger(__name__)

class DocumentMetadata(SQLModel, table=True):
    id: str = Field(primary_key=True)
    title: str
    authors: Optional[str] = None
    publication_date: Optional[str] = None
    source: Optional[str] = None
    topic: Optional[str] = None
    ingestion_timestamp: datetime = Field(default_factory=datetime.utcnow)

engine = create_engine(settings.postgres_url)

def init_db():
    SQLModel.metadata.create_all(engine)
    logger.info("PostgreSQL metadata schema initialized.")

class DocumentStore:
    """Manages document metadata in PostgreSQL."""

    def __init__(self):
        self.engine = engine

    def add_document(self, metadata: DocumentMetadata):
        with Session(self.engine) as session:
            session.add(metadata)
            session.commit()
            session.refresh(metadata)
        return metadata

    def get_all(self, offset: int = 0, limit: int = 100) -> List[DocumentMetadata]:
        with Session(self.engine) as session:
            return session.exec(select(DocumentMetadata).offset(offset).limit(limit)).all()

    def get_by_id(self, doc_id: str) -> Optional[DocumentMetadata]:
        with Session(self.engine) as session:
            return session.get(DocumentMetadata, doc_id)

    def get_by_topic(self, topic: str) -> List[DocumentMetadata]:
        with Session(self.engine) as session:
            return session.exec(select(DocumentMetadata).where(DocumentMetadata.topic == topic)).all()
