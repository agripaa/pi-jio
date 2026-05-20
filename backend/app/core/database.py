from contextlib import contextmanager
from typing import Generator

from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings

settings = get_settings()

engine = create_engine(settings.database_url, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)


@contextmanager
def session_scope() -> Generator[Session, None, None]:
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    ddl_statements = [
        """
        CREATE TABLE IF NOT EXISTS books (
            id BIGSERIAL PRIMARY KEY,
            source_book_id TEXT NOT NULL UNIQUE,
            title TEXT NOT NULL,
            authors TEXT[] NOT NULL DEFAULT '{}',
            genres TEXT[] NOT NULL DEFAULT '{}',
            description TEXT,
            average_rating DOUBLE PRECISION,
            ratings_count INTEGER,
            publication_year INTEGER,
            publisher TEXT,
            language_code TEXT,
            isbn TEXT,
            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS book_embeddings (
            book_id BIGINT PRIMARY KEY REFERENCES books(id) ON DELETE CASCADE,
            embedding DOUBLE PRECISION[] NOT NULL,
            embedding_model TEXT NOT NULL,
            updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS chat_sessions (
            id UUID PRIMARY KEY,
            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS chat_messages (
            id BIGSERIAL PRIMARY KEY,
            session_id UUID NOT NULL REFERENCES chat_sessions(id) ON DELETE CASCADE,
            role TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
            content TEXT NOT NULL,
            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        );
        """,
        """
        CREATE INDEX IF NOT EXISTS idx_books_title_tsv
            ON books USING GIN (to_tsvector('english', coalesce(title, '') || ' ' || coalesce(description, '')));
        """,
        """
        CREATE INDEX IF NOT EXISTS idx_books_rating ON books (average_rating DESC NULLS LAST);
        """,
        """
        CREATE INDEX IF NOT EXISTS idx_chat_messages_session_created
            ON chat_messages (session_id, created_at DESC);
        """,
    ]

    with engine.begin() as connection:
        for statement in ddl_statements:
            connection.execute(text(statement))
