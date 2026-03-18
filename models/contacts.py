from sqlalchemy import Column, Integer, Boolean, DateTime, ForeignKey
from sqlalchemy.sql import func
from ..compat import Base, string_column


class Contact(Base):
    __tablename__ = "crm_contacts"

    id         = Column(Integer, primary_key=True, index=True)
    tenant_id  = Column(Integer, nullable=False, index=True)
    client_id  = Column(Integer, nullable=True, index=True)   # FK to core clients (nullable)

    name       = string_column(nullable=False)
    email      = string_column(nullable=True)
    phone      = string_column(nullable=True)
    role       = string_column(length=100, nullable=True)     # e.g. "Decision Maker", "Billing"
    notes      = string_column(nullable=True)
    is_primary = Column(Boolean, default=False, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
