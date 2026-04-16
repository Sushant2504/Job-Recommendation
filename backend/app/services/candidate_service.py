from fastapi import HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.models.application import Application
from app.models.job import Job
from app.models.user import User
from app.schemas.user_schema import CandidateProfileResponse, CandidateProfileUpdate
from app.services.vector_service import upsert_candidate_embedding
from app.utils.resume_parser import extract_skills, extract_text_from_bytes


def split_csv(value: str | None) -> list[str]:
    if not value:
        return []
    return [item.strip() for item in value.split(",") if item.strip()]


def build_candidate_profile_text(user: User, application_jobs: list[Job] | None = None) -> str:
    history = " ".join(
        f"{job.title} {job.company} {job.description} {job.location}" for job in (application_jobs or [])
    )
    parts = [
        user.resume_text or "",
        "skills " + " ".join(split_csv(user.skills)),
        "preferred_locations " + " ".join(split_csv(user.preferred_locations)),
        f"salary_expectation {user.salary_expectation or ''}",
        f"experience_level {user.experience_level or ''}",
        f"availability {user.availability or ''}",
        user.profile_summary or "",
        "application_history " + history if history else "",
    ]
    return " ".join(part for part in parts if part).strip()


def refresh_candidate_vector(db: Session, user: User):
    application_jobs = [
        application.job
        for application in db.query(Application)
        .filter(Application.user_id == user.id)
        .order_by(Application.created_at.desc())
        .all()
        if application.job
    ]
    vector_id = upsert_candidate_embedding(
        user.id,
        build_candidate_profile_text(user, application_jobs),
    )
    user.candidate_profile_vector = vector_id
    return vector_id


def serialize_candidate(user: User) -> CandidateProfileResponse:
    return CandidateProfileResponse(
        id=user.id,
        name=user.name,
        email=user.email,
        skills=split_csv(user.skills),
        preferred_locations=split_csv(user.preferred_locations),
        salary_expectation=user.salary_expectation,
        experience_level=user.experience_level,
        availability=user.availability,
        profile_summary=user.profile_summary or "",
        resume_text=user.resume_text or "",
        notification_email_opt_in=user.notification_email_opt_in,
        notification_push_opt_in=user.notification_push_opt_in,
        updated_at=user.updated_at,
    )


def get_candidate_profile(db: Session, user_id: int) -> CandidateProfileResponse:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Candidate not found")
    return serialize_candidate(user)


def upsert_candidate_profile(db: Session, user_id: int, payload: CandidateProfileUpdate):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        user = User(
            id=user_id,
            name=payload.name,
            email=payload.email,
            password="profile-only-account",
        )
        db.add(user)

    user.name = payload.name
    user.email = payload.email
    user.skills = ",".join(payload.skills)
    user.preferred_locations = ",".join(payload.preferred_locations)
    user.salary_expectation = payload.salary_expectation
    user.experience_level = payload.experience_level
    user.availability = payload.availability
    user.profile_summary = payload.profile_summary
    user.resume_text = payload.resume_text
    user.notification_email_opt_in = payload.notification_email_opt_in
    user.notification_push_opt_in = payload.notification_push_opt_in

    refresh_candidate_vector(db, user)
    db.commit()
    db.refresh(user)
    return serialize_candidate(user)


async def upload_resume(db: Session, user_id: int, resume: UploadFile):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Candidate not found")

    file_bytes = await resume.read()
    resume_text = extract_text_from_bytes(file_bytes, resume.filename or "resume")
    extracted_skills = set(split_csv(user.skills))
    extracted_skills.update(extract_skills(resume_text))

    user.resume_text = resume_text
    user.skills = ",".join(sorted(extracted_skills))
    refresh_candidate_vector(db, user)

    db.commit()
    db.refresh(user)
    return serialize_candidate(user)


def create_application(db: Session, user_id: int, job_id: int, status: str = "applied"):
    user = db.query(User).filter(User.id == user_id).first()
    job = db.query(Job).filter(Job.id == job_id).first()
    if not user or not job:
        raise HTTPException(status_code=404, detail="User or job not found")

    application = (
        db.query(Application)
        .filter(Application.user_id == user_id, Application.job_id == job_id)
        .first()
    )
    if application:
        application.status = status
    else:
        application = Application(user_id=user_id, job_id=job_id, status=status)
        db.add(application)

    refresh_candidate_vector(db, user)
    db.commit()
    db.refresh(application)
    return application
