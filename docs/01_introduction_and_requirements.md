# EcoVision AI — An Intelligent Waste Classification and Recycling Management System Using Artificial Intelligence

M.Sc. Information Technology — Final Project Documentation (Part 1 of 4)

> Every number in these documents comes from the running system or from files produced by its own scripts
> (`ml/saved_models/*_eval.json`, `docs/test-results/*`). Where something depends on an external credential
> or service that was not available, it is stated explicitly.

## 1. Project Introduction

EcoVision AI is a full-stack web application that classifies photographs of household waste with a
convolutional neural network (CNN), tells the user how to dispose of or recycle the item, helps them find
recycling facilities and kabadiwalas (informal scrap dealers) on a map, and lets them track the impact of
what they actually recycle. A separate administrator console monitors the AI (predictions, uncertain
answers, user corrections, model evaluation), manages content and users, and reports on platform activity.

## 2. Problem Statement

Households often do not know which bin an item belongs in. Contamination (food-soiled packaging, batteries
in mixed waste, plastics in paper streams) lowers the value of recyclables and creates safety hazards
(lithium batteries cause fires in collection vehicles). Information exists but is scattered, generic and
rarely tied to the specific object in front of the user. In India, a large share of recycling runs through
informal kabadiwalas that are hard to discover online.

The problem addressed: *given a photo of an item, identify its material reliably, admit when unsure, give
correct disposal guidance, and connect the user to a nearby facility — while measuring honestly what has
really been recycled.*

## 3. Project Objectives

1. Classify waste images into 10 material classes with a transfer-learned CNN, served through a REST API.
2. Never present a guess as certain: calibrated confidence + margin thresholds and an out-of-distribution
   (unfamiliar object) detector make the system answer "Not sure" instead.
3. Provide disposal guidance per material (examples, preparation, common mistakes, region notes for India).
4. Find recycling centres, scrap dealers and e-waste points near the user (OpenStreetMap), with directions.
5. Track personal impact, keeping three facts apart: *detected*, *potentially recyclable*, *logged as recycled*.
6. Let users correct wrong predictions; let admins approve/reject corrections and build a curated dataset.
7. Give administrators user management, AI monitoring, model evaluation, analytics with CSV export,
   system health and runtime settings.
8. Secure the system: JWT authentication, role-based access, upload validation, rate limiting, audit logs.

## 4. Existing System

| Approach | Limitation |
|---|---|
| Printed/municipal segregation charts | Generic, not item-specific, no feedback |
| Generic image-search / chat apps | No disposal workflow, no local facilities, confidently wrong answers |
| City recycling websites | Rarely list informal kabadiwalas; no personal tracking |
| Manual sorting at source | Depends entirely on the user's knowledge |

## 5. Proposed System

A single web application (desktop and mobile browsers) where a user uploads or photographs an item and
receives: the material, a confidence score, alternative candidates, recyclability, disposal steps and a
link to nearby facilities. Uncertain or unfamiliar images are explicitly flagged and the user can pick the
correct material, which becomes a correction for administrators to review. Administrators see live AI
quality signals (uncertain rate, corrections, confusion matrix) rather than a single headline accuracy.

## 6. Hardware and Software Requirements

**Development / demo machine (as used):** Linux container, 2 GB RAM limit, CPU only (no GPU).
The model is trained and served on CPU; inference takes ~0.1–0.3 s per image (see Part 4).

| Item | Minimum |
|---|---|
| Server CPU | 2 cores (x86-64) |
| Server RAM | 2 GB (TensorFlow model ≈ 0.6 GB resident) |
| Disk | 2 GB + uploaded images |
| Client | Any modern browser (Chrome, Edge, Firefox, Safari); camera optional |
| Network | Internet access for map tiles, OpenStreetMap Overpass and Nominatim |

**Software:** Python 3.11, Node.js 18+, MySQL 8 / MariaDB 10.11 (production) or SQLite (development).

## 7. Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Frontend | React 18 + TypeScript, Vite, Tailwind CSS, React Router, Axios, Recharts, Lucide icons, Leaflet | UI, charts, maps |
| Backend | Python 3.11, Flask 3, Flask-SQLAlchemy, Flask-JWT-Extended, Flask-Migrate (Alembic), Flask-Limiter, Flask-Bcrypt | REST API, auth, migrations, rate limiting |
| AI / ML | TensorFlow 2.21 (CPU) + Keras 3.15, MobileNetV2 (ImageNet weights), OpenCV, NumPy, scikit-learn | Training, inference, evaluation |
| Database | MySQL / MariaDB via PyMySQL (production), SQLite (dev/tests) | Persistence |
| Maps & places | OpenStreetMap Overpass API, Nominatim geocoder, optional Google Places (New) | Facility discovery |
| Notifications | In-app, Web Push (VAPID / pywebpush) | Alerts |
| Reports | ReportLab (PDF), CSV | Exports |
| Testing | pytest, Playwright (Chromium) | Backend, E2E, security, performance |
