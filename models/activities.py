import enum
from sqlalchemy import Column, Integer, DateTime, ForeignKey, Enum, Text
from sqlalchemy.sql import func
from ..compat import Base, string_column


class ActivityType(str, enum.Enum):
    task    = "task"
    call    = "call"
    meeting = "meeting"
    email   = "email"


class ActivityStatus(str, enum.Enum):
    pending   = "pending"
    completed = "completed"
    cancelled = "cancelled"


class Activity(Base):
    __tablename__ = "crm_activities"

    id               = Column(Integer, primary_key=True, index=True)
    tenant_id        = Column(Integer, nullable=False, index=True)

    type             = Column(Enum(ActivityType), nullable=False)
    title            = string_column(nullable=False)
    description      = string_column(nullable=True)
    status           = Column(Enum(ActivityStatus), default=ActivityStatus.pending, nullable=False)
    outcome          = string_column(nullable=True)

    due_date         = Column(DateTime(timezone=True), nullable=True)
    duration_minutes = Column(Integer, nullable=True)
    completed_at     = Column(DateTime(timezone=True), nullable=True)

    client_id        = Column(Integer, nullable=True, index=True)
    contact_id       = Column(Integer, ForeignKey("crm_contacts.id", ondelete="SET NULL"), nullable=True)
    deal_id          = Column(Integer, ForeignKey("crm_deals.id",    ondelete="SET NULL"), nullable=True)
    assigned_user_id = Column(Integer, nullable=True)

    created_at       = Column(DateTime(timezone=True), server_default=func.now())
    updated_at       = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
