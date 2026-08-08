from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict

from app.models.enums import DocumentStatus


class ExtractedFieldRead(BaseModel):
    id: str
    name: str
    value_text: str | None
    value_json: dict[str, Any] | list[Any] | None
    confidence: float | None
    source_page: int | None

    model_config = ConfigDict(from_attributes=True)


class ExtractedFieldUpdate(BaseModel):
    name: str
    value_text: str | None = None
    value_json: dict[str, Any] | list[Any] | None = None
    confidence: float | None = None
    source_page: int | None = None


class DocumentPageRead(BaseModel):
    id: str
    page_number: int
    text: str
    image_path: str | None
    ocr_confidence: float | None

    model_config = ConfigDict(from_attributes=True)


class DocumentRead(BaseModel):
    id: str
    original_filename: str
    content_type: str
    status: DocumentStatus
    document_type: str | None
    classification_confidence: float | None
    page_count: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DocumentDetail(DocumentRead):
    ocr_text: str | None
    pages: list[DocumentPageRead] = []
    extracted_fields: list[ExtractedFieldRead] = []


class DocumentStatusRead(BaseModel):
    id: str
    status: DocumentStatus
    document_type: str | None
    classification_confidence: float | None

    model_config = ConfigDict(from_attributes=True)


class DocumentFieldPatchRequest(BaseModel):
    fields: list[ExtractedFieldUpdate]
