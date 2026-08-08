from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.search import SearchRequest, SearchResponse
from app.services.access_control import can_view_all_documents
from app.services.search_service import SearchService

router = APIRouter()


@router.post("", response_model=SearchResponse)
def search_documents(
    payload: SearchRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> SearchResponse:
    owner_id = None if can_view_all_documents(current_user) else current_user.id
    results = SearchService(db).search(payload, owner_id=owner_id)
    return SearchResponse(results=results)


@router.post("/semantic", response_model=SearchResponse)
def semantic_search_documents(
    payload: SearchRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> SearchResponse:
    owner_id = None if can_view_all_documents(current_user) else current_user.id
    results = SearchService(db).search(payload, owner_id=owner_id)
    return SearchResponse(results=results)
