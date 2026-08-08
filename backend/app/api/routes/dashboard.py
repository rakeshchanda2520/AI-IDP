from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.document import Document
from app.models.enums import DocumentStatus, ReviewStatus
from app.models.review import ReviewTask
from app.models.user import User
from app.schemas.dashboard import DashboardSummary
from app.services.access_control import can_view_all_documents

router = APIRouter()


@router.get("/summary", response_model=DashboardSummary)
def dashboard_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> DashboardSummary:
    document_filter = [] if can_view_all_documents(current_user) else [Document.owner_id == current_user.id]

    total_documents = db.scalar(select(func.count(Document.id)).where(*document_filter)) or 0
    processed_documents = (
        db.scalar(
            select(func.count(Document.id)).where(
                *document_filter,
                Document.status.in_(
                    [
                        DocumentStatus.VALIDATED,
                        DocumentStatus.APPROVED,
                        DocumentStatus.REVIEW_REQUIRED,
                    ]
                ),
            )
        )
        or 0
    )
    failed_documents = (
        db.scalar(select(func.count(Document.id)).where(*document_filter, Document.status == DocumentStatus.FAILED))
        or 0
    )
    approved_documents = (
        db.scalar(select(func.count(Document.id)).where(*document_filter, Document.status == DocumentStatus.APPROVED))
        or 0
    )
    pending_reviews = (
        db.scalar(
            select(func.count(ReviewTask.id))
            .join(Document, ReviewTask.document_id == Document.id)
            .where(*document_filter, ReviewTask.status == ReviewStatus.OPEN)
        )
        or 0
    )

    documents_by_type_rows = db.execute(
        select(Document.document_type, func.count(Document.id)).where(*document_filter).group_by(Document.document_type)
    ).all()
    documents_by_type = {row[0] or "unknown": row[1] for row in documents_by_type_rows}

    return DashboardSummary(
        total_documents=total_documents,
        processed_documents=processed_documents,
        failed_documents=failed_documents,
        pending_reviews=pending_reviews,
        approved_documents=approved_documents,
        documents_by_type=documents_by_type,
    )
