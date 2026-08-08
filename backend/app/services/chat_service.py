from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.llm_provider import DeterministicPOCLLMProvider, LLMProvider
from app.models.chat import Conversation, Message
from app.schemas.chat import ChatRequest, ChatResponse, Citation
from app.schemas.search import SearchRequest
from app.services.search_service import SearchService


class ChatService:
    def __init__(self, db: Session, llm: LLMProvider | None = None) -> None:
        self.db = db
        self.llm = llm or DeterministicPOCLLMProvider()
        self.search = SearchService(db)

    def answer(
        self,
        *,
        request: ChatRequest,
        user_id: str,
        owner_id: str | None = None,
    ) -> ChatResponse:
        conversation = self._get_or_create_conversation(
            conversation_id=request.conversation_id,
            user_id=user_id,
            title=request.message[:120],
        )

        self.db.add(Message(conversation_id=conversation.id, role="user", content=request.message))

        evidence = self.search.search(
            SearchRequest(query=request.message, limit=5),
            document_id=request.document_id,
            owner_id=owner_id,
        )
        citations = [
            Citation(document_id=item.document_id, page_number=None, snippet=item.snippet) for item in evidence
        ]

        context = "\n\n".join(
            f"Document {item.document_id} ({item.original_filename}): {item.snippet}" for item in evidence
        )
        prompt = f"Question: {request.message}\n\nRetrieved context:\n{context or 'No matching context found.'}"
        response = self.llm.complete(
            system_prompt="Answer using document context and cite sources when available.",
            user_prompt=prompt,
        )

        if not evidence:
            answer = (
                "I could not find matching document context for that question yet. "
                "Upload and process documents first, or try a more specific query."
            )
        else:
            answer = response.text

        self.db.add(
            Message(
                conversation_id=conversation.id,
                role="assistant",
                content=answer,
                citations_json=[citation.model_dump() for citation in citations],
            )
        )
        self.db.commit()
        return ChatResponse(conversation_id=conversation.id, message=answer, citations=citations)

    def list_conversations(self, *, user_id: str) -> list[Conversation]:
        return list(
            self.db.scalars(
                select(Conversation).where(Conversation.user_id == user_id).order_by(Conversation.updated_at.desc())
            ).all()
        )

    def list_messages(self, *, conversation_id: str, user_id: str) -> list[Message]:
        conversation = self.db.scalar(
            select(Conversation).where(Conversation.id == conversation_id, Conversation.user_id == user_id)
        )
        if conversation is None:
            return []
        return list(
            self.db.scalars(
                select(Message).where(Message.conversation_id == conversation.id).order_by(Message.created_at.asc())
            ).all()
        )

    def _get_or_create_conversation(
        self,
        *,
        conversation_id: str | None,
        user_id: str,
        title: str,
    ) -> Conversation:
        if conversation_id:
            conversation = self.db.scalar(
                select(Conversation).where(Conversation.id == conversation_id, Conversation.user_id == user_id)
            )
            if conversation is not None:
                return conversation

        conversation = Conversation(user_id=user_id, title=title or "New conversation")
        self.db.add(conversation)
        self.db.flush()
        return conversation
