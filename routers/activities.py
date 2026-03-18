from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List, Optional
from datetime import datetime

from ..compat import get_db, get_current_user
from ..models.activities import Activity, ActivityStatus
from ..schemas.activities import ActivityCreate, ActivityUpdate, ActivityOut

router = APIRouter()


def _tenant(user) -> int:
    return getattr(user, "tenant_id", 1)


@router.get("/activities", response_model=List[ActivityOut])
def list_activities(
    client_id:  Optional[int]    = None,
    deal_id:    Optional[int]    = None,
    status:     Optional[str]    = None,
    overdue:    bool             = False,
    skip:       int              = 0,
    limit:      int              = 50,
    db:         Session          = Depends(get_db),
    user=Depends(get_current_user),
):
    q = db.query(Activity).filter(Activity.tenant_id == _tenant(user))
    if client_id is not None:
        q = q.filter(Activity.client_id == client_id)
    if deal_id is not None:
        q = q.filter(Activity.deal_id == deal_id)
    if status:
        q = q.filter(Activity.status == status)
    if overdue:
        q = q.filter(
            and_(
                Activity.due_date < datetime.utcnow(),
                Activity.status == ActivityStatus.pending,
            )
        )
    return q.order_by(Activity.due_date.asc().nullslast()).offset(skip).limit(limit).all()


@router.post("/activities", response_model=ActivityOut, status_code=status.HTTP_201_CREATED)
def create_activity(
    payload: ActivityCreate,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    obj = Activity(**payload.model_dump(), tenant_id=_tenant(user))
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.get("/activities/{activity_id}", response_model=ActivityOut)
def get_activity(
    activity_id: int,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    obj = db.query(Activity).filter(Activity.id == activity_id, Activity.tenant_id == _tenant(user)).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Activity not found")
    return obj


@router.put("/activities/{activity_id}", response_model=ActivityOut)
def update_activity(
    activity_id: int,
    payload: ActivityUpdate,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    obj = db.query(Activity).filter(Activity.id == activity_id, Activity.tenant_id == _tenant(user)).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Activity not found")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    db.commit()
    db.refresh(obj)
    return obj


@router.delete("/activities/{activity_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_activity(
    activity_id: int,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    obj = db.query(Activity).filter(Activity.id == activity_id, Activity.tenant_id == _tenant(user)).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Activity not found")
    db.delete(obj)
    db.commit()
