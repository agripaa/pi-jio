from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.schemas import ChatRequest, ChatResponse
from app.services.recommendation_service import RecommendationService

router = APIRouter(prefix="/chat", tags=["chat"])
service = RecommendationService()


@router.post("", response_model=ChatResponse)
def chat(payload: ChatRequest, db: Session = Depends(get_db)) -> ChatResponse:
    try:
        response = service.recommend(db, payload)
        db.commit()
        return response
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to generate recommendation: {exc}") from exc
