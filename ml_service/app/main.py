from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Routers
from app.api import auth, candidate, jobs, recommendation, feedback, notifications

# DB init
from app.db.init_db import init_db

# Config
from app.core.config import settings

# Create app
app = FastAPI(
    title=settings.PROJECT_NAME,
    version="1.0.0"
)

# 🔥 CORS (IMPORTANT for frontend React)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # change in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 🔥 Startup Event (DB Initialization)
@app.on_event("startup")
def on_startup():
    init_db()


# 🔗 Include Routers
app.include_router(auth.router, prefix="/auth", tags=["Auth"])
app.include_router(candidate.router, prefix="/candidate", tags=["Candidate"])
app.include_router(jobs.router, prefix="/jobs", tags=["Jobs"])
app.include_router(recommendation.router, prefix="/recommend", tags=["Recommendation"])
app.include_router(feedback.router, prefix="/feedback", tags=["Feedback"])
app.include_router(notifications.router, prefix="/notifications", tags=["Notifications"])


# 🏠 Root Endpoint
@app.get("/")
def root():
    return {
        "message": f"{settings.PROJECT_NAME} is running 🚀"
    }


# ❤️ Health Check (VERY IMPORTANT FOR DOCKER / AWS)
@app.get("/health")
def health_check():
    return {"status": "healthy"}