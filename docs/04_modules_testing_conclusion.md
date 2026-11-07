# EcoVision AI — Part 4: Modules, Testing, Limitations and Conclusion

## 15. User Module

Sign-in: **`/login`** (User Login: email, password, Register, Forgot Password). After login → `/dashboard`; logout → `/login`.
Sidebar (only): **Dashboard · AI Waste Detection · Live Camera · Recycling Guide · Recycling Centres · My Impact ·
Prediction History · Profile & Settings · Logout** — no admin link anywhere in the user app. Rewards, Community, Education and
Common Mistakes are reached from the dashboard's "Explore more" row; notifications from the header bell; detailed analytics from My Impact.

| Feature | What it does (real behaviour) | Main API |
|---|---|---|
| Dashboard | KPIs from the user's own data (images analysed, recyclable %, logged kg, est. CO₂e, points); latest detection with image and recommendation; category doughnut; recyclable split; 8-week trend; environmental impact card; quick actions; recent predictions with thumbnail, confidence and time | `GET /api/insights/dashboard`, `/api/rewards/summary` |
| AI Waste Detection | Upload JPG/PNG/WebP (≤16 MB, admin-configurable); bytes are verified to be a real image; result shows image, category, confidence score, recyclable/special status, disposal guide, top-3 alternatives, "Wrong result?" correction; uncertain/unfamiliar images say "Not sure" | `POST /api/predict/image` |
| Live Camera | Start / Stop camera, square view with guide box, Capture & Analyze (only the guide-box region is sent); handles permission denied, no camera, unsupported browser, API/network errors. It is **capture-and-classify**, not continuous video inference (CPU server, ~0.2 s per image) | `POST /api/predict/frame` |
| Recycling Guide | 11 categories (10 AI classes + e-waste): description, examples, preparation, disposal, common mistakes, India-specific notes; search and filter; item search ("tyre", "bottle") | `GET /api/recycling/guides`, `/search` |
| Recycling Centres | Map (Leaflet + OSM tiles) opening on Mumbai; search any place in India (Nominatim); "Use my location" (GPS → coarse → approximate city from IP); filters (scrap dealers, e-waste, plastic…); radius; directions; admin-verified centres badge; suggest a missing place (hidden until an admin verifies). Shows provider status: OpenStreetMap live, Google Places "not configured" unless a key is set | `GET /api/places/nearby`, `/geocode` |
| My Impact | Three separated facts: detected by AI → potentially recyclable → **logged as recycled (kg)**; CO₂e only from logged weights × US EPA WARM v16 factors (energy/water shown as "Not available" — no verified factor); monthly chart; per-material table; monthly goal; methodology | `GET /api/environmental/impact` |
| Prediction History | Own predictions only: thumbnail, category, confidence, date/time, recyclability, disposal recommendation, correction status (pending / approved / not approved); search, category and date-range filters; sorting; pagination; detail page; CSV/PDF export; delete | `GET /api/history/` |
| Profile & Settings | Profile, avatar, password change, notification preferences, browser push, account deletion | `/api/auth/*`, `/api/rewards/preferences` |

## 16. Admin Module

Sign-in: **`/admin/login`** (Admin Console: email, password, Forgot Password; no registration). After login → `/admin/dashboard`;
logout → sign-in choice page ("You have signed out" + User Login / Admin Login). Sidebar (only): **Dashboard · User Management · AI Predictions · AI Model Management · Waste Categories ·
Recycling Centre Management · User Corrections · Analytics & Reports · System Health · Settings · Logout** — no "switch to user
app" and no user login link. Notifications: header bell; Broadcast and Community Moderation: buttons on User Management;
Quiz Questions: button on Waste Categories; Audit Logs: button on System Health and "View all" on the dashboard.

**Authentication & role separation (enforced on the server, not only hidden in the UI)**

| Rule | Implementation |
|---|---|
| Roles | `users.role` = `user` / `admin`; registration always creates `user` (a submitted `role` is ignored); admins are created only by an existing admin (User Management) or on the server |
| Separate portals | `POST /api/auth/login` with `portal=user|admin`: an admin account is refused on the user page, a user account on the admin page (403) |
| Admin APIs | every `/api/admin/*` route uses `admin_required` → 401 without a token, 403 for users |
| User-only APIs | a `before_request` guard (`utils/role_separation.py`) returns 403 to admin tokens on `/api/predict`, `/api/history`, `/api/insights`, `/api/environmental`, `/api/rewards`, `/api/community`, `/api/feedback` (except `/api/feedback/admin`) |
| Frontend routes | `/dashboard/*` → admins redirected to `/admin/dashboard`; `/admin/*` → users redirected to `/dashboard`; signed-out → the matching login page; opening a login page while signed in to the *other* portal signs that session out first (so "User Login" never shows the admin dashboard) |
| Session expiry | any 401 clears the token and sends `/admin/*` pages to `/admin/login`, others to `/login` |
| Forgot password (user) | `/forgot-password` → `POST /api/password-reset/request` (same reply whether or not the email exists, 5/hour per IP) → admin alert → admin issues a one-time temporary password from User Management (`POST /api/password-reset/admin/<id>`); no email service is configured, so no reset email is sent |
| Forgot password (admin) | no public web reset; on the server: `flask reset-admin-password <email>` |
| Brute force | login 15/min per IP + email, registration 30/hour per IP |
| Token storage | JWT (24 h) in the browser's localStorage, sent as a Bearer header. HTTP-only cookies were **not** adopted (would require CSRF protection across all forms); listed under Future Enhancements |

| Page | Real functionality |
|---|---|
| Dashboard | KPIs (users, new, active, predictions, uncertain rate, model accuracy + version), 30-day prediction vs uncertain chart, category distribution, Needs Attention (corrections, centre approvals, reports, integrations), model performance gauge, recent activity, system health summary, CSV export, quick actions |
| User Management | Search (name/email/city/phone), filter by role and status, view profile + activity summary, edit, activate/deactivate (self-protection), delete (FK-safe purge) |
| AI Predictions | All predictions with filters (category, confident/uncertain, source, user, date), image preview, delete |
| AI Model Management | Versions, architecture, dataset, classes, decision thresholds, calibration, **evaluation report: accuracy, macro P/R/F1, per-class precision/recall/F1/support, confusion matrix**, activate a version (hot-swap). No "retrain" button: retraining is an offline job (`ml/training`) because it needs hours of CPU/GPU and a validation step |
| Waste Categories | CRUD for categories and their guides |
| Recycling Centres | Pending user suggestions (verify/reject with notification), add/edit/delete centres |
| User Corrections | Tabs New / Approved / Rejected / All; image zoom; AI prediction vs user suggestion; approve or reject (note required) → user notified; approved items can be copied to `ml/datasets/curated/<class>/`; confusion summary; dataset counts. No automatic retraining |
| Analytics & Reports | Date range (custom, 7/30/90 days, 12 months), day/week/month buckets: predictions vs uncertain, user growth, recycled kg, top categories, sources, active users, impact estimate, model evaluation summary; CSV export of predictions and of the analytics series |
| System Health | Real checks: API, database round-trip, model file, model loaded, OOD detector, thresholds, Google Places, Web Push keys, upload storage, recent errors; "deep check" runs a real inference and real Overpass/Nominatim requests. Overall "OK" only when all required checks pass |
| Settings | AI confidence and margin thresholds (override or calibrated default, validated ranges), upload size limit; secrets stay in `.env` and are never shown |
| Audit Logs | User activity, admin actions, system errors (captured by the global error handler), type filter and search, pagination, entry details |

## 17. Testing Results

All results below were produced by running the tests in this environment on 2026-11-07; raw logs are in
`docs/test-results/`.

| Suite | Tool | Result |
|---|---|---|
| Backend unit/integration (auth, roles, predictions, history isolation, uploads, places, notifications, rewards, community, admin APIs, analytics, health, settings, corrections, migrations-sensitive deletion, ML metrics) | pytest | **116 passed, 0 failed** (`backend_tests.txt`) |
| End-to-end in a real browser (Chromium; desktop + 390 px phone; fake webcam feeding a real battery photo) | Playwright | **43 passed, 0 failed** (`e2e_tests.txt`) |
| Security | pytest | included above — see table below |
| Performance | `tests/perf/perf_check.py` | `performance.json` (summary below) |
| AI evaluation | `ml/evaluation/calibrate.py` | Part 3 §14 |
| Database migrations | Alembic on SQLite and MariaDB 10.11 | upgrade → downgrade → upgrade: 0 errors on both |

**Functional coverage (E2E):** registration (UI), login/logout, wrong-password message, user/admin separation (a
normal user is redirected away from /admin), image upload and classification, invalid upload rejected, camera
capture with a real frame, uncertain image → "Not sure" + correction, prediction history filters/detail/export/delete,
recycling guide search, common-mistakes search, recycling centres (location, filters, suggest a place, admin verify),
map address lookup in India, My Impact logging and goal, rewards, notifications, community, every admin page,
user management, corrections approve/reject with note, analytics range + both CSV exports, system-health deep
check, settings override/reset, phone-width layout of every page.

**Security tests (all passing):**

| Test | Expected | Result |
|---|---|---|
| Executable / HTML / PDF renamed to .jpg/.png/.webp | 400 "not a valid image", file not kept on disk | pass |
| Wrong extension, 16×16 image, over the admin size limit | 400 with reason | pass |
| Protected endpoints without a token / with a forged token | 401 / 422 | pass |
| User B reads user A's prediction, image, history | 404 / empty list | pass |
| Normal user calls admin endpoints (users, settings, health, analytics, export, corrections) | 403 | pass |
| User account on the admin sign-in page / admin account on the user sign-in page | 403 with guidance (separate portals) | pass |
| SQL-injection-shaped search/category/login input | treated as text (0 results / 401) | pass |
| 16 wrong passwords for one account from one IP | 16th → 429; other accounts and other IPs unaffected | pass |
| 31 registrations from one IP in an hour | 31st → 429 | pass |
| Production start with default secrets | refuses to start | pass |

**Performance (single CPU container, Flask dev server, SQLite; indicative, not a load test):**
| Measurement | n | Median | p95 |
|---|---|---|---|
| GET /api/insights/dashboard | 20 | 4.4 ms | 6.4 ms |
| GET /api/history/ | 20 | 4.1 ms | 4.9 ms |
| GET /api/recycling/guides | 20 | 3.2 ms | 3.5 ms |
| GET /api/admin/overview | 20 | 13.6 ms | 16.3 ms |
| GET /api/admin/analytics | 20 | 10.6 ms | 13.0 ms |
| POST /api/predict/image (end-to-end classification) | 10 | 216.5 ms | 234.8 ms |
| 5 concurrent clients × 10 dashboard requests | 50 | 22.3 ms | 31.8 ms (214.5 req/s) |
| 10 concurrent clients × 10 dashboard requests | 100 | 47.1 ms | 63.4 ms (199.8 req/s) |

Measured 2026-11-07T09:14:16+00:00. Database query time is included in each API figure (SQLite, development data).

## 18. Limitations

1. **Accuracy is ~92 %, not perfect.** Glass vs plastic and shiny metal are the weakest pairs (F1 86 %). The
   "accurate when it answers" figure (97 %) was tuned on the same split it is reported on.
2. **Unfamiliar objects:** the OOD detector rejects only about a third of unrelated objects; the rest rely on the
   confidence/margin rule.
3. **Training data is not Indian street waste.** Public datasets are mostly clean single-object photos; real
   kabadiwala scrap, multi-material items and dirty packaging are under-represented.
4. **Dataset licence:** one source (Garbage-Classification-12) states no licence — acceptable for an academic project,
   not for commercial release without clearance.
5. **Live camera is capture-and-classify**, not continuous real-time inference (CPU-only hosting).
6. **Map data depends on public OpenStreetMap servers**: they can be slow (35 s observed) or rate-limit; the app
   falls back to the last successful result. OSM coverage of Indian scrap dealers is sparse (1 place within 5 km
   of central Mumbai at the time of testing) — hence the "Suggest a place" workflow. Google Places is supported
   but untested with a real key (none available).
7. **Environmental impact uses US EPA WARM factors**; Indian-specific factors were not available; energy and water
   savings are deliberately shown as "Not available".
8. **Email and SMS notifications were removed** at the client's request; only in-app and browser push remain.
9. Performance was measured on a single development container, not a production deployment.

## 19. Future Enhancements

1. Collect approved corrections (curated dataset) into a periodic, validated retraining job with automatic
   evaluation and one-click rollback in AI Model Management.
2. Object detection (e.g. YOLO) to classify several items in one photo, and on-device inference (TensorFlow.js) for a
   continuous camera mode.
3. India-specific dataset (kabadiwala categories: copper, brass, PET grades, e-waste parts) and region-specific
   impact factors.
4. Separate calibration split and temperature scaling for better-calibrated confidence.
5. Move the JWT from localStorage to an HTTP-only, SameSite cookie with CSRF tokens; email-based password reset once an
   email service is configured.
6. Partnerships/APIs with municipal bodies and verified scrap-dealer listings; multilingual UI (Hindi, Marathi).

## 20. Conclusion

EcoVision AI delivers a working, end-to-end AI waste-management system: a 10-class MobileNetV2 classifier served
through a secured Flask API (91.8 % test accuracy; 97 % accuracy on the 88 % of images it is confident about), a
user application that turns a photo into concrete disposal action, honest impact tracking, and an administrator
console that monitors model quality with real evaluation metrics, a correction-review loop and live system health.
Every figure shown in the application and in this report is computed from stored data or produced by the project's
own scripts, and the system says "Not sure" rather than inventing an answer.

---

## Live demonstration script (≈10 minutes)

1. **Login as a user** (register a new account or use a test account) → Dashboard: explain KPIs come from the user's data.
2. **AI Waste Detection** → upload a plastic bottle photo → category, confidence, alternatives, disposal guide.
3. Upload an unrelated photo (e.g. a mug) → "Not sure" → pick the material → correction saved.
4. **Live Camera** → Start → hold an item in the guide box → Capture & Analyze → Stop.
5. **Recycling Centres** → "Use my location" or search "Bhayandar East" → filters → directions → Suggest a place.
6. **My Impact** → log 0.5 kg of plastic → see detected vs recyclable vs logged and the CO₂e estimate + methodology.
7. **Prediction History** → filter by category/date → open detail → correction status.
8. **Login as admin** (`admin@ecovision.ai`) → Admin Dashboard KPIs, Needs Attention.
9. **User Corrections** → reject the correction from step 3 with a note → (switch to user) notification shows the decision.
10. **AI Model Management** → evaluation report: per-class precision/recall/F1 and confusion matrix; explain glass↔plastic.
11. **Analytics & Reports** → 30 days → export CSV. **System Health** → Run deep check (real inference + map APIs).
12. **Settings** → show thresholds (calibrated) → explain trade-off; reset.
