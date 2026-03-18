from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from ..compat import get_db, get_current_user
from ..models.contacts import Contact
from ..schemas.contacts import ContactCreate, ContactUpdate, ContactOut

router = APIRouter()


def _tenant(user) -> int:
    return getattr(user, "tenant_id", 1)


@router.get("/contacts", response_model=List[ContactOut])
def list_contacts(
    client_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    q = db.query(Contact).filter(Contact.tenant_id == _tenant(user))
    if client_id is not None:
        q = q.filter(Contact.client_id == client_id)
    return q.offset(skip).limit(limit).all()


@router.post("/contacts", response_model=ContactOut, status_code=status.HTTP_201_CREATED)
def create_contact(
    payload: ContactCreate,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    obj = Contact(**payload.model_dump(), tenant_id=_tenant(user))
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.get("/contacts/{contact_id}", response_model=ContactOut)
def get_contact(
    contact_id: int,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    obj = db.query(Contact).filter(Contact.id == contact_id, Contact.tenant_id == _tenant(user)).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Contact not found")
    return obj


@router.put("/contacts/{contact_id}", response_model=ContactOut)
def update_contact(
    contact_id: int,
    payload: ContactUpdate,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    obj = db.query(Contact).filter(Contact.id == contact_id, Contact.tenant_id == _tenant(user)).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Contact not found")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    db.commit()
    db.refresh(obj)
    return obj


@router.delete("/contacts/{contact_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_contact(
    contact_id: int,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    obj = db.query(Contact).filter(Contact.id == contact_id, Contact.tenant_id == _tenant(user)).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Contact not found")
    db.delete(obj)
    db.commit()
