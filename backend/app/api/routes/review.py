from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import require_roles
from app.db.session import get_db
from app.models.enums import RoleName
from app.models.review import ReviewTask, ValidationResult
from app.models.user import User
from app.schemas.review import (
    ReviewCommentRequest,
    ReviewDecisionRequest,
    ReviewTaskRead,
    ValidationResultRead,
)
from app.services.review_service import ReviewService

router = APIRouter()

reviewer_user = require_roles(RoleName.ADMINISTRATOR, RoleName.MANAGER, RoleName.REVIEWER)


@router.get("/tasks", response_model=list[ReviewTaskRead])
def list_review_tasks(
    db: Session = Depends(get_db),
    _: User = Depends(reviewer_user),
) -> list[ReviewTask]:
    return ReviewService(db).list_tasks()


@router.get("/tasks/{task_id}", response_model=ReviewTaskRead)
def get_review_task(
    task_id: str,
    db: Session = Depends(get_db),
    _: User = Depends(reviewer_user),
) -> ReviewTask:
    return ReviewService(db).get_task(task_id)


@router.get("/documents/{document_id}/validation-results", response_model=list[ValidationResultRead])
def get_validation_results(
    document_id: str,
    db: Session = Depends(get_db),
    _: User = Depends(reviewer_user),
) -> list[ValidationResult]:
    return ReviewService(db).get_validation_results(document_id)


@router.post("/tasks/{task_id}/approve", response_model=ReviewTaskRead)
def approve_review_task(
    task_id: str,
    payload: ReviewDecisionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(reviewer_user),
) -> ReviewTask:
    return ReviewService(db).approve(task_id=task_id, actor_id=current_user.id, comment=payload.comment)


@router.post("/tasks/{task_id}/reject", response_model=ReviewTaskRead)
def reject_review_task(
    task_id: str,
    payload: ReviewDecisionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(reviewer_user),
) -> ReviewTask:
    return ReviewService(db).reject(task_id=task_id, actor_id=current_user.id, comment=payload.comment)


@router.post("/tasks/{task_id}/comments", status_code=201)
def add_review_comment(
    task_id: str,
    payload: ReviewCommentRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(reviewer_user),
) -> dict[str, str]:
    comment = ReviewService(db).add_comment(
        task_id=task_id,
        actor_id=current_user.id,
        comment=payload.comment,
    )
    return {"id": comment.id}
