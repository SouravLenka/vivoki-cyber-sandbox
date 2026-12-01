# Architecture

The browser is served by Next.js and communicates with the versioned FastAPI API through Nginx. FastAPI validates attempt tokens, reads the scenario JSON, persists candidate activity using SQLAlchemy and calls isolated scoring modules at submission.

```mermaid
flowchart LR
 Browser --> Nginx
 Nginx --> Web[Next.js]
 Nginx --> API[FastAPI]
 Web --> API
 API --> Models[SQLAlchemy models]
 Models --> DB[(SQLite / PostgreSQL)]
 API --> Scenario[Candidate-safe scenario JSON]
 API --> Scoring[Scoring engine]
 Scoring --> Triage[Evidence & triage]
 Scoring --> Compliance[Compliance & remediation]
 Scoring --> Comms[Stakeholder communication]
 Scoring -. optional .-> Reviewer[Anthropic AIReviewer]
```

## Trust boundaries

- Client-facing scenario payloads never contain scoring truth.
- Attempt-scoped routes require `X-Attempt-Token`.
- The submit endpoint is idempotent and changes attempt state to submitted before returning results.
- Submitted attempts reject subsequent writes.
- The action log is append-only at the application layer.
