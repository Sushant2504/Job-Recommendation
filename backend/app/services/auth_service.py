from sqlalchemy.orm import Session
from app.core.security import hash_password
from app.models.user import User

def create_user(db: Session, name: str, email: str, password: str, skills: list | None = None):
    """Create a new user"""
    skills_str = ",".join(skills) if skills else ""
    hashed_password = hash_password(password)
    
    user = User(
        name=name,
        email=email,
        password=hashed_password,
        skills=skills_str
    )
    
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def get_user_by_email(db: Session, email: str):
    """Get user by email"""
    return db.query(User).filter(User.email == email).first()

def has_usable_password(user: User) -> bool:
    """Check if user has a usable password hash"""
    password = user.password or ""
    if not password or password == "profile-only-account":
        return False
    return password.startswith("$")

def set_user_password(db: Session, user: User, password: str):
    """Set a new password for user"""
    user.password = hash_password(password)
    db.commit()
    db.refresh(user)
    return user
