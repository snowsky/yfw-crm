from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime
from ..models.leads import LeadStage, LeadSource


class LeadBase(BaseModel):
    name:             str
    email:            Optional[str]       = None
    phone:            Optional[str]       = None
    company:          Optional[str]       = None
    source:           LeadSource          = LeadSource.other
    score:            int                 = 0
    assigned_user_id: Optional[int]       = None


class LeadCreate(LeadBase):
    pass


class LeadUpdate(BaseModel):
    name:             Optional[str]       = None
    email:            Optional[str]       = None
    phone:            Optional[str]       = None
    company:          Optional[str]       = None
    source:           Optional[LeadSource] = None
    score:            Optional[int]       = None
    stage:            Optional[LeadStage] = None
    assigned_user_id: Optional[int]       = None
    disqualified_reason: Optional[str]    = None


class LeadOut(LeadBase):
    model_config = ConfigDict(from_attributes=True)
    id:                  int
    tenant_id:           int
    stage:               LeadStage
    converted_client_id: Optional[int] = None
    disqualified_reason: Optional[str] = None
    created_at:          datetime
    updated_at:          datetime


class LeadNoteCreate(BaseModel):
    content: str


class LeadNoteOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id:         int
    lead_id:    int
    content:    str
    created_by: Optional[int] = None
    created_at: datetime
