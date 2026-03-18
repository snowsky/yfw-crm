import enum
from sqlalchemy import Column, Integer, Float, DateTime, ForeignKey, Enum
from sqlalchemy.sql import func
from ..compat import Base, string_column


class DealStatus(str, enum.Enum):
    open = "open"
    won  = "won"
    lost = "lost"


class PipelineStage(Base):
    __tablename__ = "crm_pipeline_stages"

    id          = Column(Integer, primary_key=True, index=True)
    tenant_id   = Column(Integer, nullable=False, index=True)
    name        = string_column(length=100, nullable=False)
    color       = Column(Integer, default=0, nullable=False)  # order position
    probability = Column(Float, default=0.0, nullable=False)  # 0.0–1.0
    created_at  = Column(DateTime(timezone=True), server_default=func.now())


class Deal(Base):
    __tablename__ = "crm_deals"

    id                 = Column(Integer, primary_key=True, index=True)
    tenant_id          = Column(Integer, nullable=False, index=True)
    title              = string_column(nullable=False)
    client_id          = Column(Integer, nullable=True, index=True)
    stage_id           = Column(Integer, ForeignKey("crm_pipeline_stages.id", ondelete="SET NULL"), nullable=True)
    value              = Column(Float, nullable=True)
    currency           = string_column(length=10, nullable=True)
    expected_close_date = Column(DateTime(timezone=True), nullable=True)
    assigned_user_id   = Column(Integer, nullable=True)
    status             = Column(Enum(DealStatus), default=DealStatus.open, nullable=False)
    lost_reason        = string_column(nullable=True)
    created_at         = Column(DateTime(timezone=True), server_default=func.now())
    updated_at         = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class DealStageHistory(Base):
    __tablename__ = "crm_deal_stage_history"

    id            = Column(Integer, primary_key=True, index=True)
    deal_id       = Column(Integer, ForeignKey("crm_deals.id", ondelete="CASCADE"), nullable=False, index=True)
    from_stage_id = Column(Integer, ForeignKey("crm_pipeline_stages.id", ondelete="SET NULL"), nullable=True)
    to_stage_id   = Column(Integer, ForeignKey("crm_pipeline_stages.id", ondelete="SET NULL"), nullable=True)
    changed_by    = Column(Integer, nullable=True)
    changed_at    = Column(DateTime(timezone=True), server_default=func.now())
