from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.models.feedback import Feedback
from app.models.job import Job
from app.models.recommendation_snapshot import RecommendationSnapshot
from app.models.user import User
from app.schemas.feedback_schema import FeedbackCreate, FeedbackResponse

router = APIRouter()


@router.post("/", response_model=FeedbackResponse)
def give_feedback(data: FeedbackCreate, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == data.user_id).first()
    job = db.query(Job).filter(Job.id == data.job_id).first()
    if not user or not job:
        raise HTTPException(status_code=404, detail="User or job not found")

    feedback = (
        db.query(Feedback)
        .filter(Feedback.user_id == data.user_id, Feedback.job_id == data.job_id)
        .first()
    )
    if feedback:
        feedback.feedback = data.feedback
    else:
        feedback = Feedback(**data.dict())
        db.add(feedback)

    db.query(RecommendationSnapshot).filter(RecommendationSnapshot.user_id == data.user_id).delete()
    db.commit()
    db.refresh(feedback)
    return feedback
