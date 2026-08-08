from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.document import Document
from app.models.enums import DocumentStatus
from app.schemas.search import SearchRequest, SearchResult


class SearchService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def search(
        self,
        request: SearchRequest,
        *,
        document_id: str | None = None,
        owner_id: str | None = None,
    ) -> list[SearchResult]:
        statement = select(Document).order_by(Document.created_at.desc())
        if request.document_type:
            statement = statement.where(Document.document_type == request.document_type)
        if request.status:
            try:
                status_filter = DocumentStatus(request.status)
            except ValueError:
                return []
            statement = statement.where(Document.status == status_filter)
        if document_id:
            statement = statement.where(Document.id == document_id)
        if owner_id:
            statement = statement.where(Document.owner_id == owner_id)

        query_terms = [term for term in request.query.lower().split() if term]
        results: list[SearchResult] = []

        for document in self.db.scalars(statement).all():
            haystack = f"{document.original_filename}\n{document.document_type or ''}\n{document.ocr_text or ''}"
            normalized = haystack.lower()
            score = sum(normalized.count(term) for term in query_terms)
            if score == 0:
                continue
            results.append(
                SearchResult(
                    document_id=document.id,
                    original_filename=document.original_filename,
                    document_type=document.document_type,
                    status=document.status.value,
                    snippet=self._snippet(document.ocr_text or document.original_filename, query_terms),
                    score=float(score),
                    created_at=document.created_at,
                )
            )

        results.sort(key=lambda result: result.score, reverse=True)
        return results[: request.limit]

    @staticmethod
    def _snippet(text: str, terms: list[str]) -> str:
        compact = " ".join(text.split())
        if not compact:
            return ""
        lowered = compact.lower()
        first_index = min((lowered.find(term) for term in terms if term in lowered), default=0)
        start = max(0, first_index - 120)
        end = min(len(compact), first_index + 280)
        return compact[start:end]
