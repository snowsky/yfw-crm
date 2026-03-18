import enum
from sqlalchemy import Column, Integer, DateTime, ForeignKey, Enum
from sqlalchemy.sql import func
from ..compat import Base, string_column


class LeadStage(str, enum.Enum):
    new           = "new"
    contacted     = "contacted"
    qualified     = "qualified"
    converted     = "converted"
    disqualified  = "disqualified"


class LeadSource(str, enum.Enum):
    web        = "web"
    referral   = "referral"
    cold       = "cold"
    event      = "event"
    import_csv = "import"
    other      = "other"


class Lead(Base):
    __tablename__ = "crm_leads"

    id                   = Column(Integer, primary_key=True, index=True)
    tenant_id            = Column(Integer, nullable=False, index=True)
    name                 = string_column(nullable=False)
    email                = string_column(nullable=True)
    phone                = string_column(nullable=True)
    company              = string_column(nullable=True)
    source               = Column(Enum(LeadSource), default=LeadSource.other, nullable=False)
    score                = Column(Integer, default=0, nullable=False)
    stage                = Column(Enum(LeadStage), default=LeadStage.new, nullable=False, index=True)
    assigned_user_id     = Column(Integer, nullable=True)
    converted_client_id  = Column(Integer, nullable=True)
    disqualified_reason  = string_column(nullable=True)
    created_at           = Column(DateTime(timezone=True), server_default=func.now())
    updated_at           = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class LeadNote(Base):
    __tablename__ = "crm_lead_notes"

    id         = Column(Integer, primary_key=True, index=True)
    lead_id    = Column(Integer, ForeignKey("crm_leads.id", ondelete="CASCADE"), nullable=False, index=True)
    content    = string_column(nullable=False)
    created_by = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
