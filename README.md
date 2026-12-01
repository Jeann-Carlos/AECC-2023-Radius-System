# AECC RADIUS & Network Management System

[![CI](https://github.com/Jeann-Carlos/AECC-2023-Radius-System/actions/workflows/ci.yml/badge.svg)](https://github.com/Jeann-Carlos/AECC-2023-Radius-System/actions/workflows/ci.yml)

Web portal and network access system for the **Asociación Estudiantil de Ciencias de Cómputos (AECC)** at the University of Puerto Rico, Río Piedras. Students register their own devices (MAC addresses) after their membership is checked against the club roster in Google Sheets. The portal then writes FreeRADIUS and Pi-hole records so the device gets on the club network, and admins manage access from a dashboard.

## Features

- **Self-service device registration:** a student enters their ID and phone number, the roster check runs, and the device MAC is added to FreeRADIUS and the Pi-hole client group.
- **Admin dashboard:** RADIUS authentication logs, session statistics, and per-device Active/Blocked toggles.
- **FreeRADIUS-compatible schema:** `radcheck`, `radreply`, `radusergroup`, `radpostauth`, and `radacct` in SQLite.
- **Pi-hole group management** through the `gravity.db` client and group tables.
- **Mock mode** for development: runs with local test data when Google Sheets or Pi-hole is not configured.

## Tech stack

Python 3.10+, Flask 3, SQLite, Google Sheets API (read-only service account), HTML/CSS/JavaScript with Chart.js, pytest.

## Getting started

```bash
git clone https://github.com/Jeann-Carlos/AECC-2023-Radius-System.git
cd AECC-2023-Radius-System
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # then set SECRET_KEY and ADMIN_PASSWORD
python run.py
```

Open http://localhost:8085 for the portal and http://localhost:8085/admin for the dashboard.

The admin area stays locked until `ADMIN_PASSWORD` is set. There is no default password.

## Configuration

All settings come from environment variables (or a `.env` file). See `.env.example`.

| Variable | Purpose | Default |
|----------|---------|---------|
| `SECRET_KEY` | Flask session signing key | random per run (sessions end on restart) |
| `ADMIN_USERNAME` / `ADMIN_PASSWORD` | Admin dashboard login | `admin` / *(unset: admin locked)* |
| `GOOGLE_SHEETS_CREDENTIALS` | Service account JSON file | `service-account.json` |
| `GOOGLE_SHEET_ID` / `GOOGLE_SHEET_RANGE` | Member roster sheet (columns: student ID, phone) | *(empty)* / `A1:B100` |
| `RADIUS_DB_PATH` | FreeRADIUS SQLite database | `instance/radius.db` |
| `PIHOLE_DB_PATH` | Pi-hole `gravity.db` | `instance/gravity.db` |
| `LEGACY_MEMBERS_FILE` | Text file read by the original Pi-hole driver script | `instance/Newly_Registered_Members.txt` |
| `MOCK_MODE` | Force mock mode on or off | on when Sheets or Pi-hole is missing |
| `TRUST_PROXY` | Read the client IP from one reverse-proxy hop | `false` |
| `SESSION_COOKIE_SECURE` | Send the session cookie over HTTPS only | `false` |
| `FLASK_RUN_HOST` / `FLASK_RUN_PORT` / `FLASK_DEBUG` | Server options | `0.0.0.0` / `8085` / off |

### Mock mode

Without Google Sheets credentials, a sheet ID, or a Pi-hole database, the app starts in mock mode. It creates `instance/radius.db` and a stand-in `instance/gravity.db`, seeds test data, and accepts these test students: `12345` / `555-5555` and `802111222` / `7875551234`. Test accounts are never accepted outside mock mode, and a failed Google Sheets lookup is treated as "not a member".

### Production

1. Create a Google Cloud service account with read-only access to the roster sheet and save its key as `service-account.json` (ignored by git), or point `GOOGLE_SHEETS_CREDENTIALS` at it.
2. Set `GOOGLE_SHEET_ID`, `SECRET_KEY`, `ADMIN_PASSWORD`, and `PIHOLE_DB_PATH`.
3. Point the FreeRADIUS `mods-enabled/sql` module at the same SQLite file as `RADIUS_DB_PATH`.
4. Run behind a reverse proxy with HTTPS, and set `TRUST_PROXY=true` and `SESSION_COOKIE_SECURE=true`.

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

## Project structure

```
run.py                  # entry point
config.py               # settings read from the environment
app/
  __init__.py           # app factory and database setup
  models.py             # SQL data access
  routes/               # main (public pages), auth (device registration), admin
  services/             # google_sheets, pihole, radius
  static/, templates/   # frontend
tests/                  # pytest suite (runs in mock mode)
```

## License

- The code is released under the MIT license. See [`LICENSE`](LICENSE).
- The photos and logos in `app/static/images` belong to the AECC and the people pictured, and are not covered by that license.
