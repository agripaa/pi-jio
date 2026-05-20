from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field


class BookOut(BaseModel):
    id: int
    source_book_id: str
    title: str
    authors: list[str] = Field(default_factory=list)
    genres: list[str] = Field(default_factory=list)
    description: str | None = None
    average_rating: float | None = None
    ratings_count: int | None = None
    publication_year: int | None = None
    publisher: str | None = None
    language_code: str | None = None


class BooksListOut(BaseModel):
    items: list[BookOut]
    total: int
    page: int
    page_size: int


class RecommendationItem(BaseModel):
    book: BookOut
    score: float
    reason: str | None = None


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=3, max_length=2000)
    session_id: UUID | None = None
    top_k: int | None = Field(default=None, ge=1, le=15)


class ChatResponse(BaseModel):
    session_id: UUID
    reply: str
    recommendations: list[RecommendationItem]


class ChatMessageOut(BaseModel):
    role: Literal["user", "assistant"]
    content: str
    created_at: datetime


class HealthOut(BaseModel):
    status: str
