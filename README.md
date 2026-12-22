# AthletiQ — Sports Talent Assessment & Verification Platform

Flask + MongoDB platform where athletes submit fitness-test videos, computer
vision measures what the footage genuinely supports, and authorised coaches
verify every result. Nothing is auto-approved and no metric is fabricated.

**Current stage: 1 of 7** — project setup, configuration, MongoDB connection,
authentication and server-side role-based access control.

---

## Architecture

```
Browser ──► Flask (Jinja2 pages, CSRF, rate limits, security headers)
              │
              ├── Blueprints (routes only: parse request → call service → render)
              │     main · auth · athlete · evaluator · admin
              │     (Stage 3+: assessments · analysis · notifications · reports)
              │
              ├── Service layer (business rules, all MongoDB access)
              │     auth/services · athlete/services · audit/services
              │
              ├── database/  MongoClient per process, $jsonSchema validators, indexes
              │
              └── (Stage 3–4) storage/ adapters (local dev ↔ object storage)
                              analysis/ worker (OpenCV + MediaPipe) via job queue
                                         │
MongoDB Atlas ◄──────────────────────────┘
  users · athletes · assessments · analysis_jobs · verification_logs · notifications · audit_logs
```

**Security model (Stage 1)**

| Concern | Implementation |
|---|---|
| Passwords | Werkzeug scrypt hashes; policy: ≥10 chars, upper + lower + digit, must not contain your name/email |
| Roles | `athlete`, `evaluator`, `admin`. Public registration can only create athletes — the role is set server-side and any submitted `role` field is ignored. Evaluators/admins are created via `scripts/create_admin.py`. |
| Authorization | `@role_required(...)` on every protected view → 302 to login if anonymous, 403 + audit entry if wrong role |
| Sessions | Flask-Login; session cleared on login (fixation) and logout; HttpOnly + SameSite=Lax cookies; Secure + HSTS in production; deactivated accounts are signed out on their next request |
| CSRF | Flask-WTF on every POST, including logout |
| Brute force | Flask-Limiter on login/register POSTs; identical error for unknown email vs wrong password, with timing equalised |
| Open redirects | `?next=` only accepts same-site relative paths |
| Headers | CSP (self + pinned CDNs, no inline script), X-Frame-Options DENY, nosniff, Referrer-Policy, Permissions-Policy |
| Audit | Append-only `audit_logs`: registrations, logins, failed logins, logouts, access denials, CLI-created accounts |

## Folder structure

```
sports-talent-assessment/
├── app/
│   ├── __init__.py            # application factory, security headers, user loader
│   ├── config.py              # Development / Testing / Production config from env
│   ├── extensions.py          # LoginManager, CSRFProtect, Limiter
│   ├── errors.py              # HTML/JSON error pages (400–503, CSRF, DB down)
│   ├── logging_config.py      # structured logs + X-Request-ID
│   ├── database/
│   │   ├── connection.py      # MongoClient (tz-aware, certifi CA for Atlas)
│   │   └── indexes.py         # $jsonSchema validators + indexes for all collections
│   ├── auth/
│   │   ├── roles.py           # role constants and home endpoints
│   │   ├── models.py          # Flask-Login User wrapper
│   │   ├── services.py        # create/authenticate users, password policy
│   │   ├── forms.py           # Registration & login forms (no role field)
│   │   ├── decorators.py      # @role_required, @anonymous_only
│   │   └── routes.py          # /auth/register, /auth/login, /auth/logout
│   ├── audit/services.py      # append-only audit log
│   ├── main/routes.py         # /, /dashboard (role-aware redirect), /healthz
│   ├── athlete/               # /athlete/dashboard (+ profile service)
│   ├── evaluator/routes.py    # /evaluator/dashboard
│   ├── admin/routes.py        # /admin/dashboard (live counts + audit trail)
│   ├── templates/             # base, layouts/app, landing, auth/*, dashboards, errors
│   └── static/                # css/app.css (design tokens), js/app.js, icons/
├── scripts/
│   ├── init_db.py             # verify connection, create validators + indexes
│   └── create_admin.py        # create admin or evaluator (password via hidden prompt)
├── tests/                     # pytest + mongomock (no network needed)
├── instance/
├── .env.example
├── requirements.txt / requirements-dev.txt
├── run.py                     # dev server (port 5001)
└── wsgi.py                    # production entry (gunicorn wsgi:app)
```

## Setup on macOS

### 1. Prerequisites

```bash
# Homebrew (skip if installed): https://brew.sh
brew install python@3.11
python3.11 --version
```

### 2. MongoDB Atlas

1. Create a free cluster at https://cloud.mongodb.com.
2. **Database Access** → add a database user with *Read and write to any database*.
3. **Network Access** → *Add IP Address* → *Add current IP address*.
4. **Connect → Drivers → Python** → copy the `mongodb+srv://…` string and put your user's password into it.

### 3. Install and configure

```bash
cd sports-talent-assessment
python3.11 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements-dev.txt

cp .env.example .env
python -c "import secrets; print(secrets.token_hex(32))"   # copy the output
open -e .env                                               # paste into SECRET_KEY, set MONGO_URI
```

### 4. Initialise the database and create privileged accounts

```bash
python scripts/init_db.py
python scripts/create_admin.py                      # administrator
python scripts/create_admin.py --role evaluator     # a coach / evaluator
```

### 5. Run

```bash
python run.py
# → http://127.0.0.1:5001
```

Port 5001 is used because macOS's AirPlay Receiver occupies 5000.

### 6. Tests

```bash
pytest
```

Tests use an in-memory mongomock database and never touch Atlas.

## Manually testing Stage 1

1. Open http://127.0.0.1:5001 → **Get Started** → register an athlete. You land on `/athlete/dashboard`.
2. Try `/admin/dashboard` and `/evaluator/dashboard` → **403 Access denied**.
3. Sign out (top right), sign in as your admin → `/admin/dashboard` shows live account counts and the audit trail, including the 403 you just triggered.
4. Sign in as the evaluator → `/evaluator/dashboard`.
5. Enter a wrong password 11 times within a minute → **429 Too many attempts**.
6. `curl -i http://127.0.0.1:5001/healthz` → `{"database":"ok","status":"ok"}`.

## Troubleshooting

| Symptom | Fix |
|---|---|
| `MONGO_URI is not set` | Create `.env` from `.env.example` and fill `MONGO_URI`. |
| `ServerSelectionTimeoutError` / 503 page | Atlas Network Access doesn't include your current IP, or the password in the URI is wrong (URL-encode special characters such as `@` → `%40`). |
| `CERTIFICATE_VERIFY_FAILED` | Already handled via `certifi`; if it persists, run `/Applications/Python\ 3.11/Install\ Certificates.command`. |
| `Address already in use` on 5000 | Use the default 5001 or set `PORT` in `.env`. |
| Logged out after every restart | `SECRET_KEY` is empty — set it in `.env`. |
| "Could not update validator" warning | Your Atlas user lacks `collMod`; indexes still work. Give the user the `dbAdmin` role to enable validators. |
# Larpathon-26
