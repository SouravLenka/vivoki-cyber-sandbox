# Database schema

Tables are created at application startup with SQLAlchemy `Base.metadata.create_all`. This is acceptable for the initial sandbox; use Alembic before production schema changes.

| Table | Purpose | Important columns |
|---|---|---|
| `users` | Candidate identity | id, name, email, created_at |
| `assessment_attempts` | One assessment run | id, user_id, scenario_id, status, started_at, submitted_at, time_spent_seconds, attempt_token |
| `evidence_views` | Evidence open telemetry | id, attempt_id, file_id, opened_at, duration_seconds |
| `triage_decisions` | Latest saved finding decision | id, attempt_id, finding_id, classification, severity, evidence_refs, controls, actions, notes, updated_at |
| `priority_rankings` | Candidate urgency order | id, attempt_id, ranking, updated_at |
| `messages` | Inbox unlock/read state | id, attempt_id, message_key, unlocked_at, read_at |
| `message_replies` | Draft and sent responses | id, attempt_id, message_key, subject, body, status, sent_at, edit_count |
| `action_log` | Append-only user event trail | id, attempt_id, event_type, payload, created_at |
| `skill_scores` | Persisted per-skill score and rules | id, attempt_id, skill_key, score, max_score, breakdown, feedback |
| `assessment_results` | Final aggregate and feedback | id, attempt_id, overall_score, band, strengths, weaknesses, recommendations, ai_assisted, created_at |

## ER diagram

```mermaid
erDiagram
  USERS ||--o{ ASSESSMENT_ATTEMPTS : owns
  ASSESSMENT_ATTEMPTS ||--o{ EVIDENCE_VIEWS : opens
  ASSESSMENT_ATTEMPTS ||--o{ TRIAGE_DECISIONS : records
  ASSESSMENT_ATTEMPTS ||--o| PRIORITY_RANKINGS : ranks
  ASSESSMENT_ATTEMPTS ||--o{ MESSAGES : receives
  ASSESSMENT_ATTEMPTS ||--o{ MESSAGE_REPLIES : drafts
  ASSESSMENT_ATTEMPTS ||--o{ ACTION_LOG : audits
  ASSESSMENT_ATTEMPTS ||--o{ SKILL_SCORES : scores
  ASSESSMENT_ATTEMPTS ||--o| ASSESSMENT_RESULTS : summarizes
  USERS { int id PK string name string email }
  ASSESSMENT_ATTEMPTS { int id PK int user_id FK string status string attempt_token }
  EVIDENCE_VIEWS { int id PK int attempt_id FK string file_id }
  TRIAGE_DECISIONS { int id PK int attempt_id FK string finding_id string classification string severity }
  PRIORITY_RANKINGS { int id PK int attempt_id FK }
  MESSAGES { int id PK int attempt_id FK string message_key }
  MESSAGE_REPLIES { int id PK int attempt_id FK string message_key string status }
  ACTION_LOG { int id PK int attempt_id FK string event_type }
  SKILL_SCORES { int id PK int attempt_id FK string skill_key float score }
  ASSESSMENT_RESULTS { int id PK int attempt_id FK float overall_score string band }
```

Attempt foreign keys are indexed. Uniqueness constraints prevent duplicate attempt/finding decisions, message keys, replies, rankings and final results. JSON-like arrays are stored as serialized JSON text for portability across SQLite and PostgreSQL.
