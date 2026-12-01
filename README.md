# Vivoki Cybersecurity & Compliance Skills Assessment Sandbox

A full-stack workplace simulation for evaluating a junior security and compliance analyst through one cohesive incident: **Nimbus Health Analytics — INC-2041**, suspected customer data exposure. The candidate reviews evidence, classifies ten findings, maps compliance controls, selects remediation actions, prioritizes work and responds to five stakeholders. The server records the activity and scores three skills using an inspectable deterministic rubric.

> Fictional training scenario. It contains no real patient or customer data. This is an assessment simulation, not legal advice or a production incident-response platform.

## Features

- Evidence vault with eight JSON / CSV / text artifacts and evidence-open audit events.
- Ten findings with candidate-side classification, severity, evidence linkage, controls and action decisions.
- Priority queue, decision history and server-side ground truth hidden until submission.
- Staged stakeholder inbox with five audiences, draft / send tracking and per-message rule scoring.
- Assessment summary with weighted scores, criterion breakdown, feedback, finding comparison and print-to-PDF.
- Attempt-token protection, input validation, append-only action events and idempotent submission.
- SQLite default, PostgreSQL-compatible `DATABASE_URL`, Docker Compose and Nginx reverse proxy.
- Optional Anthropic reviewer behind `ANTHROPIC_API_KEY`; disabled by default.

## Screenshots

Screenshots can be captured from the running workspace and summary pages; the interface is designed around the incident console, evidence viewer, triage panel and assessment report.

## Architecture

```mermaid
flowchart TD
  Candidate[Candidate browser] --> Nginx[Nginx :80]
  Nginx --> Next[Next.js 14 App Router :3000]
  Nginx --> API[FastAPI :8000 /api/v1]
  Next --> API
  API --> Auth[Attempt token validation]
  API --> Scenario[Scenario JSON / ground truth]
  API --> Scoring[Deterministic scoring engine]
  API --> DB[(SQLAlchemy / SQLite or PostgreSQL)]
  Scoring --> Rules[Three skill modules]
  Scoring -. optional .-> AI[AIReviewer interface]
  DB --> Volume[(Persistent data volume)]
```

## Quick start — Docker (recommended)

Requirements: Docker Engine and Docker Compose v2.

```bash
cp .env.example .env
# Edit .env if you want PostgreSQL or the optional AI reviewer.
docker compose up -d --build
```

Open [http://localhost](http://localhost). The API health check is [http://localhost/health](http://localhost/health). The backend API is intentionally not published as a host port in Compose; for interactive API docs during local development, run the backend outside Docker and open `http://localhost:8000/docs`.

## Local development without Docker

Terminal 1 — backend:

```bash
cd backend
python3.11 -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt
mkdir -p data
uvicorn app.main:app --reload --port 8000
```

Terminal 2 — frontend:

```bash
cd frontend
npm install
# Next.js proxies API requests through Nginx in Docker. For local dev, set:
# Windows PowerShell: $env:NEXT_PUBLIC_API_URL="http://localhost:8000/api/v1"
# macOS/Linux: export NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
npm run dev
```

Open `http://localhost:3000`. Set backend `CORS_ORIGINS=http://localhost:3000` when running locally. The application creates database tables on startup (`Base.metadata.create_all`); Alembic migrations are not included in this initial implementation. `python backend/seed.py` initializes tables and adds a demo user; actual assessment attempts are created through the landing page.

## Environment variables

| Variable | Default | Purpose |
|---|---|---|
| `DATABASE_URL` | `sqlite:///./data/vivoki.db` | SQLAlchemy database URL; use `postgresql+psycopg://...` for PostgreSQL (install psycopg driver when switching) |
| `CORS_ORIGINS` | `http://localhost:3000` | Comma-separated allowed origins |
| `ANTHROPIC_API_KEY` | empty | Enables optional communication reviewer; leave empty for deterministic-only scoring |
| `LOG_LEVEL` | `INFO` | Backend logging level |
| `NEXT_PUBLIC_API_URL` | `/api/v1` in Compose | Frontend API base URL |

## Tests

```bash
cd backend
python -m pytest -q
```

The tests cover high-scoring reference triage, the false-positive trap, harmful-action and premature-notification penalties, empty replies, AI-disabled operation, API attempt-token protection, ground-truth hiding, evidence validation, submitted-attempt locking and idempotent submission.

## Scoring at a glance

| Skill | Weight | Main criteria |
|---|---:|---|
| Evidence Analysis & Risk Triage | 35% | Evidence coverage 20, classification 30, severity 25, priority 15, evidence linkage 10 |
| Compliance Judgment & Remediation | 35% | Control mapping 35, action selection 40, regulatory judgment 15, proportionality 10 |
| Stakeholder Communication | 30% | Five audience-specific rule checklists, 20 points per sent reply |

Overall = `0.35 × Skill 1 + 0.35 × Skill 2 + 0.30 × Skill 3`. Bands: Exemplary ≥85, Proficient ≥70, Developing ≥50, Needs Improvement <50. See [docs/SCORING.md](docs/SCORING.md) for the complete implementation rubric.

## Project structure

```text
vivoki-cyber-sandbox/
├── backend/app/{api/v1,models,schemas,services,scoring,scenario,tests}/
├── backend/{requirements.txt,Dockerfile,seed.py}
├── frontend/src/{app,components,lib,store,types}/
├── nginx/default.conf
├── docs/{ARCHITECTURE.md,DATABASE.md,SCORING.md,DEPLOYMENT_AWS.md}
├── .github/workflows/ci.yml
├── docker-compose.yml
├── .env.example
├── Makefile
└── README.md
```

## Design decisions and trade-offs

1. The incident scenario and candidate-safe catalogs are JSON; answer keys are a separate server-only Python mapping. The `/scenario` response never includes true classifications, correct severity, expected controls or scoring weights.
2. An attempt token is returned once at creation and sent as `X-Attempt-Token` on all attempt-scoped routes. This is intentionally lightweight candidate access, not enterprise identity management.
3. Evidence viewing is recorded through a dedicated endpoint. The initial UI records a view when the artifact is opened; time-on-file is a basic client-reported duration and should be strengthened with a visibility-aware timer for high-stakes use.
4. The communication rubric uses named phrase groups and audience-specific forbidden phrase checks. It is explainable and testable, but does not replace expert human review of nuanced writing.
5. The optional AI component is isolated behind `AIReviewer`. Rule checks remain mandatory and the AI contribution is capped; the default deployment uses no API key.
6. SQLAlchemy `create_all` is used for rapid initial setup. Production schema evolution should move to Alembic migrations before repeated releases.
7. The interface is desktop-first but responsive. CSV is rendered as a table; other evidence is rendered in a readable text/JSON viewer.

## Limitations / production hardening

- No full user authentication, rate limiting, CSRF layer or email delivery; attempt tokens are bearer credentials.
- No websocket push; message unlocks refresh after relevant actions and on inbox load.
- Browser autosave is explicit for triage and draft replies rather than keystroke-level debounce in this baseline.
- Evidence duration is client-reported and should not be treated as tamper-proof telemetry.
- The rule-based communication matching is intentionally transparent but cannot fully assess meaning, tone or factual nuance.
- For production: add HTTPS, secure headers, backups/restore tests, Alembic, managed PostgreSQL, secret management, monitoring, rate limiting and security review.

## Five-minute demo script

1. Start from the landing page; register as `Demo Candidate` and begin the incident.
2. Open `s3_bucket_policy.json`; point out the wildcard principal and public `GetObject` permission. Open the access logs and identify repeated successful downloads from `203.0.113.0/24`, while noting the uptime-monitor IP is benign.
3. Open `iam_users.csv` and the vendor contract. Show that evidence review unlocks the auditor, IT Operations and Legal / DPO messages.
4. In triage, classify F1 as critical, attach the bucket policy and logs, map storage/access controls, and choose preserve evidence before blocking public access. Save the decision and show the audit activity.
5. Reorder the priority queue with F1/F2 first. Open the CISO and CEO messages and demonstrate audience-appropriate drafts.
6. Submit the attempt. Review weighted skill scores, criterion-level rule explanations, answer comparison and print-friendly output.

## Likely interview questions

**Why Next.js and FastAPI?** Next.js provides a typed, component-based App Router interface; FastAPI gives a concise, validated Python API and keeps the scoring engine in the same language as the rubric logic.

**How do you prevent answer leakage?** The public scenario contains candidate-facing evidence and descriptions only. Correct classifications, severity and control mappings live in a backend-only Python mapping and are joined into results only after submission.

**Why an attempt token?** It gives each attempt an independent bearer credential without requiring a full identity provider for a sandbox assessment. A production product should use proper authentication and authorization.

**How is the overall score calculated?** Each skill is scored out of 100 and combined using 35%, 35% and 30% weights respectively.

**How do you discourage harmful remediation?** The action rubric rewards acceptable controls, deducts for harmful actions, and considers whether evidence preservation precedes containment. Proportionality also penalizes broad disruptive actions and under-response.

**Why not let an LLM decide the score?** Deterministic scoring is reproducible, explainable and testable. The optional AI reviewer can only add a bounded contribution to communication scoring and never replaces the rule checklist.

**What would you improve before production?** Add Alembic migrations, stronger auth, server-measured evidence timing, autosave debounce, push notifications, PostgreSQL, HTTPS, observability and security testing.
