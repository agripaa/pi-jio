from sqlalchemy import text
from sqlalchemy.orm import Session

from app.models.schemas import BookOut, BooksListOut


class BooksService:
    def list_books(self, db: Session, page: int, page_size: int, q: str | None) -> BooksListOut:
        offset = (page - 1) * page_size

        params = {"limit": page_size, "offset": offset}
        where = ""
        if q:
            where = (
                "WHERE to_tsvector('english', coalesce(title, '') || ' ' || coalesce(description, '')) "
                "@@ websearch_to_tsquery('english', :q)"
            )
            params["q"] = q

        count_sql = text(f"SELECT COUNT(*) FROM books {where}")
        total = db.execute(count_sql, params).scalar_one()

        data_sql = text(
            f"""
            SELECT
                id,
                source_book_id,
                title,
                authors,
                genres,
                description,
                average_rating,
                ratings_count,
                publication_year,
                publisher,
                language_code
            FROM books
            {where}
            ORDER BY average_rating DESC NULLS LAST, ratings_count DESC NULLS LAST
            LIMIT :limit OFFSET :offset
            """
        )

        rows = db.execute(data_sql, params).mappings().all()
        items = [BookOut(**dict(row)) for row in rows]

        return BooksListOut(items=items, total=total, page=page, page_size=page_size)

    def get_book(self, db: Session, book_id: int) -> BookOut | None:
        row = db.execute(
            text(
                """
                SELECT
                    id,
                    source_book_id,
                    title,
                    authors,
                    genres,
                    description,
                    average_rating,
                    ratings_count,
                    publication_year,
                    publisher,
                    language_code
                FROM books
                WHERE id = :book_id
                """
            ),
            {"book_id": book_id},
        ).mappings().first()

        if not row:
            return None

        return BookOut(**dict(row))
