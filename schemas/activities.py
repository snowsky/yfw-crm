from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime
from ..models.activities import ActivityType, ActivityStatus


class ActivityBase(BaseModel):
    type:             ActivityType
    title:            str
    description:      Optional[str]      = None
    status:           ActivityStatus     = ActivityStatus.pending
    due_date:         Optional[datetime] = None
    duration_minutes: Optional[int]      = None
    client_id:        Optional[int]      = None
    contact_id:       Optional[int]      = None
    deal_id:          Optional[int]      = None
    assigned_user_id: Optional[int]      = None


class ActivityCreate(ActivityBase):
    pass


class ActivityUpdate(BaseModel):
    title:            Optional[str]           = None
    description:      Optional[str]           = None
    status:           Optional[ActivityStatus] = None
    outcome:          Optional[str]           = None
    due_date:         Optional[datetime]      = None
    duration_minutes: Optional[int]           = None
    contact_id:       Optional[int]           = None
    deal_id:          Optional[int]           = None
    assigned_user_id: Optional[int]           = None
    completed_at:     Optional[datetime]      = None


class ActivityOut(ActivityBase):
    model_config = ConfigDict(from_attributes=True)
    id:           int
    tenant_id:    int
    outcome:      Optional[str]      = None
    completed_at: Optional[datetime] = None
    created_at:   datetime
    updated_at:   datetime
