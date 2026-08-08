from datetime import datetime

from pydantic import BaseModel, Field


class SearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=500)
    document_type: str | None = None
    status: str | None = None
    limit: int = Field(default=20, ge=1, le=100)


class SearchResult(BaseModel):
    document_id: str
    original_filename: str
    document_type: str | None
    status: str
    snippet: str
    score: float
    created_at: datetime


class SearchResponse(BaseModel):
    results: list[SearchResult]
