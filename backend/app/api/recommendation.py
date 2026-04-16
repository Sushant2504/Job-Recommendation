from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.schemas.recommendation_schema import RecommendationResponse
from app.services.recommendation_v2 import recommend_jobs

router = APIRouter()


@router.get("/{user_id}", response_model=RecommendationResponse)
def get_recommendations(
    user_id: int,
    force_refresh: bool = Query(default=False),
    limit: int = Query(default=10, ge=1, le=50),
    db: Session = Depends(get_db),
):
    return recommend_jobs(db, user_id, force_refresh=force_refresh, limit=limit)
