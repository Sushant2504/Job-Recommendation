from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from passlib.exc import UnknownHashError

from app.core.security import create_access_token, verify_password
from app.db.deps import get_db
from app.schemas.employer_schema import EmployerCreate, LoginRequest
from app.schemas.user_schema import UserCreate, UserResponse
from app.services.auth_service import (
    create_user,
    get_user_by_email,
    has_usable_password,
    set_user_password,
)
from app.services.employer_service import create_employer, get_employer_by_email, serialize_employer

router = APIRouter()


def _split_csv(value: str | None) -> list[str]:
    if not value:
        return []
    return [item.strip() for item in value.split(",") if item.strip()]


def _serialize_user(user) -> UserResponse:
    return UserResponse(
        id=user.id,
        name=user.name,
        email=user.email,
        skills=_split_csv(user.skills),
        preferred_locations=_split_csv(user.preferred_locations),
        salary_expectation=user.salary_expectation,
        experience_level=user.experience_level,
        availability=user.availability,
        profile_summary=user.profile_summary or "",
        notification_email_opt_in=user.notification_email_opt_in,
        notification_push_opt_in=user.notification_push_opt_in,
    )


@router.post("/register", response_model=UserResponse)
def register(user: UserCreate, db: Session = Depends(get_db)):
    existing_user = get_user_by_email(db, user.email)
    if existing_user:
        if has_usable_password(existing_user):
            raise HTTPException(status_code=400, detail="User already exists")
        existing_user.name = user.name
        existing_user.skills = ",".join(user.skills)
        upgraded_user = set_user_password(db, existing_user, user.password)
        return _serialize_user(upgraded_user)

    created_user = create_user(db, user.name, user.email, user.password, user.skills)
    return _serialize_user(created_user)


@router.post("/candidate/register", response_model=UserResponse)
def register_candidate(user: UserCreate, db: Session = Depends(get_db)):
    return register(user, db)


@router.post("/candidate/login")
def login_candidate(data: LoginRequest, db: Session = Depends(get_db)):
    user = get_user_by_email(db, data.email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if not has_usable_password(user):
        raise HTTPException(
            status_code=400,
            detail="This email was already saved during profile creation. Complete candidate registration first.",
        )

    try:
        password_ok = verify_password(data.password, user.password)
    except UnknownHashError:
        password_ok = False

    if not password_ok:
        raise HTTPException(status_code=401, detail="Invalid password")

    token = create_access_token({"sub": user.email})
    return {"access_token": token, "token_type": "bearer", "role": "candidate", "user": _serialize_user(user)}


@router.post("/employer/register")
def register_employer(payload: EmployerCreate, db: Session = Depends(get_db)):
    existing = get_employer_by_email(db, payload.email)
    if existing:
        raise HTTPException(status_code=400, detail="Employer already exists")

    employer = create_employer(db, payload.company_name, payload.contact_name, payload.email, payload.password)
    return {"role": "employer", "employer": employer}


@router.post("/employer/login")
def login_employer(data: LoginRequest, db: Session = Depends(get_db)):
    employer = get_employer_by_email(db, data.email)
    if not employer:
        raise HTTPException(status_code=404, detail="Employer not found")

    if not verify_password(data.password, employer.password):
        raise HTTPException(status_code=401, detail="Invalid password")

    token = create_access_token({"sub": employer.email})
    return {
        "access_token": token,
        "token_type": "bearer",
        "role": "employer",
        "employer": serialize_employer(employer),
    }


@router.post("/login")
def login(data: LoginRequest, db: Session = Depends(get_db)):
    return login_candidate(data, db)
