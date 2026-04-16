from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.schemas.employer_schema import (
    EmployerCreate,
    EmployerProfileUpdate,
    EmployerResponse,
    OutreachRequest,
    OutreachResponse,
    TalentAlertResponse,
)
from app.services.employer_service import (
    create_employer,
    create_outreach,
    get_employer,
    list_talent_alerts,
    update_employer_profile,
)

router = APIRouter()


@router.post("/", response_model=EmployerResponse)
def add_employer(payload: EmployerCreate, db: Session = Depends(get_db)):
    return create_employer(db, payload.company_name, payload.contact_name, payload.email, payload.password)


@router.get("/{employer_id}/profile", response_model=EmployerResponse)
def get_profile(employer_id: int, db: Session = Depends(get_db)):
    employer = get_employer(db, employer_id)
    if not employer:
        from fastapi import HTTPException

        raise HTTPException(status_code=404, detail="Employer not found")
    from app.services.employer_service import serialize_employer

    return serialize_employer(employer)


@router.put("/{employer_id}/profile", response_model=EmployerResponse)
def save_profile(employer_id: int, payload: EmployerProfileUpdate, db: Session = Depends(get_db)):
    employer = update_employer_profile(db, employer_id, payload)
    if not employer:
        from fastapi import HTTPException

        raise HTTPException(status_code=404, detail="Employer not found")
    return employer


@router.get("/{employer_id}/jobs/{job_id}/matches", response_model=TalentAlertResponse)
def get_matches(
    employer_id: int,
    job_id: int,
    min_match_score: float = Query(default=0),
    experience_level: str | None = Query(default=None),
    location: str | None = Query(default=None),
    availability: str | None = Query(default=None),
    limit: int = Query(default=10, ge=1, le=100),
    sort_by: str = Query(default="match_score"),
    descending: bool = Query(default=True),
    db: Session = Depends(get_db),
):
    return list_talent_alerts(
        db=db,
        employer_id=employer_id,
        job_id=job_id,
        min_match_score=min_match_score,
        experience_level=experience_level,
        location=location,
        availability=availability,
        limit=limit,
        sort_by=sort_by,
        descending=descending,
    )


@router.post("/reach-out", response_model=OutreachResponse)
def reach_out(payload: OutreachRequest, db: Session = Depends(get_db)):
    return create_outreach(db, payload)
