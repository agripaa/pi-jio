from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.database import get_db, init_db
from app.models.schemas import HealthOut
from app.services.ingest_service import IngestService

router = APIRouter(tags=["system"])


@router.get("/health", response_model=HealthOut)
def health(db: Session = Depends(get_db)) -> HealthOut:
    try:
        db.execute(text("SELECT 1"))
        return HealthOut(status="ok")
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Database not reachable: {exc}") from exc


@router.post("/admin/init-db")
def init_database() -> dict:
    init_db()
    return {"status": "ok", "message": "Database schema initialized"}


@router.post("/admin/ingest")
def ingest_books(
    limit_per_file: int | None = Query(default=2000, ge=0),
    batch_size: int = Query(default=256, ge=32, le=2048),
    db: Session = Depends(get_db),
) -> dict:
    try:
        service = IngestService(dataset_dir=Path("dataset"))
        report = service.ingest(
            db,
            limit_per_file=limit_per_file if (limit_per_file or 0) > 0 else None,
            batch_size=batch_size,
        )
        db.commit()
        return {
            "status": "ok",
            "processed": report.processed,
            "inserted_or_updated": report.inserted_or_updated,
            "skipped": report.skipped,
        }
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Ingest failed: {exc}") from exc
