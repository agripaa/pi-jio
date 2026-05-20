import json
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.rag.embeddings import get_embedding_service

settings = get_settings()

BOOK_FILES = [
    "goodreads_books_history_biography.json",
    "goodreads_books_mystery_thriller_crime.json",
    "goodreads_books_romance.json",
    "goodreads_books_young_adult.json",
]

SHELF_STOPWORDS = {
    "to-read",
    "currently-reading",
    "read",
    "favorites",
    "default",
    "owned",
    "kindle",
    "ebook",
    "books",
    "library",
}


@dataclass
class IngestReport:
    processed: int
    inserted_or_updated: int
    skipped: int


class IngestService:
    def __init__(self, dataset_dir: Path) -> None:
        if dataset_dir.is_absolute():
            self.dataset_dir = dataset_dir
        else:
            self.dataset_dir = (Path(__file__).resolve().parents[2] / dataset_dir).resolve()
        self.embedding_service = get_embedding_service()

    @staticmethod
    def _to_int(value: str | int | None) -> int | None:
        if value in (None, ""):
            return None
        try:
            return int(value)
        except (TypeError, ValueError):
            return None

    @staticmethod
    def _to_float(value: str | float | int | None) -> float | None:
        if value in (None, ""):
            return None
        try:
            return float(value)
        except (TypeError, ValueError):
            return None

    def _extract_authors(self, raw: dict) -> list[str]:
        authors = raw.get("authors") or []
        output: list[str] = []
        for author in authors:
            if not isinstance(author, dict):
                continue
            name = author.get("name")
            author_id = author.get("author_id")
            if name:
                output.append(str(name))
            elif author_id:
                output.append(f"author:{author_id}")
        return output[:5]

    def _extract_genres(self, raw: dict, genre_hint: str) -> list[str]:
        shelves = raw.get("popular_shelves") or []
        genres: list[str] = []
        for shelf in shelves:
            if not isinstance(shelf, dict):
                continue
            name = str(shelf.get("name", "")).strip().lower().replace("_", "-")
            if not name or name in SHELF_STOPWORDS:
                continue
            if name not in genres:
                genres.append(name)
            if len(genres) >= 6:
                break

        if genre_hint and genre_hint not in genres:
            genres.append(genre_hint)
        return genres[:6]

    def _book_text(self, book: dict) -> str:
        title = book["title"]
        authors = ", ".join(book["authors"])
        genres = ", ".join(book["genres"])
        description = book.get("description") or ""
        rating = book.get("average_rating")
        return (
            f"Title: {title}\n"
            f"Authors: {authors}\n"
            f"Genres: {genres}\n"
            f"Average rating: {rating}\n"
            f"Description: {description}"
        ).strip()

    def _load_book_rows(
        self,
        source_path: Path,
        limit_per_file: int | None,
    ) -> Iterable[dict]:
        genre_hint = source_path.stem.replace("goodreads_books_", "").replace("_", "-")

        with source_path.open("r", encoding="utf-8") as handle:
            for idx, line in enumerate(handle, start=1):
                if limit_per_file is not None and idx > limit_per_file:
                    break
                line = line.strip()
                if not line:
                    continue

                try:
                    raw = json.loads(line)
                except json.JSONDecodeError:
                    continue

                source_book_id = str(raw.get("book_id") or "").strip()
                title = str(raw.get("title") or "").strip()
                if not source_book_id or not title:
                    continue

                yield {
                    "source_book_id": source_book_id,
                    "title": title,
                    "authors": self._extract_authors(raw),
                    "genres": self._extract_genres(raw, genre_hint=genre_hint),
                    "description": (raw.get("description") or "").strip() or None,
                    "average_rating": self._to_float(raw.get("average_rating")),
                    "ratings_count": self._to_int(raw.get("ratings_count")),
                    "publication_year": self._to_int(raw.get("publication_year")),
                    "publisher": (raw.get("publisher") or "").strip() or None,
                    "language_code": (raw.get("language_code") or "").strip() or None,
                    "isbn": (raw.get("isbn") or "").strip() or None,
                }

    def _upsert_book_batch(self, db: Session, batch: list[dict]) -> int:
        if not batch:
            return 0

        db.execute(
            text(
                """
                INSERT INTO books (
                    source_book_id,
                    title,
                    authors,
                    genres,
                    description,
                    average_rating,
                    ratings_count,
                    publication_year,
                    publisher,
                    language_code,
                    isbn,
                    updated_at
                )
                VALUES (
                    :source_book_id,
                    :title,
                    :authors,
                    :genres,
                    :description,
                    :average_rating,
                    :ratings_count,
                    :publication_year,
                    :publisher,
                    :language_code,
                    :isbn,
                    NOW()
                )
                ON CONFLICT (source_book_id)
                DO UPDATE SET
                    title = EXCLUDED.title,
                    authors = EXCLUDED.authors,
                    genres = EXCLUDED.genres,
                    description = EXCLUDED.description,
                    average_rating = EXCLUDED.average_rating,
                    ratings_count = EXCLUDED.ratings_count,
                    publication_year = EXCLUDED.publication_year,
                    publisher = EXCLUDED.publisher,
                    language_code = EXCLUDED.language_code,
                    isbn = EXCLUDED.isbn,
                    updated_at = NOW()
                """
            ),
            batch,
        )

        source_ids = [row["source_book_id"] for row in batch]
        id_rows = db.execute(
            text(
                """
                SELECT id, source_book_id
                FROM books
                WHERE source_book_id = ANY(:source_ids)
                """
            ),
            {"source_ids": source_ids},
        ).mappings().all()

        id_map = {row["source_book_id"]: row["id"] for row in id_rows}
        texts = [self._book_text(row) for row in batch]
        embeddings = self.embedding_service.embed_batch(texts)

        emb_payload = [
            {
                "book_id": id_map[row["source_book_id"]],
                "embedding": vector,
                "embedding_model": settings.embedding_model,
            }
            for row, vector in zip(batch, embeddings)
            if row["source_book_id"] in id_map
        ]

        if emb_payload:
            db.execute(
                text(
                    """
                    INSERT INTO book_embeddings (book_id, embedding, embedding_model, updated_at)
                    VALUES (:book_id, :embedding, :embedding_model, NOW())
                    ON CONFLICT (book_id)
                    DO UPDATE SET
                        embedding = EXCLUDED.embedding,
                        embedding_model = EXCLUDED.embedding_model,
                        updated_at = NOW()
                    """
                ),
                emb_payload,
            )

        return len(batch)

    def ingest(
        self,
        db: Session,
        limit_per_file: int | None = None,
        batch_size: int = 256,
        only_files: list[str] | None = None,
    ) -> IngestReport:
        processed = 0
        inserted_or_updated = 0
        skipped = 0

        file_names = only_files or BOOK_FILES

        for file_name in file_names:
            file_path = self.dataset_dir / file_name
            if not file_path.exists():
                continue

            batch: list[dict] = []
            for row in self._load_book_rows(file_path, limit_per_file=limit_per_file):
                processed += 1
                batch.append(row)
                if len(batch) >= batch_size:
                    inserted_or_updated += self._upsert_book_batch(db, batch)
                    batch.clear()

            if batch:
                inserted_or_updated += self._upsert_book_batch(db, batch)

        skipped = processed - inserted_or_updated
        return IngestReport(processed=processed, inserted_or_updated=inserted_or_updated, skipped=max(skipped, 0))
