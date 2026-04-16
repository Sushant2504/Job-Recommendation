from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import auth, candidate, dev, employer, feedback, jobs, notifications, recommendation
from app.db.init_db import init_db
app = FastAPI(title="Job Recommendation System")

# CORS Configuration - FIXED VERSION
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://0.0.0.0:3000",
        "http://0.0.0.0:5173",
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Accept"],
    expose_headers=["Authorization"],
)

@app.on_event("startup")
def on_startup():
    init_db()

# Your routers
app.include_router(auth.router, prefix="/auth", tags=["Auth"])
app.include_router(candidate.router, prefix="/candidate", tags=["Candidate"])
app.include_router(jobs.router, prefix="/jobs", tags=["Jobs"])
app.include_router(recommendation.router, prefix="/recommend", tags=["Recommendation"])
app.include_router(feedback.router, prefix="/feedback", tags=["Feedback"])
app.include_router(notifications.router, prefix="/notifications", tags=["Notifications"])
app.include_router(employer.router, prefix="/employer", tags=["Employer"])
app.include_router(dev.router, prefix="/dev", tags=["Dev"])

@app.get("/")
def root():
    return {"message": "API running with DB 🚀"}

# Add OPTIONS handler for preflight requests
@app.options("/{rest_of_path:path}")
async def preflight_handler():
    return {"message": "OK"}
