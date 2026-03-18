"""
Standalone entry point.

Run locally (from the parent directory of crm/):
    PYTHONPATH=. uvicorn crm.standalone.main:app --reload

Run via Docker Compose (from the crm/ root):
    cp .env.example .env   # first time only
    docker compose up
"""
from fastapi import APIRouter, Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from ..routers import contacts_router, activities_router, pipeline_router, leads_router
from .database import create_tables, get_db
from .auth import create_access_token, seed_admin, verify_password, User

app = FastAPI(
    title="CRM",
    description="Standalone CRM — contacts, activities, pipeline, leads",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

PREFIX = "/api/v1/crm"

# Auth router
auth_router = APIRouter()


@auth_router.post("/token")
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == form.username).first()
    if not user or not verify_password(form.password, user.hashed_pw):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    token = create_access_token({"sub": user.email})
    return {"access_token": token, "token_type": "bearer"}


app.include_router(auth_router,      prefix=f"{PREFIX}/auth", tags=["auth"])
app.include_router(contacts_router,  prefix=PREFIX, tags=["crm"])
app.include_router(activities_router, prefix=PREFIX, tags=["crm"])
app.include_router(pipeline_router,  prefix=PREFIX, tags=["crm"])
app.include_router(leads_router,     prefix=PREFIX, tags=["crm"])


@app.on_event("startup")
def startup():
    create_tables()
    db = next(get_db())
    try:
        seed_admin(db)
    finally:
        db.close()


@app.get("/health")
def health():
    return {"status": "ok"}
