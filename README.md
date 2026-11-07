# EcoVision AI – Smart Waste Detection & Recycling Guidance

A full-stack AI web application for waste classification, recycling guidance, and recycling centre discovery.

**Academic Project** – Master's in Information Technology

---

## Technology Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, TypeScript, Tailwind CSS, Vite |
| Backend | Python 3.11, Flask, SQLAlchemy, JWT |
| AI/ML | TensorFlow, Keras, MobileNetV2, OpenCV |
| Database | MySQL (dev) / SQLite (testing) |
| Maps | Leaflet.js, OpenStreetMap |
| Reports | ReportLab (PDF), Python csv |

---

## Project Structure

```
ecovision-ai/
├── frontend/          # React + TypeScript application
├── backend/           # Flask REST API
│   ├── app/
│   │   ├── routes/    # API endpoints
│   │   ├── models/    # SQLAlchemy models
│   │   ├── services/  # Business logic (CNN prediction)
│   │   └── utils/     # Helpers and validators
│   └── database/      # Seed data
├── ml/                # CNN model training pipeline
│   ├── preprocessing/ # Data loading and augmentation
│   ├── training/      # Model architecture and training
│   └── evaluation/    # Model evaluation
├── tests/             # Automated tests
└── uploads/           # User-uploaded images (gitignored)
```

---

## Setup Instructions

### Prerequisites
- Python 3.11+
- Node.js 18+
- MySQL 8.0+ (or use SQLite for development/testing)

### 1. Clone and configure environment

```bash
cd backend
cp ../.env.example .env
# Edit .env with your database credentials and secret keys
```

### 2. Install backend dependencies

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Set up the database

```bash
# MySQL / MariaDB
mysql -u root -p -e "CREATE DATABASE ecovision_db CHARACTER SET utf8mb4;"

cd backend
flask db upgrade              # applies every migration in backend/migrations/versions
python database/seed_data.py  # categories, recycling guides, quiz questions, admin user
```

**Login:** one page at `/login` for every account; the server returns the role and the app opens `/dashboard` (user) or `/admin/dashboard` (admin). Fresh installs seed `admin@ecovision.ai` with password `Admin@123` — change it immediately. Demo accounts `user@ecovision.ai` and `admin@ecovision.ai` have passwords provisioned separately (not stored in this repo).

After changing a model: `flask db migrate -m "describe change"` then `flask db upgrade`.
Migrations were verified on MariaDB 10.11 and SQLite (upgrade → downgrade → upgrade).

### 4. Train the AI model

```bash
# Download TrashNet dataset (see ml/README_DATASET.md for instructions)
# Then run training:
python -m ml.training.train --dataset ml/datasets/trashnet --epochs 20
```

The model will be saved to `ml/saved_models/waste_classifier.h5`. Without the trained model, the prediction endpoint will return an error message rather than fake results.

### 5. Start the backend

```bash
cd backend
flask run
# API available at http://localhost:5000
```

### 6. Install and start the frontend

```bash
cd frontend
npm install
npm run dev
# App available at http://localhost:5173
```

---

## API Documentation

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/auth/register | Register new user |
| POST | /api/auth/login | Login and get JWT |
| GET | /api/auth/profile | Get current user profile |
| PUT | /api/auth/profile | Update profile |
| POST | /api/auth/change-password | Change password |

### Waste Prediction
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/predict/image | Classify uploaded waste image |
| POST | /api/predict/frame | Classify camera frame |
| GET | /api/predict/ | List user's predictions |
| DELETE | /api/predict/{id} | Delete prediction |

### Recycling Centres
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/centres/ | List centres (filterable by city/material) |
| GET | /api/centres/nearby | Find centres by lat/lon |
| GET | /api/centres/{id} | Get centre details |
| POST | /api/centres/favourites | Save centre to favourites |

### Admin (requires admin role)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/admin/dashboard | Admin statistics |
| GET/PUT/DELETE | /api/admin/users/{id} | Manage users |
| POST/PUT/DELETE | /api/admin/centres/{id} | Manage recycling centres |

---

## Optional Services

Email and SMS delivery were removed from the UI at the client's request (in-app + browser push only).

| Feature | Setting (backend `.env`) | Without it |
|---|---|---|
| Google Places results on the map (ratings, more shops) | `GOOGLE_PLACES_API_KEY` (Places API (New) enabled) | OpenStreetMap + verified EcoVision centres only |
| Browser/phone push | `VAPID_*` (auto-generated if empty) — needs HTTPS in production | — |
| Production secrets | `SECRET_KEY`, `JWT_SECRET_KEY` (**required**: the app refuses to start in production with the defaults) | — |
| Daily reminder notifications | cron: `0 18 * * * cd backend && flask send-daily-reminders` | Reminders appear only when the user opens the app |

Users can also **Suggest a place** (e.g. a local kabadiwala) from the map; it stays hidden until an admin
verifies it under *Admin → Recycling Centres → Pending*.

## Admin Console

`/admin` (admin role only), same green design as the user app. Primary menu: Dashboard · User Management ·
AI Predictions · AI Model Management (versions, evaluation report with precision/recall/F1 + confusion matrix,
live switching) · Waste Categories · Recycling Centres · User Corrections (approve/reject with note, curated dataset) ·
Analytics & Reports (date ranges, CSV export) · System Health (live checks, deep inference check) · Settings
(AI thresholds, upload limit). More: Notifications (admin alert inbox) · Audit Logs · Broadcast · Quiz Questions ·
Community Moderation.

## Running Tests

```bash
# Backend API, security, rate-limit and ML-metric tests (SQLite in-memory)
cd backend && python -m pytest ../tests/backend -q

# End-to-end browser tests (start backend + frontend first)
python -m playwright install --with-deps chromium
cd tests/e2e && E2E_BASE=http://localhost:5173 python -m pytest -q

# Performance measurement against a running backend -> docs/test-results/performance.json
python tests/perf/perf_check.py

# Model evaluation (accuracy, precision/recall/F1, confusion matrix, calibrated thresholds)
python -m ml.evaluation.calibrate --model ml/saved_models/waste_classifier_v3.h5 --dataset ml/datasets/merged_v3
```

Latest recorded results are in `docs/test-results/`. Full project report: `docs/README.md`.

## AI Model Notes

- **Active model:** v3.0.0 — MobileNetV2 transfer learning, 224×224 RGB, 10 classes: battery, cardboard, glass, metal,
  organic, paper, plastic, rubber, textile, trash (`ml/saved_models/waste_classifier_v3.h5`; class order from its `_metadata.json`).
- **Dataset:** `merged_v3`, 10,943 images (TrashNet + Garbage-Classification-12 + CC-BY tyres + ImageNet erasers); split 70/15/15, seed 42.
- **Evaluation (1,642 held-out images, as served with 3-view TTA):** accuracy 91.78 %, macro F1 91.8 %; per-class
  metrics and confusion matrix in `docs/03_ai_model.md` and on the admin Model page.
- **Low-confidence handling:** an answer is given only if confidence ≥ 0.65 **and** margin to the runner-up ≥ 0.35
  (calibrated so answers are ~97 % accurate, covering ~88 % of images) and the image is not flagged as an unfamiliar
  object (Mahalanobis OOD detector). Otherwise users see "Not sure" and can correct it. Admins can override the thresholds in Settings.
- **TensorFlow version:** the models are saved with Keras 3.15 — use `tensorflow-cpu==2.21.0` (pinned in requirements).
- The application never fabricates predictions; if the model cannot load, users are told explicitly.


## Important Disclaimers

1. **Recycling guidance** is general information based on common recycling practices. Always verify with your local council as requirements vary significantly by location.

2. **Environmental impact figures** are estimates using documented assumptions (see `/api/environmental/summary` response for methodology notes). They are not certified measurements.

3. **Recycling centre data** shows the source and verification date for each listing. Unverified centres are clearly labelled. Always confirm current operating hours and accepted materials before visiting.

4. **AI predictions** show confidence scores. Users are advised to upload clear, well-lit images for best results.

---

## License

This project is developed for academic purposes under the Master's in Information Technology programme.
