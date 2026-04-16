from datetime import datetime, timedelta, timezone

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.application import Application
from app.models.feedback import Feedback
from app.models.job import Job
from app.models.recommendation_snapshot import RecommendationSnapshot
from app.models.user import User
from app.schemas.recommendation_schema import RecommendationItem, RecommendationResponse
from app.services.candidate_service import build_candidate_profile_text, split_csv
from app.services.job_service import build_job_profile_text
from app.services.vector_service import (
    cosine_similarity_score,
    upsert_candidate_embedding,
    upsert_job_embedding,
    get_candidate_embedding,
    get_job_embedding,
)


DAILY_REFRESH_WINDOW = timedelta(days=1)


def _normalized(values: list[str]) -> set[str]:
    return {value.strip().lower() for value in values if value and value.strip()}


def _score_to_label(score: float) -> str:
    if score >= 85:
        return "Excellent Fit"
    if score >= 70:
        return "Strong Match"
    if score >= 55:
        return "Good Match"
    return "Explore"


def _experience_alignment(candidate_level: str | None, job_level: str | None) -> float:
    rank = {"intern": 0, "junior": 1, "mid": 2, "senior": 3, "lead": 4}
    candidate_rank = rank.get((candidate_level or "mid").lower(), 2)
    job_rank = rank.get((job_level or "mid").lower(), 2)
    return max(0.0, 1 - (abs(candidate_rank - job_rank) * 0.25))


def _salary_alignment(candidate_salary: float | None, job_salary: float | None) -> float:
    if not candidate_salary or not job_salary:
        return 0.65
    if job_salary >= candidate_salary:
        return 1.0
    return max(0.0, min(1.0, job_salary / max(candidate_salary, 1)))


def _location_alignment(preferred_locations: list[str], job_location: str | None) -> float:
    if not preferred_locations or not job_location:
        return 0.65
    job_location_lower = job_location.lower()
    normalized_preferences = [location.lower() for location in preferred_locations]
    if "remote" in job_location_lower and "remote" in normalized_preferences:
        return 1.0
    if any(location in job_location_lower for location in normalized_preferences):
        return 1.0
    return 0.25


def _history_alignment(job: Job, applications: list[Application]) -> float:
    if not applications:
        return 0.5

    target_tokens = _normalized([job.title, job.company, *split_csv(job.required_skills)])
    if not target_tokens:
        return 0.5

    overlaps: list[float] = []
    for application in applications:
        if not application.job:
            continue
        applied_tokens = _normalized(
            [application.job.title, application.job.company, *split_csv(application.job.required_skills)]
        )
        if not applied_tokens:
            continue
        overlaps.append(len(target_tokens & applied_tokens) / max(len(target_tokens | applied_tokens), 1))

    if not overlaps:
        return 0.5
    return min(1.0, (sum(overlaps) / len(overlaps)) + 0.15)


def _feedback_adjustment(job: Job, feedback_items: list[Feedback]) -> tuple[float, str | None]:
    tokens = _normalized([job.title, job.company, *split_csv(job.required_skills)])
    adjustment = 0.0
    reason = None
    for item in feedback_items:
        if not item.job:
            continue
        feedback_tokens = _normalized(
            [item.job.title, item.job.company, *split_csv(item.job.required_skills)]
        )
        overlap = len(tokens & feedback_tokens)
        if overlap == 0:
            continue
        if item.feedback == "interested":
            adjustment += min(0.1, overlap * 0.025)
            reason = "positive feedback on similar roles helps"
        elif item.feedback == "not_interested":
            adjustment -= min(0.25, overlap * 0.06)
            reason = "hidden similar roles lower this result"
    return adjustment, reason


def _candidate_summary(user: User) -> str:
    if user.profile_summary:
        return user.profile_summary
    skill_preview = ", ".join(split_csv(user.skills)[:4]) or "broad transferable skills"
    location_preview = ", ".join(split_csv(user.preferred_locations)[:2]) or "flexible locations"
    return f"{(user.experience_level or 'mid').title()} candidate focused on {skill_preview}, open to {location_preview}."


def _build_explanation(
    skill_overlap: float,
    location_score: float,
    salary_score: float,
    experience_score: float,
    history_score: float,
    feedback_reason: str | None,
) -> str:
    reasons: list[str] = []
    if skill_overlap >= 0.65:
        reasons.append("skills align well")
    elif skill_overlap >= 0.4:
        reasons.append("partial skill overlap is present")
    if experience_score >= 0.9:
        reasons.append("experience level matches")
    if location_score >= 0.95:
        reasons.append("location preference fits")
    if salary_score >= 0.95:
        reasons.append("salary is in range")
    if history_score >= 0.7:
        reasons.append("past applications point to similar roles")
    if feedback_reason:
        reasons.append(feedback_reason)
    if not reasons:
        reasons.append("profile and job content are generally aligned")
    return f"Recommended because {' and '.join(reasons[:2])}."


def _candidate_context(db: Session, user_id: int) -> tuple[list[Application], list[Feedback]]:
    applications = (
        db.query(Application)
        .filter(Application.user_id == user_id)
        .order_by(Application.created_at.desc())
        .all()
    )
    feedback_items = (
        db.query(Feedback)
        .filter(Feedback.user_id == user_id)
        .order_by(Feedback.created_at.desc())
        .all()
    )
    return applications, feedback_items


def _needs_reindex(vector_id: str | None) -> bool:
    return not vector_id or vector_id.startswith("[")


def _ensure_candidate_embedding(db: Session, user: User, applications: list[Application]) -> list[float]:
    if _needs_reindex(user.candidate_profile_vector):
        application_jobs = [application.job for application in applications if application.job]
        user.candidate_profile_vector = upsert_candidate_embedding(
            user.id,
            build_candidate_profile_text(user, application_jobs),
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    return get_candidate_embedding(user.candidate_profile_vector)


def _ensure_job_embedding(db: Session, job: Job) -> list[float]:
    if _needs_reindex(job.job_vector):
        job.job_vector = upsert_job_embedding(job.id, build_job_profile_text(job))
        db.add(job)
        db.commit()
        db.refresh(job)
    return get_job_embedding(job.job_vector)


def _to_recommendation(job: Job, match_percentage: float, explanation: str) -> RecommendationItem:
    rounded = round(match_percentage, 2)
    return RecommendationItem(
        job_id=job.id,
        title=job.title,
        company=job.company,
        location=job.location,
        salary=job.salary,
        match_percentage=rounded,
        match_label=_score_to_label(rounded),
        explanation=explanation,
        created_at=job.created_at,
    )


def score_candidate_for_job(db: Session, user: User, job: Job) -> dict:
    applications, feedback_items = _candidate_context(db, user.id)
    applied_jobs = {application.job_id for application in applications}
    candidate_vector = _ensure_candidate_embedding(db, user, applications)
    job_vector = _ensure_job_embedding(db, job)

    semantic_score = cosine_similarity_score(candidate_vector, job_vector)
    candidate_skills = _normalized(split_csv(user.skills))
    job_skills = _normalized(split_csv(job.required_skills))
    skill_overlap = len(candidate_skills & job_skills) / max(len(job_skills), 1) if job_skills else 0.6
    location_score = _location_alignment(split_csv(user.preferred_locations), job.location)
    salary_score = _salary_alignment(user.salary_expectation, job.salary)
    experience_score = _experience_alignment(user.experience_level, job.experience_level)
    history_score = _history_alignment(job, applications)
    feedback_adjustment, feedback_reason = _feedback_adjustment(job, feedback_items)
    application_penalty = -0.18 if job.id in applied_jobs else 0.0

    blended_score = (
        0.40 * semantic_score
        + 0.24 * skill_overlap
        + 0.11 * location_score
        + 0.08 * salary_score
        + 0.09 * experience_score
        + 0.08 * history_score
        + feedback_adjustment
        + application_penalty
    )
    match_percentage = round(max(0.0, min(0.99, blended_score)) * 100, 2)
    explanation = _build_explanation(
        skill_overlap,
        location_score,
        salary_score,
        experience_score,
        history_score,
        feedback_reason,
    )
    return {
        "match_percentage": match_percentage,
        "match_label": _score_to_label(match_percentage),
        "explanation": explanation,
        "profile_summary": _candidate_summary(user),
    }


def _snapshot_items(db: Session, user_id: int, limit: int) -> list[RecommendationItem]:
    rows = (
        db.query(RecommendationSnapshot, Job)
        .join(Job, Job.id == RecommendationSnapshot.job_id)
        .filter(RecommendationSnapshot.user_id == user_id)
        .order_by(RecommendationSnapshot.score.desc(), RecommendationSnapshot.created_at.desc())
        .limit(limit)
        .all()
    )
    return [
        _to_recommendation(job, snapshot.score, snapshot.explanation)
        for snapshot, job in rows
    ]


def refresh_recommendations(db: Session, user_id: int, limit: int = 10) -> RecommendationResponse:
    user = db.query(User).filter(User.id == user_id).first()
    now = datetime.now(timezone.utc)
    if not user:
        return RecommendationResponse(generated_at=now, refreshed=True, recommendations=[])

    jobs = db.query(Job).order_by(Job.created_at.desc()).all()
    if not jobs:
        return RecommendationResponse(generated_at=now, refreshed=True, recommendations=[])

    feedback_items = db.query(Feedback).filter(Feedback.user_id == user_id).all()
    blocked_jobs = {item.job_id for item in feedback_items if item.feedback == "not_interested"}
    scored_items: list[tuple[Job, dict]] = []
    for job in jobs:
        if job.id in blocked_jobs:
            continue
        scored = score_candidate_for_job(db, user, job)
        if scored["match_percentage"] > 0:
            scored_items.append((job, scored))

    scored_items.sort(key=lambda item: item[1]["match_percentage"], reverse=True)

    db.query(RecommendationSnapshot).filter(RecommendationSnapshot.user_id == user_id).delete()
    recommendations: list[RecommendationItem] = []
    for job, scored in scored_items[:limit]:
        db.add(
            RecommendationSnapshot(
                user_id=user_id,
                job_id=job.id,
                score=scored["match_percentage"],
                explanation=scored["explanation"],
            )
        )
        recommendations.append(
            _to_recommendation(job, scored["match_percentage"], scored["explanation"])
        )
    db.commit()
    return RecommendationResponse(generated_at=now, refreshed=True, recommendations=recommendations)


def recommend_jobs(db: Session, user_id: int, force_refresh: bool = False, limit: int = 10) -> RecommendationResponse:
    now = datetime.now(timezone.utc)
    latest_snapshot = (
        db.query(RecommendationSnapshot)
        .filter(RecommendationSnapshot.user_id == user_id)
        .order_by(RecommendationSnapshot.created_at.desc())
        .first()
    )
    if force_refresh or not latest_snapshot or latest_snapshot.created_at < now - DAILY_REFRESH_WINDOW:
        return refresh_recommendations(db, user_id, limit)

    return RecommendationResponse(
        generated_at=latest_snapshot.created_at,
        refreshed=False,
        recommendations=_snapshot_items(db, user_id, limit),
    )


def similar_jobs_for_job(db: Session, job_id: int, limit: int = 5) -> list[RecommendationItem]:
    base_job = db.query(Job).filter(Job.id == job_id).first()
    if not base_job:
        raise HTTPException(status_code=404, detail="Job not found")

    base_vector = _ensure_job_embedding(db, base_job)
    base_skills = _normalized(split_csv(base_job.required_skills))
    ranked: list[tuple[Job, float]] = []
    for job in db.query(Job).filter(Job.id != job_id).all():
        semantic_score = cosine_similarity_score(base_vector, _ensure_job_embedding(db, job))
        job_skills = _normalized(split_csv(job.required_skills))
        overlap = (
            len(base_skills & job_skills) / max(len(base_skills | job_skills), 1)
            if (base_skills or job_skills)
            else 0.5
        )
        ranked.append((job, max(0.0, min(0.99, (0.82 * semantic_score) + (0.18 * overlap))) * 100))

    ranked.sort(key=lambda item: item[1], reverse=True)
    return [
        _to_recommendation(job, score, "Recommended because the role description and required skills are closely related.")
        for job, score in ranked[:limit]
    ]
