# WorkplaceAI — Workplace Access & Resource Request Management System

> **Version:** 1.0.0 | **Stack:** NiceGUI · FastAPI · LangChain · LangGraph · PostgreSQL · OAuth2 (Keycloak)

---

## Table of Contents

1. [Overview](#overview)
2. [Architecture](#architecture)
3. [Tech Stack](#tech-stack)
4. [Project Structure](#project-structure)
5. [Getting Started](#getting-started)
6. [Environment Variables](#environment-variables)
7. [Running the Application](#running-the-application)
8. [API Documentation](#api-documentation)
9. [AI Agent Architecture](#ai-agent-architecture)
10. [Authentication & Authorization](#authentication--authorization)
11. [Database Schema](#database-schema)
12. [Contributing](#contributing)

---

## Overview

**WorkplaceAI** is an enterprise-grade Workplace Access & Resource Request Management System that enables employees to submit, track, and manage workplace requests through an intelligent, AI-powered interface. The system features:

- 🤖 **AI Assistant** with voice support, multilingual capabilities, and smart image recognition
- 📋 **Guided request forms** for 5 request categories
- ✅ **Automated approval workflows** with escalation and delegation
- 📊 **Admin analytics dashboard** with SLA tracking
- 🔐 **Enterprise SSO** via Keycloak (OAuth2 / OIDC)
- 🌍 **Multilingual support** (EN, ES, FR, DE, ZH)

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        CLIENT LAYER                         │
│              NiceGUI (Python-based SPA/SSR)                 │
└──────────────────────────┬──────────────────────────────────┘
                           │ HTTP / WebSocket
┌──────────────────────────▼──────────────────────────────────┐
│                       API GATEWAY                           │
│              FastAPI  (REST + WebSocket)                    │
│         OAuth2 Bearer Token Validation (Keycloak)           │
└────┬──────────────┬──────────────┬───────────────┬──────────┘
     │              │              │               │
┌────▼────┐  ┌──────▼──────┐ ┌────▼────┐  ┌──────▼──────┐
│ Request │  │  Approval   │ │  User   │  │  Reporting  │
│ Service │  │   Service   │ │ Service │  │   Service   │
└────┬────┘  └──────┬──────┘ └────┬────┘  └──────┬──────┘
     │              │              │               │
┌────▼──────────────▼──────────────▼───────────────▼──────────┐
│                    PostgreSQL (via SQLAlchemy)               │
└─────────────────────────────────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                     AI AGENT LAYER                          │
│         LangChain + LangGraph (Multi-Agent Graph)           │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────────────┐ │
│  │ Triage Agent │ │  NLP Agent   │ │ Image Recognition    │ │
│  │              │ │ (Voice/Text) │ │ Agent (Vision LLM)   │ │
│  └──────────────┘ └──────────────┘ └──────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend UI | [NiceGUI](https://nicegui.io/) 1.4+ |
| Backend API | [FastAPI](https://fastapi.tiangolo.com/) 0.110+ |
| AI Orchestration | [LangChain](https://python.langchain.com/) + [LangGraph](https://langchain-ai.github.io/langgraph/) |
| Database | [PostgreSQL](https://www.postgresql.org/) 15+ via [SQLAlchemy](https://www.sqlalchemy.org/) 2.0 + [Alembic](https://alembic.sqlalchemy.org/) |
| Authentication | [Keycloak](https://www.keycloak.org/) (OAuth2 / OIDC) |
| Task Queue | [Celery](https://docs.celeryq.dev/) + Redis |
| Containerization | Docker + Docker Compose |
| Testing | Pytest + HTTPX |

---

## Project Structure

```
workplace-ai/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── v1/
│   │   │       └── routes/
│   │   │           ├── requests.py       # Request CRUD endpoints
│   │   │           ├── approvals.py      # Approval workflow endpoints
│   │   │           ├── users.py          # User profile endpoints
│   │   │           ├── reports.py        # Analytics & reporting
│   │   │           └── ai.py             # AI assistant endpoints
│   │   ├── agents/
│   │   │   ├── graph.py                  # LangGraph agent graph definition
│   │   │   ├── triage_agent.py           # Request triage & prioritization
│   │   │   ├── nlp_agent.py              # Voice/text NLP processing
│   │   │   └── vision_agent.py           # Image recognition agent
│   │   ├── core/
│   │   │   ├── config.py                 # App settings (pydantic-settings)
│   │   │   ├── security.py               # JWT / OAuth2 token validation
│   │   │   └── logging.py                # Structured logging setup
│   │   ├── db/
│   │   │   ├── base.py                   # SQLAlchemy declarative base
│   │   │   ├── session.py                # Async DB session factory
│   │   │   ├── models/
│   │   │   │   ├── user.py
│   │   │   │   ├── request.py
│   │   │   │   ├── approval.py
│   │   │   │   └── notification.py
│   │   │   └── migrations/               # Alembic migration scripts
│   │   ├── schemas/
│   │   │   ├── request.py                # Pydantic request/response schemas
│   │   │   ├── approval.py
│   │   │   ├── user.py
│   │   │   └── report.py
│   │   ├── services/
│   │   │   ├── request_service.py
│   │   │   ├── approval_service.py
│   │   │   ├── notification_service.py
│   │   │   └── report_service.py
│   │   ├── utils/
│   │   │   ├── pagination.py
│   │   │   └── i18n.py                   # Internationalisation helpers
│   │   └── main.py                       # FastAPI app entry point
│   ├── tests/
│   ├── alembic.ini
│   ├── pyproject.toml
│   └── Dockerfile
├── frontend/
│   ├── pages/
│   │   ├── dashboard.py                  # Employee dashboard
│   │   ├── submit_request.py             # Request submission wizard
│   │   ├── request_detail.py             # Request detail & messaging
│   │   ├── manager_dashboard.py          # Manager approval queue
│   │   ├── admin_dashboard.py            # Admin analytics & config
│   │   └── login.py                      # OAuth2 login redirect
│   ├── components/
│   │   ├── navbar.py
│   │   ├── request_card.py
│   │   ├── status_badge.py
│   │   ├── ai_avatar.py                  # AI avatar widget
│   │   └── notification_bell.py
│   ├── assets/
│   │   └── styles.css
│   ├── main.py                           # NiceGUI app entry point
│   └── Dockerfile
├── infra/
│   ├── docker-compose.yml
│   ├── docker-compose.override.yml       # Local dev overrides
│   ├── keycloak/
│   │   └── realm-export.json             # Keycloak realm config
│   └── postgres/
│       └── init.sql
├── docs/
│   ├── architecture/
│   │   └── ARCHITECTURE.md
│   ├── figma/
│   │   └── DESIGN_SPEC.md
│   └── ppt/
│       └── PRESENTATION_OUTLINE.md
├── .env.example
├── .gitignore
├── pyproject.toml                        # Root tooling config
└── README.md
```

---

## Getting Started

### Prerequisites

- Python 3.11+
- Docker & Docker Compose
- PostgreSQL 15+ (or use Docker)
- Keycloak 23+ (or use Docker)

### Quick Start (Docker)

```bash
# 1. Clone the repository
git clone https://github.com/your-org/workplace-ai.git
cd workplace-ai

# 2. Copy environment template
cp .env.example .env
# Edit .env with your values

# 3. Start all services
docker compose -f infra/docker-compose.yml up --build

# 4. Access the application
#    Frontend:  http://localhost:8080
#    API Docs:  http://localhost:8000/docs
#    Keycloak:  http://localhost:8180
```

---

## Environment Variables

See [`.env.example`](.env.example) for the full list. Key variables:

| Variable | Description |
|---|---|
| `DATABASE_URL` | PostgreSQL async connection string |
| `KEYCLOAK_URL` | Keycloak server base URL |
| `KEYCLOAK_REALM` | Keycloak realm name |
| `KEYCLOAK_CLIENT_ID` | OAuth2 client ID |
| `OPENAI_API_KEY` | LLM provider API key |
| `REDIS_URL` | Redis connection string (Celery broker) |

---

## API Documentation

Once running, interactive API docs are available at:
- **Swagger UI:** `http://localhost:8000/docs`
- **ReDoc:** `http://localhost:8000/redoc`

---

## AI Agent Architecture

The AI layer uses a **LangGraph multi-agent graph** with three specialized agents:

1. **Triage Agent** — classifies incoming requests by category and urgency
2. **NLP Agent** — processes voice transcripts and natural language inputs into structured request data
3. **Vision Agent** — analyzes uploaded images to identify equipment and pre-fill form fields

See [`docs/architecture/ARCHITECTURE.md`](docs/architecture/ARCHITECTURE.md) for the full agent graph diagram.

---

## Authentication & Authorization

Authentication is handled by **Keycloak** using the **Authorization Code Flow with PKCE**. Roles are mapped to Keycloak realm roles:

| Role | Keycloak Role |
|---|---|
| Employee | `workplace_employee` |
| Manager | `workplace_manager` |
| IT/Facilities Admin | `workplace_fulfiller` |
| System Administrator | `workplace_admin` |

---

## Database Schema

See [`docs/architecture/ARCHITECTURE.md`](docs/architecture/ARCHITECTURE.md) for the full ERD.

---

*Document Version: 1.0 | Last Updated: March 2026*
