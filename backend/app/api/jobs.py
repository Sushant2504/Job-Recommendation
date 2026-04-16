from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.schemas.job_schema import JobCreate, JobResponse
from app.services.job_service import create_job, get_all_jobs, get_job_by_id, serialize_job
from app.services.recommendation_v2 import similar_jobs_for_job

router = APIRouter()


@router.post("/", response_model=JobResponse)
def add_job(job: JobCreate, db: Session = Depends(get_db)):
    return create_job(db, job)


@router.get("/", response_model=list[JobResponse])
def get_jobs(db: Session = Depends(get_db)):
    return get_all_jobs(db)


@router.get("/{job_id}", response_model=JobResponse)
def fetch_job(job_id: int, db: Session = Depends(get_db)):
    return serialize_job(get_job_by_id(db, job_id))


@router.get("/{job_id}/similar")
def get_similar_jobs(job_id: int, db: Session = Depends(get_db)):
    return {"similar_jobs": similar_jobs_for_job(db, job_id)}
