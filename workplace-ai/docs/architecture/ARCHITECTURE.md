# WorkplaceAI — Technical Architecture

> **Version:** 1.0 | **Last Updated:** March 2026

---

## System Overview

WorkplaceAI is a cloud-native, multi-tier application composed of:

| Tier | Technology | Responsibility |
|---|---|---|
| Presentation | NiceGUI (Python SPA) | User interface, real-time updates |
| API | FastAPI (Python) | REST API, business logic, auth |
| AI | LangChain + LangGraph | Multi-agent AI orchestration |
| Data | PostgreSQL 15 | Persistent storage |
| Cache/Queue | Redis + Celery | Async tasks, notifications |
| Auth | Keycloak | OAuth2 / OIDC identity provider |

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                          BROWSER / MOBILE                           │
│                    NiceGUI (Python SPA/SSR)                         │
│   /dashboard  /submit  /manager  /admin  /requests/:id              │
└──────────────────────────────┬──────────────────────────────────────┘
                               │ HTTPS / WebSocket
                               │
┌──────────────────────────────▼──────────────────────────────────────┐
│                         FASTAPI BACKEND                             │
│                                                                     │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │                    API Router (v1)                          │   │
│  │  /requests  /approvals  /reports  /ai  /users               │   │
│  └──────────────────────────┬──────────────────────────────────┘   │
│                             │                                       │
│  ┌──────────────────────────▼──────────────────────────────────┐   │
│  │                   Service Layer                             │   │
│  │  RequestService  ApprovalService  ReportService             │   │
│  │  NotificationService  UserService                           │   │
│  └──────────────────────────┬──────────────────────────────────┘   │
│                             │                                       │
│  ┌──────────────────────────▼──────────────────────────────────┐   │
│  │              SQLAlchemy ORM (Async)                         │   │
│  └──────────────────────────┬──────────────────────────────────┘   │
│                             │                                       │
│  ┌──────────────────────────▼──────────────────────────────────┐   │
│  │                  AI Agent Layer                             │   │
│  │         LangGraph StateGraph (Multi-Agent)                  │   │
│  │  ┌────────────┐ ┌────────────┐ ┌──────────────────────┐    │   │
│  │  │  Triage    │ │    NLP     │ │       Vision         │    │   │
│  │  │  Agent     │ │   Agent    │ │       Agent          │    │   │
│  │  │ (GPT-4o)   │ │ (GPT-4o)  │ │    (GPT-4o Vision)   │    │   │
│  │  └────────────┘ └────────────┘ └──────────────────────┘    │   │
│  └─────────────────────────────────────────────────────────────┘   │
└──────────────────────────────┬──────────────────────────────────────┘
                               │
          ┌────────────────────┼────────────────────┐
          │                    │                    │
┌─────────▼──────┐  ┌──────────▼──────┐  ┌─────────▼──────┐
│  PostgreSQL 15 │  │  Redis 7        │  │  Keycloak 23   │
│  (Primary DB)  │  │  (Cache/Queue)  │  │  (OAuth2/OIDC) │
└────────────────┘  └─────────────────┘  └────────────────┘
          │
┌─────────▼──────────────────────────────────────────────────┐
│                   External Integrations                     │
│  Active Directory/LDAP  ·  ServiceNow/Jira  ·  HR System   │
└─────────────────────────────────────────────────────────────┘
```

---

## Database Schema (ERD)

### Tables

#### `users`
| Column | Type | Constraints |
|---|---|---|
| `id` | UUID | PK |
| `keycloak_id` | VARCHAR(255) | UNIQUE, NOT NULL |
| `email` | VARCHAR(320) | UNIQUE, NOT NULL |
| `first_name` | VARCHAR(100) | NOT NULL |
| `last_name` | VARCHAR(100) | NOT NULL |
| `department` | VARCHAR(150) | |
| `job_title` | VARCHAR(150) | |
| `preferred_language` | VARCHAR(10) | DEFAULT 'en' |
| `avatar_style` | VARCHAR(50) | DEFAULT 'default' |
| `is_active` | BOOLEAN | DEFAULT TRUE |
| `created_at` | TIMESTAMPTZ | DEFAULT NOW() |
| `updated_at` | TIMESTAMPTZ | DEFAULT NOW() |

#### `requests`
| Column | Type | Constraints |
|---|---|---|
| `id` | UUID | PK |
| `reference_number` | VARCHAR(20) | UNIQUE, NOT NULL |
| `title` | VARCHAR(255) | NOT NULL |
| `description` | TEXT | NOT NULL |
| `category` | VARCHAR(50) | NOT NULL |
| `priority` | VARCHAR(20) | NOT NULL, DEFAULT 'standard' |
| `status` | VARCHAR(20) | NOT NULL, DEFAULT 'pending' |
| `form_data` | JSONB | DEFAULT '{}' |
| `attachments` | JSONB | DEFAULT '[]' |
| `ai_triage_notes` | TEXT | |
| `estimated_resolution_hours` | INTEGER | |
| `requester_id` | UUID | FK → users.id |
| `assigned_to_id` | UUID | FK → users.id |
| `created_at` | TIMESTAMPTZ | DEFAULT NOW() |
| `updated_at` | TIMESTAMPTZ | DEFAULT NOW() |
| `resolved_at` | TIMESTAMPTZ | |
| `sla_deadline` | TIMESTAMPTZ | |

#### `approvals`
| Column | Type | Constraints |
|---|---|---|
| `id` | UUID | PK |
| `request_id` | UUID | FK → requests.id |
| `approver_id` | UUID | FK → users.id |
| `decision` | VARCHAR(20) | DEFAULT 'pending' |
| `comments` | TEXT | |
| `decided_at` | TIMESTAMPTZ | |
| `escalation_deadline` | TIMESTAMPTZ | |
| `is_escalated` | BOOLEAN | DEFAULT FALSE |
| `created_at` | TIMESTAMPTZ | DEFAULT NOW() |

#### `approval_delegations`
| Column | Type | Constraints |
|---|---|---|
| `id` | UUID | PK |
| `delegator_id` | UUID | FK → users.id |
| `delegate_id` | UUID | FK → users.id |
| `valid_from` | TIMESTAMPTZ | NOT NULL |
| `valid_until` | TIMESTAMPTZ | NOT NULL |
| `is_active` | BOOLEAN | DEFAULT TRUE |
| `reason` | TEXT | |
| `created_at` | TIMESTAMPTZ | DEFAULT NOW() |

#### `request_messages`
| Column | Type | Constraints |
|---|---|---|
| `id` | UUID | PK |
| `request_id` | UUID | FK → requests.id |
| `author_id` | UUID | FK → users.id |
| `body` | TEXT | NOT NULL |
| `is_internal` | BOOLEAN | DEFAULT FALSE |
| `created_at` | TIMESTAMPTZ | DEFAULT NOW() |

#### `notifications`
| Column | Type | Constraints |
|---|---|---|
| `id` | UUID | PK |
| `recipient_id` | UUID | FK → users.id |
| `request_id` | UUID | FK → requests.id (nullable) |
| `channel` | VARCHAR(20) | DEFAULT 'in_app' |
| `subject` | VARCHAR(255) | NOT NULL |
| `body` | TEXT | NOT NULL |
| `is_read` | BOOLEAN | DEFAULT FALSE |
| `sent_at` | TIMESTAMPTZ | |
| `created_at` | TIMESTAMPTZ | DEFAULT NOW() |

---

## AI Agent Graph

```
                    ┌─────────────────┐
                    │   Entry Point   │
                    │  (route by      │
                    │   agent type)   │
                    └────────┬────────┘
           ┌─────────────────┼─────────────────┐
           │                 │                 │
    ┌──────▼──────┐  ┌───────▼──────┐  ┌──────▼──────┐
    │   Triage    │  │     NLP      │  │   Vision    │
    │   Agent     │  │    Agent     │  │   Agent     │
    │             │  │  (voice/chat)│  │  (image)    │
    │ GPT-4o      │  │  GPT-4o      │  │  GPT-4o     │
    │ JSON output │  │  JSON output │  │  JSON output│
    └──────┬──────┘  └───────┬──────┘  └──────┬──────┘
           │                 │                 │
           └─────────────────┼─────────────────┘
                             │
                         ┌───▼───┐
                         │  END  │
                         └───────┘
```

**State schema:**
```python
class AgentState(TypedDict):
    agent: Literal["triage", "nlp", "vision", "chat"]
    inputs: dict[str, Any]
    output: dict[str, Any]
```

---

## Authentication Flow

```
1. User visits WorkplaceAI frontend
2. Frontend redirects to Keycloak Authorization Endpoint
   GET /realms/workplace-ai/protocol/openid-connect/auth
   ?client_id=workplace-ai-app
   &response_type=code
   &redirect_uri=http://localhost:8080/callback
   &code_challenge=<PKCE>

3. User authenticates with Keycloak (SSO / AD)

4. Keycloak redirects back with authorization code

5. Frontend exchanges code for tokens
   POST /realms/workplace-ai/protocol/openid-connect/token

6. Frontend stores access_token (short-lived) + refresh_token

7. All API calls include:
   Authorization: Bearer <access_token>

8. FastAPI validates token against Keycloak JWKS endpoint
   GET /realms/workplace-ai/protocol/openid-connect/certs

9. Role claims extracted from token:
   realm_access.roles → [workplace_employee, workplace_manager, ...]
```

---

## SLA & Escalation Logic

```
On request creation:
  sla_deadline = NOW() + (4h if urgent else 24h)

Celery beat task (every 15 minutes):
  SELECT approvals WHERE decision = 'pending'
    AND escalation_deadline < NOW()
    AND is_escalated = FALSE

  For each:
    1. Mark is_escalated = TRUE
    2. Find next approver in hierarchy
    3. Create new Approval record for next approver
    4. Send escalation notification
    5. Log escalation event
```

---

## API Versioning

All endpoints are prefixed with `/api/v1/`. Future versions will use `/api/v2/` etc.

Breaking changes require a new version prefix. Non-breaking additions are backward-compatible within the same version.

---

## Deployment Architecture

```
Internet
    │
    ▼
[Load Balancer / Nginx]
    │
    ├── /          → Frontend (NiceGUI) :8080
    └── /api/      → Backend (FastAPI)  :8000
                        │
                        ├── PostgreSQL  :5432
                        ├── Redis       :6379
                        └── Keycloak    :8180
```

---

*Architecture Document Version: 1.0 | Last Updated: March 2026*
