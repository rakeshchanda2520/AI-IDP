from pydantic import BaseModel


class DashboardSummary(BaseModel):
    total_documents: int
    processed_documents: int
    failed_documents: int
    pending_reviews: int
    approved_documents: int
    documents_by_type: dict[str, int]
