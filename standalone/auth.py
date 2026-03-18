"""
Minimal JWT auth for standalone mode.
Single admin user seeded from env vars (ADMIN_EMAIL / ADMIN_PASSWORD).
"""
from datetime import datetime, timedelta, timezone
from typing import Optional

import bcrypt as _bcrypt

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import Session

from .config import settings
from .database import Base, get_db

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/crm/auth/token")


class User(Base):
    __tablename__ = "crm_users"
    id         = Column(Integer, primary_key=True, index=True)
    email      = Column(String(255), unique=True, index=True, nullable=False)
    hashed_pw  = Column(String(255), nullable=False)
    is_active  = Column(Boolean, default=True)
    tenant_id  = Column(Integer, default=1, nullable=False)
    role       = Column(String(50), default="admin")


def verify_password(plain: str, hashed: str) -> bool:
    return _bcrypt.checkpw(plain.encode(), hashed.encode())


def hash_password(plain: str) -> str:
    return _bcrypt.hashpw(plain.encode(), _bcrypt.gensalt()).decode()


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=settings.access_token_expire_minutes))
    to_encode["exp"] = expire
    return jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    credentials_exc = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        email: str = payload.get("sub")
        if not email:
            raise credentials_exc
    except JWTError:
        raise credentials_exc

    user = db.query(User).filter(User.email == email).first()
    if not user or not user.is_active:
        raise credentials_exc
    return user


def seed_admin(db: Session) -> None:
    """Create the default admin user if it doesn't exist."""
    import os
    email    = os.environ.get("ADMIN_EMAIL",    "admin@crm.local")
    password = os.environ.get("ADMIN_PASSWORD", "changeme")
    if not db.query(User).filter(User.email == email).first():
        db.add(User(email=email, hashed_pw=hash_password(password)))
        db.commit()
