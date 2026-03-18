from typing import Any, Dict


class CrmMCPProvider:
    """Exposes CRM data to the YourFinanceWORKS AI assistant."""

    provider_name = "crm"
    version       = "1.0.0"

    async def get_pipeline_summary(self, tenant_id: int) -> Dict[str, Any]:
        from ..compat import get_db
        from ..models.pipeline import Deal, PipelineStage, DealStatus
        db = next(get_db())
        try:
            stages = db.query(PipelineStage).filter(PipelineStage.tenant_id == tenant_id).all()
            open_deals = db.query(Deal).filter(Deal.tenant_id == tenant_id, Deal.status == DealStatus.open).all()
            return {
                "total_open_deals": len(open_deals),
                "total_pipeline_value": sum(d.value or 0 for d in open_deals),
                "stages": [{"name": s.name, "deal_count": sum(1 for d in open_deals if d.stage_id == s.id)} for s in stages],
            }
        finally:
            db.close()

    async def get_overdue_activities(self, tenant_id: int) -> Dict[str, Any]:
        from datetime import datetime
        from ..compat import get_db
        from ..models.activities import Activity, ActivityStatus
        db = next(get_db())
        try:
            overdue = db.query(Activity).filter(
                Activity.tenant_id == tenant_id,
                Activity.status == ActivityStatus.pending,
                Activity.due_date < datetime.utcnow(),
            ).all()
            return {
                "overdue_count": len(overdue),
                "activities": [{"id": a.id, "title": a.title, "due_date": str(a.due_date)} for a in overdue[:10]],
            }
        finally:
            db.close()

    async def get_lead_summary(self, tenant_id: int) -> Dict[str, Any]:
        from ..compat import get_db
        from ..models.leads import Lead, LeadStage
        db = next(get_db())
        try:
            leads = db.query(Lead).filter(Lead.tenant_id == tenant_id).all()
            by_stage = {}
            for lead in leads:
                by_stage[lead.stage.value] = by_stage.get(lead.stage.value, 0) + 1
            return {"total": len(leads), "by_stage": by_stage}
        finally:
            db.close()
