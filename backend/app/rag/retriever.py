from dataclasses import dataclass

import numpy as np
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.rag.embeddings import get_embedding_service

settings = get_settings()


@dataclass
class RetrievedBook:
    id: int
    source_book_id: str
    title: str
    authors: list[str]
    genres: list[str]
    description: str | None
    average_rating: float | None
    ratings_count: int | None
    publication_year: int | None
    publisher: str | None
    language_code: str | None
    score: float


class BookRetriever:
    def __init__(self) -> None:
        self.embedding_service = get_embedding_service()

    def _fetch_candidate_rows(self, db: Session, query: str) -> list[dict]:
        fts_sql = text(
            """
            SELECT
                b.id,
                b.source_book_id,
                b.title,
                b.authors,
                b.genres,
                b.description,
                b.average_rating,
                b.ratings_count,
                b.publication_year,
                b.publisher,
                b.language_code,
                be.embedding
            FROM books b
            JOIN book_embeddings be ON be.book_id = b.id
            WHERE to_tsvector('english', coalesce(b.title, '') || ' ' || coalesce(b.description, ''))
                @@ websearch_to_tsquery('english', :query)
            ORDER BY b.average_rating DESC NULLS LAST
            LIMIT :limit
            """
        )

        rows = db.execute(
            fts_sql,
            {"query": query, "limit": settings.max_retrieval_candidates},
        ).mappings().all()

        if rows:
            return [dict(row) for row in rows]

        fallback_sql = text(
            """
            SELECT
                b.id,
                b.source_book_id,
                b.title,
                b.authors,
                b.genres,
                b.description,
                b.average_rating,
                b.ratings_count,
                b.publication_year,
                b.publisher,
                b.language_code,
                be.embedding
            FROM books b
            JOIN book_embeddings be ON be.book_id = b.id
            ORDER BY b.average_rating DESC NULLS LAST, b.ratings_count DESC NULLS LAST
            LIMIT :limit
            """
        )

        rows = db.execute(fallback_sql, {"limit": settings.max_retrieval_candidates}).mappings().all()
        return [dict(row) for row in rows]

    def retrieve(self, db: Session, query: str, top_k: int) -> list[RetrievedBook]:
        candidates = self._fetch_candidate_rows(db, query)
        if not candidates:
            return []

        query_vec = np.asarray(self.embedding_service.embed(query), dtype=np.float32)

        ranked: list[RetrievedBook] = []
        for row in candidates:
            emb = np.asarray(row["embedding"], dtype=np.float32)
            denom = float(np.linalg.norm(query_vec) * np.linalg.norm(emb))
            if denom <= 0:
                score = -1.0
            else:
                score = float(np.dot(query_vec, emb) / denom)

            ranked.append(
                RetrievedBook(
                    id=row["id"],
                    source_book_id=row["source_book_id"],
                    title=row["title"],
                    authors=row["authors"] or [],
                    genres=row["genres"] or [],
                    description=row["description"],
                    average_rating=row["average_rating"],
                    ratings_count=row["ratings_count"],
                    publication_year=row["publication_year"],
                    publisher=row["publisher"],
                    language_code=row["language_code"],
                    score=score,
                )
            )

        ranked.sort(key=lambda item: item.score, reverse=True)
        return ranked[:top_k]
