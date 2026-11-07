# EcoVision AI — Part 2: System Architecture, Data Flow and Database Design

Diagrams are written in Mermaid (renders on GitHub, in VS Code with a Mermaid extension, or at mermaid.live).
They describe the code as implemented in `backend/`, `frontend/` and `ml/`.

## 8. System Architecture

```mermaid
flowchart TB
  subgraph Client["Browser (desktop / mobile)"]
    UI["React + TypeScript SPA<br/>User app /dashboard/* · Admin console /admin/*"]
    CAM["Camera (getUserMedia)"]
  end
  subgraph Server["Flask backend (backend/app)"]
    MW["ProxyFix · CORS · JWT auth · role check (admin_required)<br/>Flask-Limiter rate limits · error handler → audit log"]
    R["REST blueprints (app/routes/*.py, auto-registered)"]
    S["Services (app/services/*): prediction, OOD, settings, analytics,<br/>health checks, OSM/Google places, notifications, rewards, impact"]
    AI["AI inference: MobileNetV2 CNN (Keras .h5)<br/>3-view TTA + calibrated thresholds + Mahalanobis OOD"]
  end
  DB[("MySQL / MariaDB (prod) · SQLite (dev)<br/>32 tables · Alembic migrations")]
  FS[("uploads/ (images) · ml/saved_models/ · ml/datasets/curated/")]
  EXT["OpenStreetMap Overpass · Nominatim · (optional) Google Places · GeoJS · Web Push services"]
  ML["Offline ML pipeline (ml/): training · evaluation · calibration · OOD fit"]
  UI -- "HTTPS JSON /api/*" --> MW --> R --> S
  CAM --> UI
  S --> AI
  S <--> DB
  S <--> FS
  S <--> EXT
  ML -- "writes model + _eval/_calibration/_ood files" --> FS
  S -- "imports evaluation runs" --> DB
```

**Responsibilities (separation of concerns)**

| Concern | Where |
|---|---|
| Presentation | `frontend/src/pages`, `frontend/src/components` (user app green theme, admin console) |
| Authentication | `app/routes/auth.py` (bcrypt password hash, JWT access token, 24 h expiry) |
| Authorization | `@jwt_required` on every user route, `app/utils/admin_auth.admin_required` on every admin route; queries always filter by the caller's `user_id` |
| Request handling | `app/routes/*.py` (one blueprint per feature) |
| Business logic | `app/services/*.py` |
| AI inference | `app/services/prediction_service.py`, `ood_service.py`, `settings_service.py` |
| Persistence | SQLAlchemy models `app/models/*.py`, Alembic `backend/migrations` |
| Logging / monitoring | `activity_logs` (user + admin actions, system errors), `/api/admin/health`, `/api/admin/logs-manage` |

## 9. Data Flow Diagrams

**Level 0 (context)**

```mermaid
flowchart LR
  U((User)) -- "photos, corrections, weights, location" --> E[EcoVision AI]
  E -- "material, confidence, guidance, nearby places, impact" --> U
  A((Administrator)) -- "reviews, settings, content, model activation" --> E
  E -- "analytics, health, reports (CSV/PDF)" --> A
  E <-- "places, geocoding" --> O[(OpenStreetMap / Google)]
```

**Level 1 — waste classification (the core flow)**

```mermaid
flowchart LR
  A["1 Upload / capture image"] --> B["2 Validate<br/>extension · real JPEG/PNG/WebP bytes · ≥32 px · size limit"]
  B -- invalid --> X["400 + file deleted"]
  B --> C["3 Pre-process<br/>RGB · 224×224 · 3 views (full, mirror, centre crop)"]
  C --> D["4 CNN inference<br/>softmax averaged over views"]
  D --> E["5 Decide<br/>top ≥ conf threshold AND margin ≥ margin threshold AND not OOD"]
  E -- confident --> F["6 Category + recyclability + disposal tip"]
  E -- uncertain / unfamiliar --> G["6' 'Not sure' + material picker"]
  F --> H[("7 predictions table<br/>+ points, badges, fingerprint")]
  G --> H
  G --> I["User correction → prediction_feedback (new)"]
  I --> J["Admin approve / reject + note → user notified"]
  J --> K["Approved → ml/datasets/curated/<class>/ (manual retraining later)"]
```

## 10. ER Diagram (core entities)

32 tables exist; the diagram shows the entities named in the project brief (community/reward tables omitted for clarity).

```mermaid
erDiagram
  USERS ||--|| USER_PROFILES : has
  USERS ||--|| USER_PREFERENCES : has
  USERS ||--o{ PREDICTIONS : makes
  USERS ||--o{ ENVIRONMENTAL_RECORDS : logs
  USERS ||--o{ ACTIVITY_LOGS : "audit trail"
  USERS ||--o{ NOTIFICATIONS : receives
  PREDICTIONS ||--o| PREDICTION_FEEDBACK : "corrected by"
  USERS ||--o{ PREDICTION_FEEDBACK : submits
  USERS ||--o{ PREDICTION_FEEDBACK : reviews
  WASTE_CATEGORIES ||--o{ RECYCLING_GUIDES : describes
  RECYCLING_CENTRES ||--o{ CENTRE_MATERIALS : accepts
  USERS ||--o{ SAVED_CENTRES : saves
  RECYCLING_CENTRES ||--o{ SAVED_CENTRES : "saved in"
  MODEL_VERSIONS ||--o{ MODEL_EVALUATIONS : "evaluated by"
  USERS ||--o{ APP_SETTINGS : "last updated"
  USERS { int id PK; string email UK; string password_hash; string role "user|admin"; bool is_active; datetime created_at }
  PREDICTIONS { int id PK; int user_id FK; string image_filename; string predicted_category; float confidence; json top_predictions; bool is_confident; string source "upload|camera"; float weight_kg; datetime created_at }
  PREDICTION_FEEDBACK { int id PK; int prediction_id FK,UK; int user_id FK; string correct_category; string status "new|approved|rejected"; string review_note; int reviewed_by FK; datetime reviewed_at; bool in_dataset }
  ENVIRONMENTAL_RECORDS { int id PK; int user_id FK; string category; float weight_kg; datetime recorded_at }
  RECYCLING_CENTRES { int id PK; string name; float latitude; float longitude; bool is_verified; string data_source }
  MODEL_VERSIONS { int id PK; string version; float accuracy; string dataset_name; int dataset_size; bool is_active; string model_path }
  MODEL_EVALUATIONS { int id PK; int model_version_id FK; datetime evaluated_at; int test_size; float accuracy; float macro_precision; float macro_recall; float macro_f1; json report }
  APP_SETTINGS { string key PK; string value; int updated_by FK; datetime updated_at }
  ACTIVITY_LOGS { int id PK; int user_id FK; string action; string resource_type; int resource_id; json details; datetime created_at }
```

## 11. Database Design

* **Engine:** MySQL 8 / MariaDB 10.11 via PyMySQL in production; SQLite for development and automated tests.
* **Migrations:** Flask-Migrate (Alembic), 6 revisions in `backend/migrations/versions`, latest `3ffdcd96eeeb`.
  Every revision was run **upgrade → downgrade → upgrade on both SQLite and MariaDB 10.11** without errors
  (MySQL-specific care: it reuses an index for a foreign key, so that index is kept on downgrade and
  re-creation is skipped when it already exists).
* **Keys and constraints:** integer surrogate primary keys; foreign keys on every ownership relation (table
  above); unique constraints on `users.email`, `prediction_feedback.prediction_id` (one correction per
  prediction), `model_evaluations(model_version_id, evaluated_at)` (one row per evaluation run),
  `push_subscriptions.endpoint`; `NOT NULL` on required fields; server default `false` for `in_dataset`.
* **Indexes:** `predictions.user_id` and `predictions.created_at` (history, dashboards, analytics),
  `prediction_feedback.status` (review queue), `notifications.user_id`, `activity_logs.created_at`, etc.
  (20 explicit indexes declared in the models, plus foreign-key indexes).
* **Roles:** a `role` column on `users` (`user` / `admin`) — two fixed roles do not need a separate roles table;
  enforcement is in the API layer (`admin_required`), never in the browser.
* **Privacy:** passwords are bcrypt hashes; API responses never include `password_hash`; users can delete their
  account (`DELETE /api/auth/account`), which removes every dependent row and their uploaded images
  (`services/account_deletion.py`, works with enforced foreign keys).
* **Evaluation data:** `model_evaluations` stores each evaluation run (accuracy, macro P/R/F1 and the full report
  with confusion matrix) imported from the ML pipeline's output, so metrics are never typed in by hand.

### Main tables

| Table | Purpose |
|---|---|
| users, user_profiles, user_preferences | Accounts, profile (name, phone, city), notification and privacy preferences |
| predictions | Every classification: image, category, confidence, top-3 candidates, confident flag, source |
| prediction_feedback | User corrections and their admin review (status, note, reviewer, curated-dataset flag) |
| environmental_records, impact_goals | Weights the user logged as actually recycled; monthly goal |
| waste_categories, recycling_guides | 11 categories with disposal guidance, examples, common mistakes, region notes |
| recycling_centres, centre_materials, saved_centres | Admin-verified centres and user suggestions (hidden until verified) |
| model_versions, model_evaluations | Model registry (active version) and recorded evaluation runs |
| app_settings | Admin-configurable thresholds and upload limit |
| activity_logs | Audit trail of user/admin actions and captured system errors |
| notifications, push_subscriptions | In-app inbox (user + admin) and Web Push devices |
| points_ledger, user_badges, challenge_completions, quiz_* , community_* | Rewards, quiz and community features |
