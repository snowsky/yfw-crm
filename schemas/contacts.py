from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime


class ContactBase(BaseModel):
    client_id:  Optional[int]  = None
    name:       str
    email:      Optional[str]  = None
    phone:      Optional[str]  = None
    role:       Optional[str]  = None
    notes:      Optional[str]  = None
    is_primary: bool           = False


class ContactCreate(ContactBase):
    pass


class ContactUpdate(BaseModel):
    client_id:  Optional[int]  = None
    name:       Optional[str]  = None
    email:      Optional[str]  = None
    phone:      Optional[str]  = None
    role:       Optional[str]  = None
    notes:      Optional[str]  = None
    is_primary: Optional[bool] = None


class ContactOut(ContactBase):
    model_config = ConfigDict(from_attributes=True)
    id:         int
    tenant_id:  int
    created_at: datetime
    updated_at: datetime
