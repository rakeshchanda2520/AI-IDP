from pathlib import Path

from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.models.document import Document, DocumentChunk, DocumentPage, ExtractedField, ProcessingJob
from app.models.enums import DocumentStatus, ProcessingJobStatus, ValidationStatus
from app.models.review import ReviewTask, ValidationResult
from app.rag.chunking import chunk_text
from app.services.audit_service import AuditService
from app.services.classification_service import ClassificationService
from app.services.extraction_service import ExtractionService
from app.services.ocr_service import OCRService
from app.services.validation_service import ValidationService


class DocumentProcessingService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.audit = AuditService(db)
        self.ocr = OCRService()
        self.classifier = ClassificationService()
        self.extractor = ExtractionService()
        self.validator = ValidationService()

    def process(self, *, document_id: str, actor_id: str | None = None) -> None:
        document = self.db.get(Document, document_id)
        if document is None:
            return

        job = ProcessingJob(document_id=document.id, status=ProcessingJobStatus.RUNNING)
        self.db.add(job)
        document.status = DocumentStatus.PROCESSING
        self.db.commit()

        try:
            self._clear_previous_processing(document.id)

            ocr_result = self.ocr.extract_text(
                path=Path(document.storage_path),
                content_type=document.content_type,
            )
            document.ocr_text = ocr_result.text
            document.page_count = len(ocr_result.pages)
            for page in ocr_result.pages:
                self.db.add(
                    DocumentPage(
                        document_id=document.id,
                        page_number=page["page_number"],
                        text=page.get("text", ""),
                        ocr_confidence=page.get("confidence"),
                        raw_ocr=page.get("raw"),
                    )
                )
            document.status = DocumentStatus.OCR_COMPLETED

            classification = self.classifier.classify(document.ocr_text or "")
            document.document_type = classification.document_type
            document.classification_confidence = classification.confidence
            document.status = DocumentStatus.CLASSIFIED

            extracted_values = self.extractor.extract(
                document_type=document.document_type,
                text=document.ocr_text or "",
            )
            extracted_map: dict[str, object] = {}
            for value in extracted_values:
                extracted_map[value.name] = value.value_text if value.value_text is not None else value.value_json
                self.db.add(
                    ExtractedField(
                        document_id=document.id,
                        name=value.name,
                        value_text=value.value_text,
                        value_json=value.value_json,
                        confidence=value.confidence,
                        source_page=value.source_page,
                    )
                )
            document.status = DocumentStatus.EXTRACTED

            validation_issues = self.validator.validate(
                document_type=document.document_type,
                fields=extracted_map,
            )
            failed = False
            for issue in validation_issues:
                failed = failed or issue.status == ValidationStatus.FAILED
                self.db.add(
                    ValidationResult(
                        document_id=document.id,
                        rule_code=issue.rule_code,
                        field_name=issue.field_name,
                        status=issue.status,
                        message=issue.message,
                    )
                )

            for index, chunk in enumerate(chunk_text(document.ocr_text or "")):
                self.db.add(DocumentChunk(document_id=document.id, chunk_index=index, text=chunk))

            if failed:
                document.status = DocumentStatus.REVIEW_REQUIRED
                self.db.add(ReviewTask(document_id=document.id, created_by_id=actor_id))
            else:
                document.status = DocumentStatus.VALIDATED

            job.status = ProcessingJobStatus.SUCCEEDED
            self.audit.record(
                action="document.processed",
                entity_type="document",
                entity_id=document.id,
                actor_id=actor_id,
                metadata={"status": document.status.value, "document_type": document.document_type},
            )
            self.db.commit()
        except Exception as exc:
            document.status = DocumentStatus.FAILED
            job.status = ProcessingJobStatus.FAILED
            job.error_message = str(exc)
            self.audit.record(
                action="document.processing_failed",
                entity_type="document",
                entity_id=document.id,
                actor_id=actor_id,
                metadata={"error": str(exc)},
            )
            self.db.commit()
            raise

    def _clear_previous_processing(self, document_id: str) -> None:
        for model in (DocumentPage, ExtractedField, ValidationResult, DocumentChunk):
            self.db.execute(delete(model).where(model.document_id == document_id))
