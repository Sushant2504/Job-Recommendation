from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.schemas.application_schema import ApplicationCreate, ApplicationResponse
from app.schemas.user_schema import CandidateProfileResponse, CandidateProfileUpdate
from app.services.candidate_service import (
    create_application,
    get_candidate_profile,
    upsert_candidate_profile,
    upload_resume,
)

router = APIRouter()


@router.get("/{user_id}/profile", response_model=CandidateProfileResponse)
def fetch_profile(user_id: int, db: Session = Depends(get_db)):
    return get_candidate_profile(db, user_id)


@router.put("/{user_id}/profile", response_model=CandidateProfileResponse)
def save_profile(user_id: int, payload: CandidateProfileUpdate, db: Session = Depends(get_db)):
    return upsert_candidate_profile(db, user_id, payload)


@router.post("/{user_id}/resume", response_model=CandidateProfileResponse)
async def upload_candidate_resume(
    user_id: int,
    resume: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    return await upload_resume(db, user_id, resume)


@router.post("/applications", response_model=ApplicationResponse)
def apply_to_job(payload: ApplicationCreate, db: Session = Depends(get_db)):
    return create_application(db, payload.user_id, payload.job_id, payload.status)
