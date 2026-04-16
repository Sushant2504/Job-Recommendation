from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.job import Job
from app.schemas.job_schema import JobCreate, JobResponse
from app.services.notification_service import dispatch_new_job_notifications
from app.services.vector_service import upsert_job_embedding


def split_csv(value: str | None) -> list[str]:
    if not value:
        return []
    return [item.strip() for item in value.split(",") if item.strip()]


def build_job_profile_text(job: Job) -> str:
    parts = [
        job.title,
        job.company,
        job.description,
        job.location,
        job.experience_level,
        "skills " + " ".join(split_csv(job.required_skills)),
        f"salary {job.salary or ''}",
    ]
    return " ".join(part for part in parts if part).strip()


def refresh_job_vector(job: Job):
    job.job_vector = upsert_job_embedding(job.id, build_job_profile_text(job))


def serialize_job(job: Job) -> JobResponse:
    return JobResponse(
        id=job.id,
        employer_id=job.employer_id,
        title=job.title,
        company=job.company,
        description=job.description,
        location=job.location,
        salary=job.salary,
        experience_level=job.experience_level,
        required_skills=split_csv(job.required_skills),
        created_at=job.created_at,
    )


def create_job(db: Session, job_data: JobCreate):
    job = Job(
        employer_id=job_data.employer_id,
        title=job_data.title,
        company=job_data.company,
        description=job_data.description,
        location=job_data.location,
        salary=job_data.salary,
        experience_level=job_data.experience_level,
        required_skills=",".join(job_data.required_skills),
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    refresh_job_vector(job)
    db.commit()
    db.refresh(job)
    dispatch_new_job_notifications(db, job)

    if job.employer_id:
        from app.services.employer_service import create_talent_alerts_for_job

        create_talent_alerts_for_job(db, job, limit=10)

    return serialize_job(job)


def get_all_jobs(db: Session):
    return [serialize_job(job) for job in db.query(Job).order_by(Job.created_at.desc()).all()]


def get_job_by_id(db: Session, job_id: int):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job
