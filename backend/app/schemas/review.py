from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import ReviewStatus, ValidationStatus


class ValidationResultRead(BaseModel):
    id: str
    rule_code: str
    field_name: str | None
    status: ValidationStatus
    message: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ReviewTaskRead(BaseModel):
    id: str
    document_id: str
    status: ReviewStatus
    assigned_to_id: str | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ReviewDecisionRequest(BaseModel):
    comment: str | None = Field(default=None, max_length=2000)


class ReviewCommentRequest(BaseModel):
    comment: str = Field(min_length=1, max_length=2000)
