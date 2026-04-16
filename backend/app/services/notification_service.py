def send_notification(user_id: int, job_id: int):
    # Replace with email / push later
    print(f"🔔 Notify User {user_id} about Job {job_id}")

    return {"message": "Notification sent"}
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.job import Job
from app.models.notification import Notification
from app.models.user import User


def update_notification_preferences(db: Session, user_id: int, email_opt_in: bool, push_opt_in: bool):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return None

    user.notification_email_opt_in = email_opt_in
    user.notification_push_opt_in = push_opt_in
    db.commit()
    db.refresh(user)
    return user


def list_notifications(db: Session, user_id: int):
    return (
        db.query(Notification)
        .filter(Notification.user_id == user_id)
        .order_by(Notification.created_at.desc())
        .all()
    )


def dispatch_new_job_notifications(db: Session, job: Job):
    users = (
        db.query(User)
        .filter(
            (User.notification_email_opt_in.is_(True))
            | (User.notification_push_opt_in.is_(True))
        )
        .all()
    )

    from app.services.recommendation_v2 import refresh_recommendations

    for user in users:
        response = refresh_recommendations(db, user.id, limit=20)
        matching_job = next((item for item in response.recommendations if item.job_id == job.id), None)
        if not matching_job or matching_job.match_percentage < 55:
            continue

        channels = []
        if user.notification_email_opt_in:
            channels.append("email")
        if user.notification_push_opt_in:
            channels.append("push")

        for channel in channels:
            db.add(
                Notification(
                    user_id=user.id,
                    job_id=job.id,
                    channel=channel,
                    message=(
                        f"New {job.title} role at {job.company} matches your profile "
                        f"({matching_job.match_percentage}% match)."
                    ),
                )
            )

        user.last_notification_check = datetime.now(timezone.utc)

    db.commit()
