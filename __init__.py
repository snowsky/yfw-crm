from .routers import contacts_router, activities_router, pipeline_router, leads_router


def register_plugin(app, mcp_registry=None, feature_gate=None):
    """Entry point called by YourFinanceWORKS plugin loader."""
    prefix = "/api/v1/crm"
    tags   = ["crm"]

    app.include_router(contacts_router,  prefix=prefix, tags=tags)
    app.include_router(activities_router, prefix=prefix, tags=tags)
    app.include_router(pipeline_router,  prefix=prefix, tags=tags)
    app.include_router(leads_router,     prefix=prefix, tags=tags)

    if mcp_registry:
        try:
            from .mcp.crm_provider import CrmMCPProvider
            mcp_registry.register_provider("crm", CrmMCPProvider())
        except Exception:
            pass

    return {
        "name": "crm",
        "version": "1.0.0",
        "routes": [f"{prefix}/contacts", f"{prefix}/activities", f"{prefix}/pipeline", f"{prefix}/leads"],
    }
