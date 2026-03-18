from pydantic import BaseModel, ConfigDict
from typing import Optional, List
from datetime import datetime
from ..models.pipeline import DealStatus


class StageCreate(BaseModel):
    name:        str
    color:       int   = 0
    probability: float = 0.0


class StageOut(StageCreate):
    model_config = ConfigDict(from_attributes=True)
    id:         int
    tenant_id:  int
    created_at: datetime


class DealBase(BaseModel):
    title:               str
    client_id:           Optional[int]      = None
    stage_id:            Optional[int]      = None
    value:               Optional[float]    = None
    currency:            Optional[str]      = None
    expected_close_date: Optional[datetime] = None
    assigned_user_id:    Optional[int]      = None


class DealCreate(DealBase):
    pass


class DealUpdate(BaseModel):
    title:               Optional[str]       = None
    client_id:           Optional[int]       = None
    stage_id:            Optional[int]       = None
    value:               Optional[float]     = None
    currency:            Optional[str]       = None
    expected_close_date: Optional[datetime]  = None
    assigned_user_id:    Optional[int]       = None
    status:              Optional[DealStatus] = None
    lost_reason:         Optional[str]       = None


class DealOut(DealBase):
    model_config = ConfigDict(from_attributes=True)
    id:          int
    tenant_id:   int
    status:      DealStatus
    lost_reason: Optional[str] = None
    created_at:  datetime
    updated_at:  datetime


class PipelineStageGroup(BaseModel):
    stage:      StageOut
    deals:      List[DealOut]
    total_value: float


class PipelineSummary(BaseModel):
    stages:           List[PipelineStageGroup]
    unassigned_deals: List[DealOut] = []
    total_open:       int
    total_value:      float
