from uuid import UUID, uuid4

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.schemas import BookOut, ChatRequest, ChatResponse, RecommendationItem
from app.rag.generator import DeepSeekGenerator
from app.rag.retriever import BookRetriever, RetrievedBook
from app.services.intent_service import ChatIntent, IntentService

settings = get_settings()


class RecommendationService:
    def __init__(self) -> None:
        self.retriever = BookRetriever()
        self.generator = DeepSeekGenerator()
        self.intent_service = IntentService()

    def _ensure_session(self, db: Session, session_id: UUID) -> None:
        db.execute(
            text(
                """
                INSERT INTO chat_sessions (id, updated_at)
                VALUES (:session_id, NOW())
                ON CONFLICT (id) DO UPDATE SET updated_at = EXCLUDED.updated_at
                """
            ),
            {"session_id": session_id},
        )

    def _save_message(self, db: Session, session_id: UUID, role: str, content: str) -> None:
        db.execute(
            text(
                """
                INSERT INTO chat_messages (session_id, role, content)
                VALUES (:session_id, :role, :content)
                """
            ),
            {
                "session_id": session_id,
                "role": role,
                "content": content,
            },
        )
        db.execute(
            text("UPDATE chat_sessions SET updated_at = NOW() WHERE id = :session_id"),
            {"session_id": session_id},
        )

    def _load_history(self, db: Session, session_id: UUID) -> list[dict[str, str]]:
        rows = db.execute(
            text(
                """
                SELECT role, content
                FROM chat_messages
                WHERE session_id = :session_id
                ORDER BY created_at DESC
                LIMIT :limit
                """
            ),
            {
                "session_id": session_id,
                "limit": settings.max_history_messages,
            },
        ).mappings().all()

        return [dict(row) for row in reversed(rows)]

    def _reason(self, book: RetrievedBook) -> str:
        chunks: list[str] = []
        if book.genres:
            chunks.append(f"Genre kuat: {', '.join(book.genres[:3])}")
        if book.average_rating is not None:
            chunks.append(f"Rating Goodreads: {book.average_rating:.2f}")
        if book.publication_year:
            chunks.append(f"Terbit {book.publication_year}")
        chunks.append(f"Semantic match score: {book.score:.3f}")
        return " | ".join(chunks)

    def recommend(self, db: Session, payload: ChatRequest) -> ChatResponse:
        session_id = payload.session_id or uuid4()
        top_k = payload.top_k or settings.default_top_k

        self._ensure_session(db, session_id)

        decision = self.intent_service.route(payload.message)

        retrieved: list[RetrievedBook] = []
        if decision.intent == ChatIntent.BOOK_RECOMMENDATION:
            history = self._load_history(db, session_id)
            retrieved = self.retriever.retrieve(db, payload.message, top_k=top_k)
            reply = self.generator.generate_reply(payload.message, history, retrieved)
        else:
            reply = decision.reply or (
                "Aku bisa bantu rekomendasi buku. Coba kirim preferensi genre atau tema bacaanmu."
            )

        self._save_message(db, session_id, "user", payload.message)
        self._save_message(db, session_id, "assistant", reply)

        recommendations = [
            RecommendationItem(
                book=BookOut(
                    id=book.id,
                    source_book_id=book.source_book_id,
                    title=book.title,
                    authors=book.authors,
                    genres=book.genres,
                    description=book.description,
                    average_rating=book.average_rating,
                    ratings_count=book.ratings_count,
                    publication_year=book.publication_year,
                    publisher=book.publisher,
                    language_code=book.language_code,
                ),
                score=book.score,
                reason=self._reason(book),
            )
            for book in retrieved
        ]

        return ChatResponse(
            session_id=session_id,
            reply=reply,
            recommendations=recommendations,
        )
