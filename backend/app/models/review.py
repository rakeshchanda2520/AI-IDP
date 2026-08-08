from sqlalchemy import Enum as SAEnum
from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, IdMixin, TimestampMixin
from app.models.enums import ReviewStatus, ValidationStatus


class ValidationResult(Base, IdMixin, TimestampMixin):
    __tablename__ = "validation_results"

    document_id: Mapped[str] = mapped_column(ForeignKey("documents.id", ondelete="CASCADE"), index=True)
    rule_code: Mapped[str] = mapped_column(String(120), nullable=False)
    field_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    status: Mapped[ValidationStatus] = mapped_column(
        SAEnum(ValidationStatus, native_enum=False),
        nullable=False,
    )
    message: Mapped[str] = mapped_column(Text, nullable=False)


class ReviewTask(Base, IdMixin, TimestampMixin):
    __tablename__ = "review_tasks"

    document_id: Mapped[str] = mapped_column(ForeignKey("documents.id", ondelete="CASCADE"), index=True)
    status: Mapped[ReviewStatus] = mapped_column(
        SAEnum(ReviewStatus, native_enum=False),
        default=ReviewStatus.OPEN,
        index=True,
        nullable=False,
    )
    assigned_to_id: Mapped[str | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    created_by_id: Mapped[str | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    resolution_comment: Mapped[str | None] = mapped_column(Text, nullable=True)


class ReviewComment(Base, IdMixin, TimestampMixin):
    __tablename__ = "review_comments"

    task_id: Mapped[str] = mapped_column(ForeignKey("review_tasks.id", ondelete="CASCADE"), index=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    comment: Mapped[str] = mapped_column(Text, nullable=False)
