from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from ..compat import get_db, get_current_user
from ..models.leads import Lead, LeadNote, LeadStage
from ..schemas.leads import LeadCreate, LeadUpdate, LeadOut, LeadNoteCreate, LeadNoteOut

router = APIRouter()


def _tenant(user) -> int:
    return getattr(user, "tenant_id", 1)


@router.get("/leads", response_model=List[LeadOut])
def list_leads(
    stage:  Optional[str] = None,
    skip:   int           = 0,
    limit:  int           = 50,
    db:     Session       = Depends(get_db),
    user=Depends(get_current_user),
):
    q = db.query(Lead).filter(Lead.tenant_id == _tenant(user))
    if stage:
        q = q.filter(Lead.stage == stage)
    return q.order_by(Lead.score.desc()).offset(skip).limit(limit).all()


@router.post("/leads", response_model=LeadOut, status_code=status.HTTP_201_CREATED)
def create_lead(payload: LeadCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    obj = Lead(**payload.model_dump(), tenant_id=_tenant(user))
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.get("/leads/{lead_id}", response_model=LeadOut)
def get_lead(lead_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    obj = db.query(Lead).filter(Lead.id == lead_id, Lead.tenant_id == _tenant(user)).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Lead not found")
    return obj


@router.put("/leads/{lead_id}", response_model=LeadOut)
def update_lead(lead_id: int, payload: LeadUpdate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    obj = db.query(Lead).filter(Lead.id == lead_id, Lead.tenant_id == _tenant(user)).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Lead not found")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    db.commit()
    db.refresh(obj)
    return obj


@router.post("/leads/{lead_id}/convert", response_model=LeadOut)
def convert_lead(
    lead_id:   int,
    client_id: int,
    db:        Session = Depends(get_db),
    user=Depends(get_current_user),
):
    """Mark lead as converted and link to the newly created client."""
    obj = db.query(Lead).filter(Lead.id == lead_id, Lead.tenant_id == _tenant(user)).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Lead not found")
    obj.stage = LeadStage.converted
    obj.converted_client_id = client_id
    db.commit()
    db.refresh(obj)
    return obj


@router.delete("/leads/{lead_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_lead(lead_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    obj = db.query(Lead).filter(Lead.id == lead_id, Lead.tenant_id == _tenant(user)).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Lead not found")
    db.delete(obj)
    db.commit()


# ── Lead notes ────────────────────────────────────────────────────────────────

@router.get("/leads/{lead_id}/notes", response_model=List[LeadNoteOut])
def list_lead_notes(lead_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    return db.query(LeadNote).filter(LeadNote.lead_id == lead_id).order_by(LeadNote.created_at.desc()).all()


@router.post("/leads/{lead_id}/notes", response_model=LeadNoteOut, status_code=status.HTTP_201_CREATED)
def create_lead_note(lead_id: int, payload: LeadNoteCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    obj = LeadNote(lead_id=lead_id, content=payload.content, created_by=getattr(user, "id", None))
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.delete("/leads/{lead_id}/notes/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_lead_note(lead_id: int, note_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    obj = db.query(LeadNote).filter(LeadNote.id == note_id, LeadNote.lead_id == lead_id).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Note not found")
    db.delete(obj)
    db.commit()
