from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models.document import Document, ExtractedField
from app.schemas.document import ExtractedFieldUpdate


class FieldService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def replace_document_fields(
        self,
        *,
        document: Document,
        fields: list[ExtractedFieldUpdate],
    ) -> list[ExtractedField]:
        self.db.execute(delete(ExtractedField).where(ExtractedField.document_id == document.id))
        saved_fields = [
            ExtractedField(
                document_id=document.id,
                name=field.name,
                value_text=field.value_text,
                value_json=field.value_json,
                confidence=field.confidence,
                source_page=field.source_page,
            )
            for field in fields
        ]
        self.db.add_all(saved_fields)
        self.db.commit()
        return list(self.db.scalars(select(ExtractedField).where(ExtractedField.document_id == document.id)).all())
