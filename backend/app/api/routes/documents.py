from fastapi import APIRouter, BackgroundTasks, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.document import Document
from app.models.user import User
from app.schemas.document import (
    DocumentDetail,
    DocumentFieldPatchRequest,
    DocumentPageRead,
    DocumentRead,
    DocumentStatusRead,
    ExtractedFieldRead,
)
from app.services.access_control import can_access_document, can_view_all_documents
from app.services.document_service import DocumentService
from app.services.field_service import FieldService
from app.workers.document_tasks import process_document_job

router = APIRouter()


@router.post("", response_model=DocumentRead, status_code=201)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Document:
    service = DocumentService(db)
    document = await service.create_from_upload(upload=file, owner_id=current_user.id)
    document = service.mark_queued(document=document)
    background_tasks.add_task(process_document_job, document.id, current_user.id)
    return document


@router.get("", response_model=list[DocumentRead])
def list_documents(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[Document]:
    owner_id = None if can_view_all_documents(current_user) else current_user.id
    return DocumentService(db).list_documents(owner_id=owner_id)


@router.get("/{document_id}", response_model=DocumentDetail)
def get_document(
    document_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Document:
    document = DocumentService(db).get_document(document_id)
    _ensure_access(current_user, document)
    return document


@router.get("/{document_id}/status", response_model=DocumentStatusRead)
def get_document_status(
    document_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Document:
    document = DocumentService(db).get_document(document_id)
    _ensure_access(current_user, document)
    return document


@router.get("/{document_id}/pages", response_model=list[DocumentPageRead])
def get_document_pages(
    document_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list:
    document = DocumentService(db).get_document(document_id)
    _ensure_access(current_user, document)
    return document.pages


@router.get("/{document_id}/fields", response_model=list[ExtractedFieldRead])
def get_document_fields(
    document_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list:
    document = DocumentService(db).get_document(document_id)
    _ensure_access(current_user, document)
    return document.extracted_fields


@router.patch("/{document_id}/fields", response_model=list[ExtractedFieldRead])
def replace_document_fields(
    document_id: str,
    payload: DocumentFieldPatchRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list:
    document = DocumentService(db).get_document(document_id)
    _ensure_access(current_user, document)
    return FieldService(db).replace_document_fields(document=document, fields=payload.fields)


@router.post("/{document_id}/process", response_model=DocumentStatusRead)
def process_document(
    document_id: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Document:
    service = DocumentService(db)
    document = service.get_document(document_id)
    _ensure_access(current_user, document)
    service.mark_queued(document=document)
    background_tasks.add_task(process_document_job, document.id, current_user.id)
    return document


def _ensure_access(user: User, document: Document) -> None:
    if not can_access_document(user, document):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have access to this document.",
        )
