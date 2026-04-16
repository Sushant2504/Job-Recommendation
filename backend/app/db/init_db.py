from sqlalchemy import text

from app.db.database import Base, engine

# Import ALL models here (VERY IMPORTANT 🔥)
from app.models.user import User
from app.models.employer import Employer
from app.models.job import Job
from app.models.application import Application
from app.models.feedback import Feedback
from app.models.notification import Notification
from app.models.recommendation_snapshot import RecommendationSnapshot
from app.models.talent_alert import TalentAlert
from app.models.outreach_log import OutreachLog


def init_db():
    Base.metadata.create_all(bind=engine)
    if engine.dialect.name == "sqlite":
        _run_sqlite_migrations()


def _run_sqlite_migrations():
    table_columns: dict[str, list[tuple[str, str]]] = {
        "users": [
            ("availability", "VARCHAR DEFAULT 'open'"),
            ("profile_summary", "TEXT DEFAULT ''"),
            ("candidate_profile_vector", "TEXT DEFAULT ''"),
        ],
        "jobs": [
            ("employer_id", "INTEGER"),
            ("job_vector", "TEXT DEFAULT ''"),
        ],
        "employers": [
            ("password", "VARCHAR DEFAULT ''"),
            ("talent_alert_summary", "TEXT DEFAULT ''"),
        ],
    }

    with engine.begin() as connection:
        for table_name, columns in table_columns.items():
            existing_columns = {
                row[1] for row in connection.execute(text(f"PRAGMA table_info({table_name})")).fetchall()
            }
            if not existing_columns:
                continue
            for column_name, definition in columns:
                if column_name not in existing_columns:
                    connection.execute(
                        text(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {definition}")
                    )
