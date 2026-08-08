from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.document import Document
from app.models.enums import DocumentStatus, ReviewStatus
from app.models.review import ReviewComment, ReviewTask, ValidationResult
from app.services.audit_service import AuditService


class ReviewService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.audit = AuditService(db)

    def list_tasks(self, *, only_open: bool = True) -> list[ReviewTask]:
        statement = select(ReviewTask).order_by(ReviewTask.created_at.desc())
        if only_open:
            statement = statement.where(ReviewTask.status == ReviewStatus.OPEN)
        return list(self.db.scalars(statement).all())

    def get_task(self, task_id: str) -> ReviewTask:
        task = self.db.get(ReviewTask, task_id)
        if task is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Review task not found.")
        return task

    def get_validation_results(self, document_id: str) -> list[ValidationResult]:
        return list(
            self.db.scalars(
                select(ValidationResult)
                .where(ValidationResult.document_id == document_id)
                .order_by(ValidationResult.created_at.desc())
            ).all()
        )

    def approve(self, *, task_id: str, actor_id: str, comment: str | None = None) -> ReviewTask:
        task = self.get_task(task_id)
        document = self.db.get(Document, task.document_id)
        if document is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")
        task.status = ReviewStatus.APPROVED
        task.resolution_comment = comment
        document.status = DocumentStatus.APPROVED
        self.audit.record(
            action="review.approved",
            entity_type="review_task",
            entity_id=task.id,
            actor_id=actor_id,
            metadata={"document_id": document.id},
        )
        self.db.commit()
        self.db.refresh(task)
        return task

    def reject(self, *, task_id: str, actor_id: str, comment: str | None = None) -> ReviewTask:
        task = self.get_task(task_id)
        document = self.db.get(Document, task.document_id)
        if document is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")
        task.status = ReviewStatus.REJECTED
        task.resolution_comment = comment
        document.status = DocumentStatus.REJECTED
        self.audit.record(
            action="review.rejected",
            entity_type="review_task",
            entity_id=task.id,
            actor_id=actor_id,
            metadata={"document_id": document.id},
        )
        self.db.commit()
        self.db.refresh(task)
        return task

    def add_comment(self, *, task_id: str, actor_id: str, comment: str) -> ReviewComment:
        task = self.get_task(task_id)
        review_comment = ReviewComment(task_id=task.id, user_id=actor_id, comment=comment)
        self.db.add(review_comment)
        self.audit.record(
            action="review.comment_added",
            entity_type="review_task",
            entity_id=task.id,
            actor_id=actor_id,
        )
        self.db.commit()
        self.db.refresh(review_comment)
        return review_comment
