from app.db.session import SessionLocal
from app.services.document_processing_service import DocumentProcessingService


def process_document_job(document_id: str, actor_id: str | None = None) -> None:
    db = SessionLocal()
    try:
        DocumentProcessingService(db).process(document_id=document_id, actor_id=actor_id)
    finally:
        db.close()
