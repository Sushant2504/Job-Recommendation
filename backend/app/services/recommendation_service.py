from sqlalchemy.orm import Session
from app.models.job import Job
from app.models.user import User

from datetime import datetime, timedelta, timezone

from fastapi import HTTPException
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.models.application import Application
from app.models.feedback import Feedback
from app.models.recommendation_snapshot import RecommendationSnapshot
from app.schemas.recommendation_schema import RecommendationItem, RecommendationResponse


def recommend_jobs(db: Session, user_id: int, force_refresh: bool = False, limit: int = 10):
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Check for cached recommendations unless force_refresh
    if not force_refresh:
        snapshots = db.query(RecommendationSnapshot).filter(
            RecommendationSnapshot.user_id == user_id,
            RecommendationSnapshot.created_at >= datetime.now(timezone.utc) - timedelta(hours=1)
        ).all()
        if snapshots:
            recommendations = []
            for snap in snapshots:
                job = db.query(Job).filter(Job.id == snap.job_id).first()
                if job:
                    recommendations.append(RecommendationItem(
                        job_id=job.id,
                        title=job.title,
                        company=job.company,
                        location=job.location,
                        salary=job.salary,
                        match_percentage=snap.score,
                        explanation=snap.explanation,
                        created_at=job.created_at,
                    ))
            if recommendations:
                return RecommendationResponse(
                    generated_at=snapshots[0].created_at,
                    refreshed=False,
                    recommendations=recommendations[:limit]
                )

    # Compute new recommendations
    jobs = db.query(Job).all()

    if not jobs:
        return RecommendationResponse(
            generated_at=datetime.now(timezone.utc),
            refreshed=force_refresh,
            recommendations=[]
        )

    results = _compute_ranked_matches(db, user, jobs, limit)

    return RecommendationResponse(
        generated_at=datetime.now(timezone.utc),
        refreshed=force_refresh,
        recommendations=results
    )


def _split_csv(value: str | None) -> list[str]:
    if not value:
        return []
    return [item.strip() for item in value.split(",") if item.strip()]


def _normalized_set(values: list[str]) -> set[str]:
    return {value.strip().lower() for value in values if value.strip()}


def _candidate_text(user: User, applications: list[Application], feedback_items: list[Feedback]) -> str:
    sections = [
        user.resume_text or "",
        "skills " + " ".join(_split_csv(user.skills)),
        "preferred_locations " + " ".join(_split_csv(user.preferred_locations)),
        f"experience_level {user.experience_level or ''}",
    ]

    application_bits = []
    for application in applications:
        if application.job:
            application_bits.append(
                f"{application.job.title} {application.job.company} {application.job.description}"
            )
    if application_bits:
        sections.append("application_history " + " ".join(application_bits))

    interested_bits = []
    not_interested_bits = []
    for item in feedback_items:
        if not item.job:
            continue
        text = f"{item.job.title} {item.job.company} {item.job.description}"
        if item.feedback == "interested":
            interested_bits.append(text)
        elif item.feedback == "not_interested":
            not_interested_bits.append(text)

    if interested_bits:
        sections.append("liked_roles " + " ".join(interested_bits))
    if not_interested_bits:
        sections.append("avoid_roles " + " ".join(not_interested_bits))

    return " ".join(part for part in sections if part).strip()


def _job_text(job: Job) -> str:
    return " ".join(
        part
        for part in [
            job.title,
            job.company,
            job.description,
            job.location,
            job.experience_level,
            " ".join(_split_csv(job.required_skills)),
        ]
        if part
    ).strip()


def _experience_score(candidate_level: str | None, job_level: str | None) -> float:
    order = {"intern": 0, "junior": 1, "mid": 2, "senior": 3, "lead": 4}
    candidate_rank = order.get((candidate_level or "mid").lower(), 2)
    job_rank = order.get((job_level or "mid").lower(), 2)
    gap = abs(candidate_rank - job_rank)
    return max(0.0, 1 - (gap * 0.25))


def _salary_score(candidate_salary: float | None, job_salary: float | None) -> float:
    if not candidate_salary or not job_salary:
        return 0.6
    if job_salary >= candidate_salary:
        return 1.0
    ratio = job_salary / max(candidate_salary, 1)
    return max(0.0, min(1.0, ratio))


def _location_score(preferred_locations: list[str], job_location: str | None) -> float:
    if not preferred_locations or not job_location:
        return 0.6
    normalized_job_location = job_location.lower()
    if any(location.lower() in normalized_job_location for location in preferred_locations):
        return 1.0
    if "remote" in normalized_job_location and any(
        location.lower() == "remote" for location in preferred_locations
    ):
        return 1.0
    return 0.2


def _feedback_adjustment(job: Job, feedback_items: list[Feedback]) -> float:
    adjustment = 0.0
    job_tokens = _normalized_set([job.title, job.company, *_split_csv(job.required_skills)])
    for item in feedback_items:
        if not item.job:
            continue
        compared_tokens = _normalized_set(
            [item.job.title, item.job.company, *_split_csv(item.job.required_skills)]
        )
        overlap = len(job_tokens & compared_tokens)
        if overlap == 0:
            continue
        if item.feedback == "interested":
            adjustment += min(0.08, 0.02 * overlap)
        elif item.feedback == "not_interested":
            adjustment -= min(0.2, 0.05 * overlap)
    return adjustment


def _build_explanation(
    skill_overlap: float,
    location_score: float,
    salary_score: float,
    experience_score: float,
    feedback_adjustment: float,
) -> str:
    if skill_overlap >= 0.6:
        return "Strong skill overlap with your resume and saved skills."
    if location_score >= 0.95:
        return "Matches your preferred location settings."
    if salary_score >= 0.95:
        return "Fits the salary range you are targeting."
    if experience_score >= 0.95:
        return "Aligned with your current experience level."
    if feedback_adjustment > 0:
        return "Boosted by roles similar to jobs you marked Interested."
    if feedback_adjustment < 0:
        return "Lowered because it resembles roles you marked Not Interested."
    return "Relevant overall based on your profile and application history."


def _serialize_recommendation(job: Job, score: float, explanation: str) -> RecommendationItem:
    return RecommendationItem(
        job_id=job.id,
        title=job.title,
        company=job.company,
        location=job.location,
        salary=job.salary,
        match_percentage=round(score * 100, 2),
        explanation=explanation,
        created_at=job.created_at,
    )


def _compute_ranked_matches(db: Session, user: User, jobs: list[Job], limit: int) -> list[RecommendationItem]:
    applications = (
        db.query(Application)
        .filter(Application.user_id == user.id)
        .order_by(Application.created_at.desc())
        .all()
    )
    feedback_items = (
        db.query(Feedback)
        .filter(Feedback.user_id == user.id)
        .order_by(Feedback.created_at.desc())
        .all()
    )
    feedback_jobs = {item.job_id for item in feedback_items if item.feedback == "not_interested"}
    applied_jobs = {application.job_id for application in applications}

    candidate_text = _candidate_text(user, applications, feedback_items)
    job_texts = [_job_text(job) for job in jobs]
    corpus = [candidate_text] + job_texts
    if not any(document.strip() for document in corpus):
        similarity_scores = [0.0 for _ in jobs]
    else:
        vectorizer = TfidfVectorizer(stop_words="english")
        matrix = vectorizer.fit_transform(corpus)
        similarity_scores = cosine_similarity(matrix[0:1], matrix[1:]).flatten()

    candidate_skills = _normalized_set(_split_csv(user.skills))
    preferred_locations = _split_csv(user.preferred_locations)

    results: list[tuple[Job, float, str]] = []
    for index, job in enumerate(jobs):
        if job.id in feedback_jobs:
            continue

        job_skills = _normalized_set(_split_csv(job.required_skills))
        skill_overlap = (
            len(candidate_skills & job_skills) / max(len(job_skills), 1)
            if job_skills
            else 0.5
        )
        location_score = _location_score(preferred_locations, job.location)
        salary_score = _salary_score(user.salary_expectation, job.salary)
        experience_score = _experience_score(user.experience_level, job.experience_level)
        feedback_adjustment = _feedback_adjustment(job, feedback_items)
        application_penalty = -0.25 if job.id in applied_jobs else 0.0

        semantic_score = float(similarity_scores[index]) if len(similarity_scores) > index else 0.0
        blended_score = (
            0.45 * semantic_score
            + 0.25 * skill_overlap
            + 0.12 * location_score
            + 0.10 * salary_score
            + 0.08 * experience_score
            + feedback_adjustment
            + application_penalty
        )
        score = max(0.01, min(0.99, blended_score))
        explanation = _build_explanation(
            skill_overlap,
            location_score,
            salary_score,
            experience_score,
            feedback_adjustment,
        )
        results.append((job, score, explanation))

    results.sort(key=lambda item: item[1], reverse=True)
    return [_serialize_recommendation(job, score, explanation) for job, score, explanation in results[:limit]]


def refresh_recommendations(db: Session, user_id: int, limit: int = 10) -> RecommendationResponse:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        now = datetime.now(timezone.utc)
        return RecommendationResponse(generated_at=now, refreshed=True, recommendations=[])

    jobs = db.query(Job).order_by(Job.created_at.desc()).all()
    if not jobs:
        now = datetime.now(timezone.utc)
        return RecommendationResponse(generated_at=now, refreshed=True, recommendations=[])

    recommendations = _compute_ranked_matches(db, user, jobs, limit)

    db.query(RecommendationSnapshot).filter(RecommendationSnapshot.user_id == user_id).delete()
    generated_at = datetime.now(timezone.utc)
    for item in recommendations:
        db.add(
            RecommendationSnapshot(
                user_id=user_id,
                job_id=item.job_id,
                score=item.match_percentage,
                explanation=item.explanation,
            )
        )
    db.commit()

    return RecommendationResponse(
        generated_at=generated_at,
        refreshed=True,
        recommendations=recommendations,
    )


def recommend_jobs(
    db: Session,
    user_id: int,
    force_refresh: bool = False,
    limit: int = 10,
) -> RecommendationResponse:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        now = datetime.now(timezone.utc)
        return RecommendationResponse(generated_at=now, refreshed=False, recommendations=[])

    latest_snapshot = (
        db.query(RecommendationSnapshot)
        .filter(RecommendationSnapshot.user_id == user_id)
        .order_by(RecommendationSnapshot.created_at.desc())
        .first()
    )
    if force_refresh or not latest_snapshot:
        return refresh_recommendations(db, user_id, limit)

    cutoff = datetime.now(timezone.utc) - timedelta(days=1)
    snapshot_items = (
        db.query(RecommendationSnapshot, Job)
        .join(Job, Job.id == RecommendationSnapshot.job_id)
        .filter(
            RecommendationSnapshot.user_id == user_id,
            RecommendationSnapshot.created_at >= cutoff,
        )
        .order_by(RecommendationSnapshot.score.desc())
        .limit(limit)
        .all()
    )
    if not snapshot_items:
        return refresh_recommendations(db, user_id, limit)

    recommendations = [
        RecommendationItem(
            job_id=job.id,
            title=job.title,
            company=job.company,
            location=job.location,
            salary=job.salary,
            match_percentage=round(snapshot.score, 2),
            explanation=snapshot.explanation,
            created_at=job.created_at,
        )
        for snapshot, job in snapshot_items
    ]
    return RecommendationResponse(
        generated_at=latest_snapshot.created_at,
        refreshed=False,
        recommendations=recommendations,
    )


def similar_jobs_for_job(db: Session, job_id: int, limit: int = 5) -> list[RecommendationItem]:
    base_job = db.query(Job).filter(Job.id == job_id).first()
    if not base_job:
        raise HTTPException(status_code=404, detail="Job not found")

    jobs = db.query(Job).filter(Job.id != job_id).all()
    if not jobs:
        return []

    corpus = [_job_text(base_job)] + [_job_text(job) for job in jobs]
    if not any(document.strip() for document in corpus):
        similarity_scores = [0.0 for _ in jobs]
    else:
        vectorizer = TfidfVectorizer(stop_words="english")
        matrix = vectorizer.fit_transform(corpus)
        similarity_scores = cosine_similarity(matrix[0:1], matrix[1:]).flatten()

    base_skills = _normalized_set(_split_csv(base_job.required_skills))
    ranked: list[tuple[Job, float]] = []
    for index, job in enumerate(jobs):
        overlap = 0.0
        job_skills = _normalized_set(_split_csv(job.required_skills))
        if base_skills or job_skills:
            overlap = len(base_skills & job_skills) / max(len(base_skills | job_skills), 1)
        score = (0.8 * float(similarity_scores[index])) + (0.2 * overlap)
        ranked.append((job, max(0.01, min(0.99, score))))

    ranked.sort(key=lambda item: item[1], reverse=True)
    return [
        _serialize_recommendation(job, score, "Similar title, skills, and description.")
        for job, score in ranked[:limit]
    ]


from app.services.candidate_service import split_csv as candidate_split_csv
from app.services.vector_service import cosine_similarity_score, deserialize_vector


def _normalized(values: list[str]) -> set[str]:
    return {value.strip().lower() for value in values if value.strip()}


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
    if "remote" in job_location_lower and any(location.lower() == "remote" for location in preferred_locations):
        return 1.0
    if any(location.lower() in job_location_lower for location in preferred_locations):
        return 1.0
    return 0.25


def _feedback_adjustment_v2(job: Job, feedback_items: list[Feedback]) -> float:
    tokens = _normalized([job.title, job.company, *candidate_split_csv(job.required_skills)])
    adjustment = 0.0
    for item in feedback_items:
        if not item.job:
            continue
        feedback_tokens = _normalized(
            [item.job.title, item.job.company, *candidate_split_csv(item.job.required_skills)]
        )
        overlap = len(tokens & feedback_tokens)
        if overlap == 0:
            continue
        if item.feedback == "interested":
            adjustment += min(0.1, overlap * 0.025)
        elif item.feedback == "not_interested":
            adjustment -= min(0.25, overlap * 0.06)
    return adjustment


def _candidate_summary(user: User) -> str:
    return user.profile_summary or (
        f"{user.experience_level.title()} candidate with skills in "
        f"{', '.join(candidate_split_csv(user.skills)[:5]) or 'generalist work'}."
    )


def score_candidate_for_job(db: Session, user: User, job: Job) -> dict:
    feedback_items = (
        db.query(Feedback)
        .filter(Feedback.user_id == user.id)
        .order_by(Feedback.created_at.desc())
        .all()
    )
    applications = db.query(Application).filter(Application.user_id == user.id).all()
    applied_jobs = {application.job_id for application in applications}

    candidate_vector = deserialize_vector(user.candidate_profile_vector)
    job_vector = deserialize_vector(job.job_vector)
    semantic_score = cosine_similarity_score(candidate_vector, job_vector)

    candidate_skills = _normalized(candidate_split_csv(user.skills))
    job_skills = _normalized(candidate_split_csv(job.required_skills))
    skill_overlap = (
        len(candidate_skills & job_skills) / max(len(job_skills), 1) if job_skills else 0.6
    )
    location_score = _location_alignment(candidate_split_csv(user.preferred_locations), job.location)
    salary_score = _salary_alignment(user.salary_expectation, job.salary)
    experience_score = _experience_alignment(user.experience_level, job.experience_level)
    feedback_adjustment = _feedback_adjustment_v2(job, feedback_items)
    application_penalty = -0.2 if job.id in applied_jobs else 0.0

    blended_score = (
        0.48 * semantic_score
        + 0.22 * skill_overlap
        + 0.12 * location_score
        + 0.08 * salary_score
        + 0.08 * experience_score
        + feedback_adjustment
        + application_penalty
    )
    score = max(0.0, min(0.99, blended_score))

    if skill_overlap >= 0.6:
        explanation = "Strong overlap between required skills and your saved profile."
    elif location_score >= 0.95:
        explanation = "Good location fit based on your preferred work locations."
    elif salary_score >= 0.95:
        explanation = "Salary range aligns with your current expectations."
    elif feedback_adjustment > 0:
        explanation = "Boosted by your positive feedback on similar roles."
    elif feedback_adjustment < 0:
        explanation = "Lowered because you marked similar roles as not interested."
    else:
        explanation = "Overall profile vector and job description are closely aligned."

    return {
        "match_percentage": round(score * 100, 2),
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
        RecommendationItem(
            job_id=job.id,
            title=job.title,
            company=job.company,
            location=job.location,
            salary=job.salary,
            match_percentage=round(snapshot.score, 2),
            explanation=snapshot.explanation,
            created_at=job.created_at,
        )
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
    excluded_job_ids = {item.job_id for item in feedback_items if item.feedback == "not_interested"}

    scored_items = []
    for job in jobs:
        if job.id in excluded_job_ids:
            continue
        scored = score_candidate_for_job(db, user, job)
        if scored["match_percentage"] <= 0:
            continue
        scored_items.append((job, scored))

    scored_items.sort(key=lambda item: item[1]["match_percentage"], reverse=True)

    db.query(RecommendationSnapshot).filter(RecommendationSnapshot.user_id == user_id).delete()
    recommendations = []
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
            RecommendationItem(
                job_id=job.id,
                title=job.title,
                company=job.company,
                location=job.location,
                salary=job.salary,
                match_percentage=scored["match_percentage"],
                explanation=scored["explanation"],
                created_at=job.created_at,
            )
        )
    db.commit()
    return RecommendationResponse(generated_at=now, refreshed=True, recommendations=recommendations)


def recommend_jobs(
    db: Session,
    user_id: int,
    force_refresh: bool = False,
    limit: int = 10,
) -> RecommendationResponse:
    now = datetime.now(timezone.utc)
    latest_snapshot = (
        db.query(RecommendationSnapshot)
        .filter(RecommendationSnapshot.user_id == user_id)
        .order_by(RecommendationSnapshot.created_at.desc())
        .first()
    )
    if force_refresh or not latest_snapshot:
        return refresh_recommendations(db, user_id, limit)

    if latest_snapshot.created_at < now - timedelta(days=1):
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

    base_vector = deserialize_vector(base_job.job_vector)
    base_skills = _normalized(candidate_split_csv(base_job.required_skills))
    jobs = db.query(Job).filter(Job.id != job_id).all()
    ranked = []
    for job in jobs:
        semantic_score = cosine_similarity_score(base_vector, deserialize_vector(job.job_vector))
        job_skills = _normalized(candidate_split_csv(job.required_skills))
        overlap = len(base_skills & job_skills) / max(len(base_skills | job_skills), 1) if (base_skills or job_skills) else 0.5
        score = max(0.0, min(0.99, (0.82 * semantic_score) + (0.18 * overlap)))
        ranked.append((job, score))

    ranked.sort(key=lambda item: item[1], reverse=True)
    return [
        RecommendationItem(
            job_id=job.id,
            title=job.title,
            company=job.company,
            location=job.location,
            salary=job.salary,
            match_percentage=round(score * 100, 2),
            explanation="Similar title, skills, and job description.",
            created_at=job.created_at,
        )
        for job, score in ranked[:limit]
    ]
