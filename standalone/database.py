from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from .config import settings

engine = create_engine(settings.database_url)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    db._crm_tenant_id = 1  # single implicit tenant in standalone mode
    try:
        yield db
    finally:
        db.close()


def create_tables():
    """Create all CRM tables. Called at startup."""
    # Import models so they register with Base.metadata
    from ..models import Contact, Activity, PipelineStage, Deal, DealStageHistory, Lead, LeadNote  # noqa
    Base.metadata.create_all(bind=engine)
