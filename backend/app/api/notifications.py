from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.schemas.notification_schema import (
    NotificationItemResponse,
    NotificationPreferenceResponse,
)
from app.schemas.user_schema import NotificationPreferenceUpdate
from app.services.notification_service import list_notifications, update_notification_preferences

router = APIRouter()


@router.get("/{user_id}", response_model=list[NotificationItemResponse])
def get_notifications(user_id: int, db: Session = Depends(get_db)):
    return list_notifications(db, user_id)


@router.put("/{user_id}/preferences", response_model=NotificationPreferenceResponse)
def set_preferences(user_id: int, payload: NotificationPreferenceUpdate, db: Session = Depends(get_db)):
    user = update_notification_preferences(db, user_id, payload.email_opt_in, payload.push_opt_in)
    if not user:
        raise HTTPException(status_code=404, detail="Candidate not found")
    return NotificationPreferenceResponse(
        email_opt_in=user.notification_email_opt_in,
        push_opt_in=user.notification_push_opt_in,
    )
