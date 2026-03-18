# CRM Plugin for YourFinanceWORKS

A plugin that adds CRM capabilities to [YourFinanceWORKS](https://github.com/yourfinanceworks/invoice-app): contacts, activities, deal pipeline, and leads — all multi-tenant and scoped to the authenticated user.

It can run in two modes:
- **Plugin mode** — installed into a YourFinanceWORKS instance, shares its database and auth
- **Standalone mode** — runs as its own FastAPI + PostgreSQL service via Docker Compose

---

## Features

| Module | What it does |
|---|---|
| **Contacts** | People linked to clients — name, email, phone, role, primary flag |
| **Activities** | Tasks, calls, meetings, and emails with due dates, outcomes, and status tracking |
| **Pipeline** | Kanban-style deal stages with win probability; full deal stage history |
| **Leads** | Inbound lead tracking with scoring, source, stage progression, and notes |

All modules are multi-tenant: every record is scoped to `tenant_id` derived from the authenticated JWT.

---

## Installation into YourFinanceWORKS

### Via the Plugin Manager (recommended)

In YourFinanceWORKS, go to **Settings → Plugins → Install from Git** and enter the repository URL. The platform will clone the repo, copy backend files into `api/plugins/crm/` and frontend files into `ui/src/plugins/crm/`, then prompt you to restart the server.

After restart, enable the plugin from the Plugin Management page. The sidebar will show **Contacts**, **Activities**, **Pipeline**, and **Leads**.

### Manual

```bash
# Backend
cp -r . /path/to/invoice_app/api/plugins/crm
rm -rf /path/to/invoice_app/api/plugins/crm/ui \
       /path/to/invoice_app/api/plugins/crm/standalone \
       /path/to/invoice_app/api/plugins/crm/.git

# Frontend
cp -r ui/ /path/to/invoice_app/ui/src/plugins/crm
```

Then restart the API server and rebuild/reload the frontend. Enable the plugin in Settings → Plugins.

---

## Standalone Mode

Runs the CRM as a fully independent service — useful for development or use outside YourFinanceWORKS.

```bash
cp .env.example .env   # edit credentials as needed
docker compose up
```

| Service | URL |
|---|---|
| API | http://localhost:8000 |
| API docs | http://localhost:8000/docs |
| UI | http://localhost:3000 |

Default admin credentials are set in `.env` (`ADMIN_EMAIL` / `ADMIN_PASSWORD`).

To run locally without Docker:

```bash
pip install -r requirements.txt
cp .env.example .env
# Start a PostgreSQL instance and set DATABASE_URL in .env
PYTHONPATH=.. uvicorn crm.standalone.main:app --reload
```

---

## API Reference

All endpoints are prefixed `/api/v1/crm` and require a Bearer token.

### Contacts

| Method | Path | Description |
|---|---|---|
| `GET` | `/contacts` | List contacts (optional `?client_id=`) |
| `POST` | `/contacts` | Create a contact |
| `GET` | `/contacts/{id}` | Get a contact |
| `PUT` | `/contacts/{id}` | Update a contact |
| `DELETE` | `/contacts/{id}` | Delete a contact |

### Activities

| Method | Path | Description |
|---|---|---|
| `GET` | `/activities` | List activities (filter by `?client_id=`, `?status=`, `?type=`) |
| `POST` | `/activities` | Create an activity |
| `GET` | `/activities/{id}` | Get an activity |
| `PUT` | `/activities/{id}` | Update an activity |
| `DELETE` | `/activities/{id}` | Delete an activity |

### Pipeline

| Method | Path | Description |
|---|---|---|
| `GET` | `/pipeline` | Full pipeline summary — stages with deals and total values |
| `GET` | `/stages` | List pipeline stages |
| `POST` | `/stages` | Create a stage |
| `PUT` | `/stages/{id}` | Update a stage |
| `DELETE` | `/stages/{id}` | Delete a stage |
| `GET` | `/deals` | List deals (filter by `?stage_id=`, `?status=`) |
| `POST` | `/deals` | Create a deal |
| `GET` | `/deals/{id}` | Get a deal |
| `PUT` | `/deals/{id}` | Update a deal (stage changes are recorded in history) |
| `DELETE` | `/deals/{id}` | Delete a deal |

### Leads

| Method | Path | Description |
|---|---|---|
| `GET` | `/leads` | List leads (filter by `?stage=`, `?source=`) |
| `POST` | `/leads` | Create a lead |
| `GET` | `/leads/{id}` | Get a lead |
| `PUT` | `/leads/{id}` | Update a lead |
| `DELETE` | `/leads/{id}` | Delete a lead |
| `GET` | `/leads/{id}/notes` | List notes for a lead |
| `POST` | `/leads/{id}/notes` | Add a note to a lead |

---

## Data Model

```
crm_contacts          — name, email, phone, role, is_primary, client_id (nullable)
crm_activities        — type, title, status, due_date, contact_id, deal_id, client_id
crm_pipeline_stages   — name, order position, win probability
crm_deals             — title, value, currency, stage_id, status (open/won/lost), client_id
crm_deal_stage_history — deal_id, from_stage_id, to_stage_id, changed_by, changed_at
crm_leads             — name, email, company, source, score, stage, assigned_user_id
crm_lead_notes        — lead_id, content, created_by
```

Lead stages: `new → contacted → qualified → converted / disqualified`
Lead sources: `web`, `referral`, `cold`, `event`, `import`, `other`
Activity types: `task`, `call`, `meeting`, `email`
Deal statuses: `open`, `won`, `lost`

---

## AI Assistant (MCP)

When installed in YourFinanceWORKS with the AI module enabled, the plugin registers a MCP provider that exposes three tools to the AI assistant:

- **`get_pipeline_summary`** — open deal count, total pipeline value, deals per stage
- **`get_overdue_activities`** — pending activities past their due date
- **`get_lead_summary`** — total leads and breakdown by stage

---

## Project Structure

```
crm/
├── __init__.py          # Plugin entry point — register_plugin() called by loader
├── compat.py            # Shim: resolves Base/get_db/get_current_user for both modes
├── plugin.json          # Plugin manifest (name, version, routes, DB tables)
├── requirements.txt
├── models/              # SQLAlchemy ORM models
├── schemas/             # Pydantic request/response schemas
├── routers/             # FastAPI route handlers
├── mcp/                 # AI assistant MCP provider
├── standalone/          # Standalone-mode FastAPI app, auth, and DB setup
└── ui/
    ├── index.ts         # Plugin entry — pluginRoutes + navItems (consumed by host app)
    ├── api.ts           # Typed fetch client for the CRM API
    ├── pages/           # React page components (Contacts, Activities, Pipeline, Leads)
    └── standalone/      # Self-contained React app for standalone deployment
```
