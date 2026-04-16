from pathlib import Path

from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "Job Recommendation System"

    DATABASE_URL: str = "sqlite:///./job_recommendation.db"
    CHROMA_PATH: str = str(Path("./chroma_store"))
    EMBED_MODEL: str = "BAAI/bge-small-en-v1.5"

    SECRET_KEY: str = "supersecretkey"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    class Config:
        env_file = ".env"   # 🔥 enables Docker env override

settings = Settings()
