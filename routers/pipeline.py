from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from ..compat import get_db, get_current_user
from ..models.pipeline import PipelineStage, Deal, DealStageHistory, DealStatus
from ..schemas.pipeline import (
    StageCreate, StageOut,
    DealCreate, DealUpdate, DealOut,
    PipelineSummary, PipelineStageGroup,
)

router = APIRouter()


def _tenant(user) -> int:
    return getattr(user, "tenant_id", 1)


# ── Stages ────────────────────────────────────────────────────────────────────

@router.get("/stages", response_model=List[StageOut])
def list_stages(db: Session = Depends(get_db), user=Depends(get_current_user)):
    return db.query(PipelineStage).filter(PipelineStage.tenant_id == _tenant(user)).order_by(PipelineStage.color).all()


@router.post("/stages", response_model=StageOut, status_code=status.HTTP_201_CREATED)
def create_stage(payload: StageCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    obj = PipelineStage(**payload.model_dump(), tenant_id=_tenant(user))
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.put("/stages/{stage_id}", response_model=StageOut)
def update_stage(stage_id: int, payload: StageCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    obj = db.query(PipelineStage).filter(PipelineStage.id == stage_id, PipelineStage.tenant_id == _tenant(user)).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Stage not found")
    for k, v in payload.model_dump().items():
        setattr(obj, k, v)
    db.commit()
    db.refresh(obj)
    return obj


@router.delete("/stages/{stage_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_stage(stage_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    obj = db.query(PipelineStage).filter(PipelineStage.id == stage_id, PipelineStage.tenant_id == _tenant(user)).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Stage not found")
    db.delete(obj)
    db.commit()


# ── Deals ─────────────────────────────────────────────────────────────────────

@router.get("/deals", response_model=List[DealOut])
def list_deals(
    stage_id: int = None,
    status:   str = None,
    skip:     int = 0,
    limit:    int = 50,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    q = db.query(Deal).filter(Deal.tenant_id == _tenant(user))
    if stage_id:
        q = q.filter(Deal.stage_id == stage_id)
    if status:
        q = q.filter(Deal.status == status)
    return q.offset(skip).limit(limit).all()


@router.post("/deals", response_model=DealOut, status_code=status.HTTP_201_CREATED)
def create_deal(payload: DealCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    obj = Deal(**payload.model_dump(), tenant_id=_tenant(user))
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.get("/deals/{deal_id}", response_model=DealOut)
def get_deal(deal_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    obj = db.query(Deal).filter(Deal.id == deal_id, Deal.tenant_id == _tenant(user)).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Deal not found")
    return obj


@router.put("/deals/{deal_id}", response_model=DealOut)
def update_deal(deal_id: int, payload: DealUpdate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    obj = db.query(Deal).filter(Deal.id == deal_id, Deal.tenant_id == _tenant(user)).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Deal not found")

    old_stage = obj.stage_id
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)

    # Record stage change
    if payload.stage_id is not None and payload.stage_id != old_stage:
        history = DealStageHistory(
            deal_id=deal_id,
            from_stage_id=old_stage,
            to_stage_id=payload.stage_id,
            changed_by=getattr(user, "id", None),
        )
        db.add(history)

    db.commit()
    db.refresh(obj)
    return obj


@router.delete("/deals/{deal_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_deal(deal_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    obj = db.query(Deal).filter(Deal.id == deal_id, Deal.tenant_id == _tenant(user)).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Deal not found")
    db.delete(obj)
    db.commit()


# ── Pipeline summary ──────────────────────────────────────────────────────────

@router.get("/pipeline", response_model=PipelineSummary)
def get_pipeline(db: Session = Depends(get_db), user=Depends(get_current_user)):
    tid = _tenant(user)
    stages = db.query(PipelineStage).filter(PipelineStage.tenant_id == tid).order_by(PipelineStage.color).all()
    open_deals = db.query(Deal).filter(Deal.tenant_id == tid, Deal.status == DealStatus.open).all()

    deals_by_stage: dict[int | None, list] = {}
    for d in open_deals:
        deals_by_stage.setdefault(d.stage_id, []).append(d)

    groups = []
    for stage in stages:
        stage_deals = deals_by_stage.get(stage.id, [])
        groups.append(PipelineStageGroup(
            stage=stage,
            deals=stage_deals,
            total_value=sum(d.value or 0 for d in stage_deals),
        ))

    unassigned = deals_by_stage.get(None, [])
    total_value = sum(d.value or 0 for d in open_deals)

    return PipelineSummary(
        stages=groups,
        unassigned_deals=unassigned,
        total_open=len(open_deals),
        total_value=total_value,
    )
