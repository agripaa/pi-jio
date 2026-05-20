from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.schemas import BookOut, BooksListOut
from app.services.books_service import BooksService

router = APIRouter(prefix="/books", tags=["books"])
service = BooksService()


@router.get("", response_model=BooksListOut)
def list_books(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    q: str | None = Query(default=None, min_length=1),
    db: Session = Depends(get_db),
) -> BooksListOut:
    return service.list_books(db, page=page, page_size=page_size, q=q)


@router.get("/{book_id}", response_model=BookOut)
def get_book(book_id: int, db: Session = Depends(get_db)) -> BookOut:
    book = service.get_book(db, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book
