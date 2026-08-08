import hashlib
import re
from pathlib import Path

from fastapi import HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.document import Document
from app.models.enums import DocumentStatus
from app.services.audit_service import AuditService


class DocumentService:
    allowed_content_types = {
        "application/pdf",
        "image/png",
        "image/jpeg",
        "image/jpg",
        "image/tiff",
        "image/bmp",
        "text/plain",
    }

    def __init__(self, db: Session) -> None:
        self.db = db
        self.audit = AuditService(db)

    async def create_from_upload(self, *, upload: UploadFile, owner_id: str) -> Document:
        content_type = upload.content_type or "application/octet-stream"
        if content_type not in self.allowed_content_types:
            raise HTTPException(
                status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
                detail=f"Unsupported file type: {content_type}",
            )

        safe_filename = self._safe_filename(upload.filename or "document")
        document_dir = settings.storage_dir / "documents"
        document_dir.mkdir(parents=True, exist_ok=True)

        digest = hashlib.sha256()
        max_bytes = settings.max_upload_mb * 1024 * 1024
        total_bytes = 0
        temp_path = document_dir / f"upload-{safe_filename}"

        with temp_path.open("wb") as output:
            while chunk := await upload.read(1024 * 1024):
                total_bytes += len(chunk)
                if total_bytes > max_bytes:
                    temp_path.unlink(missing_ok=True)
                    raise HTTPException(
                        status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                        detail=f"File exceeds maximum upload size of {settings.max_upload_mb} MB.",
                    )
                digest.update(chunk)
                output.write(chunk)

        checksum = digest.hexdigest()
        final_path = document_dir / f"{checksum[:16]}-{safe_filename}"
        if final_path.exists():
            temp_path.unlink(missing_ok=True)
        else:
            temp_path.replace(final_path)

        document = Document(
            owner_id=owner_id,
            original_filename=safe_filename,
            content_type=content_type,
            storage_path=str(final_path),
            status=DocumentStatus.UPLOADED,
            extra_metadata={"sha256": checksum, "size_bytes": total_bytes},
        )
        self.db.add(document)
        self.db.flush()
        self.audit.record(
            action="document.uploaded",
            entity_type="document",
            entity_id=document.id,
            actor_id=owner_id,
            metadata={"filename": safe_filename, "content_type": content_type},
        )
        self.db.commit()
        self.db.refresh(document)
        return document

    def list_documents(self, *, owner_id: str | None = None) -> list[Document]:
        statement = select(Document).order_by(Document.created_at.desc())
        if owner_id is not None:
            statement = statement.where(Document.owner_id == owner_id)
        return list(self.db.scalars(statement).all())

    def get_document(self, document_id: str) -> Document:
        document = self.db.get(Document, document_id)
        if document is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")
        return document

    def mark_queued(self, *, document: Document) -> Document:
        document.status = DocumentStatus.QUEUED
        self.db.commit()
        self.db.refresh(document)
        return document

    @staticmethod
    def _safe_filename(filename: str) -> str:
        sanitized = re.sub(r"[^A-Za-z0-9._-]+", "_", Path(filename).name).strip("._")
        return sanitized or "document"
