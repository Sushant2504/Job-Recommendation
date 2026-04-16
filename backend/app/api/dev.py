from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db.deps import get_db

router = APIRouter()


@router.post("/reset-demo-data")
def reset_demo_data(db: Session = Depends(get_db)):
    tables = [
        "outreach_logs",
        "talent_alerts",
        "recommendation_snapshots",
        "notifications",
        "feedback",
        "applications",
        "jobs",
        "employers",
        "users",
    ]

    db.execute(text("PRAGMA foreign_keys = OFF"))
    for table in tables:
        db.execute(text(f"DELETE FROM {table}"))
    try:
        db.execute(text("DELETE FROM sqlite_sequence"))
    except Exception:
        pass
    db.execute(text("PRAGMA foreign_keys = ON"))
    db.commit()

    return {"message": "Demo data cleared successfully"}
