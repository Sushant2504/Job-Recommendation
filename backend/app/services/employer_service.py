from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.employer import Employer
from app.models.job import Job
from app.models.outreach_log import OutreachLog
from app.models.talent_alert import TalentAlert
from app.models.user import User
from app.schemas.employer_schema import (
    EmployerResponse,
    EmployerProfileUpdate,
    OutreachRequest,
    TalentAlertCandidateResponse,
    TalentAlertResponse,
)
from app.services.candidate_service import split_csv
from app.services.recommendation_v2 import score_candidate_for_job


def serialize_employer(employer: Employer) -> EmployerResponse:
    return EmployerResponse(
        id=employer.id,
        company_name=employer.company_name,
        contact_name=employer.contact_name,
        email=employer.email,
        created_at=employer.created_at,
        talent_alert_summary=employer.talent_alert_summary or "",
    )


def create_employer(db: Session, company_name: str, contact_name: str, email: str, password: str) -> EmployerResponse:
    employer = db.query(Employer).filter(Employer.email == email).first()
    if not employer:
        employer = Employer(
            company_name=company_name,
            contact_name=contact_name,
            email=email,
            password=hash_password(password),
        )
        db.add(employer)
    else:
        employer.company_name = company_name
        employer.contact_name = contact_name
    db.commit()
    db.refresh(employer)
    return serialize_employer(employer)


def get_employer(db: Session, employer_id: int) -> Employer | None:
    return db.query(Employer).filter(Employer.id == employer_id).first()


def get_employer_by_email(db: Session, email: str) -> Employer | None:
    return db.query(Employer).filter(Employer.email == email).first()


def update_employer_profile(db: Session, employer_id: int, payload: EmployerProfileUpdate) -> EmployerResponse | None:
    employer = get_employer(db, employer_id)
    if not employer:
        return None

    employer.company_name = payload.company_name
    employer.contact_name = payload.contact_name
    employer.email = payload.email
    db.commit()
    db.refresh(employer)
    return serialize_employer(employer)


def create_talent_alerts_for_job(db: Session, job: Job, limit: int = 10):
    if not job.employer_id:
        return []

    db.query(TalentAlert).filter(TalentAlert.job_id == job.id).delete()
    candidates = db.query(User).all()
    ranked = []
    for candidate in candidates:
        result = score_candidate_for_job(db, candidate, job)
        if result["match_percentage"] <= 0:
            continue
        ranked.append((candidate, result))

    ranked.sort(key=lambda item: item[1]["match_percentage"], reverse=True)

    alerts = []
    for candidate, result in ranked[:limit]:
        alert = TalentAlert(
            employer_id=job.employer_id,
            job_id=job.id,
            candidate_id=candidate.id,
            match_score=result["match_percentage"],
            profile_summary=result["profile_summary"],
            explanation=result["explanation"],
        )
        db.add(alert)
        alerts.append(alert)

    employer = get_employer(db, job.employer_id)
    if employer:
        employer.talent_alert_summary = (
            f"{len(alerts)} candidate matches generated for {job.title}."
        )

    db.commit()
    return alerts


def list_talent_alerts(
    db: Session,
    employer_id: int,
    job_id: int,
    min_match_score: float = 0,
    experience_level: str | None = None,
    location: str | None = None,
    availability: str | None = None,
    limit: int = 10,
    sort_by: str = "match_score",
    descending: bool = True,
) -> TalentAlertResponse:
    if not db.query(TalentAlert).filter(TalentAlert.employer_id == employer_id, TalentAlert.job_id == job_id).first():
        job = db.query(Job).filter(Job.id == job_id, Job.employer_id == employer_id).first()
        if job:
            create_talent_alerts_for_job(db, job)

    query = (
        db.query(TalentAlert, User)
        .join(User, User.id == TalentAlert.candidate_id)
        .filter(TalentAlert.employer_id == employer_id, TalentAlert.job_id == job_id)
    )

    query = query.filter(TalentAlert.match_score >= min_match_score)
    rows = query.all()

    filtered = []
    for alert, candidate in rows:
        if experience_level and candidate.experience_level != experience_level:
            continue
        if availability and candidate.availability != availability:
            continue
        if location:
            locations = [item.lower() for item in split_csv(candidate.preferred_locations)]
            if location.lower() not in locations:
                continue
        filtered.append((alert, candidate))

    if sort_by == "experience":
        rank = {"intern": 0, "junior": 1, "mid": 2, "senior": 3, "lead": 4}
        filtered.sort(key=lambda item: rank.get(item[1].experience_level, 0), reverse=descending)
    elif sort_by == "location":
        filtered.sort(key=lambda item: ",".join(split_csv(item[1].preferred_locations)), reverse=descending)
    elif sort_by == "availability":
        filtered.sort(key=lambda item: item[1].availability, reverse=descending)
    else:
        filtered.sort(key=lambda item: item[0].match_score, reverse=descending)

    job = db.query(Job).filter(Job.id == job_id).first()
    filtered = filtered[:limit]

    return TalentAlertResponse(
        job_id=job_id,
        job_title=job.title if job else "Unknown Job",
        total_candidates=len(filtered),
        candidates=[
            TalentAlertCandidateResponse(
                candidate_id=candidate.id,
                candidate_name=candidate.name,
                email=candidate.email,
                match_score=round(alert.match_score, 2),
                match_label="Excellent Fit" if alert.match_score >= 85 else "Strong Match" if alert.match_score >= 70 else "Good Match" if alert.match_score >= 55 else "Explore",
                profile_summary=alert.profile_summary or candidate.profile_summary or "",
                experience_level=candidate.experience_level,
                location_preferences=split_csv(candidate.preferred_locations),
                availability=candidate.availability,
                explanation=alert.explanation,
            )
            for alert, candidate in filtered
        ],
    )


def create_outreach(db: Session, payload: OutreachRequest):
    outreach = OutreachLog(
        employer_id=payload.employer_id,
        candidate_id=payload.candidate_id,
        job_id=payload.job_id,
        message=payload.message,
        channel=payload.channel,
    )
    db.add(outreach)
    db.commit()
    db.refresh(outreach)
    return outreach
