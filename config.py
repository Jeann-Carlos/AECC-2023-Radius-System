import os
import secrets

try:
    from dotenv import load_dotenv
except ImportError:  # python-dotenv is optional
    load_dotenv = None

if load_dotenv:
    load_dotenv()


def _env_flag(name, default=False):
    value = os.environ.get(name)
    if value is None:
        return default
    return value.strip().lower() in ('1', 'true', 'yes', 'on')


class Config:
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    INSTANCE_DIR = os.environ.get('INSTANCE_DIR', os.path.join(BASE_DIR, 'instance'))

    # Flask security. Set SECRET_KEY in production; without it a random key is
    # generated at startup and admin sessions end whenever the app restarts.
    SECRET_KEY_FROM_ENV = bool(os.environ.get('SECRET_KEY'))
    SECRET_KEY = os.environ.get('SECRET_KEY') or secrets.token_hex(32)
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    SESSION_COOKIE_SECURE = _env_flag('SESSION_COOKIE_SECURE')

    # Only trust X-Forwarded-For when the app runs behind a reverse proxy you control.
    TRUST_PROXY = _env_flag('TRUST_PROXY')

    # SQLite databases
    RADIUS_DB_PATH = os.environ.get('RADIUS_DB_PATH', os.path.join(INSTANCE_DIR, 'radius.db'))
    PIHOLE_DB_PATH = os.environ.get('PIHOLE_DB_PATH', os.path.join(INSTANCE_DIR, 'gravity.db'))

    # Text file read by the original Pi-hole driver script
    LEGACY_MEMBERS_FILE = os.environ.get(
        'LEGACY_MEMBERS_FILE', os.path.join(INSTANCE_DIR, 'Newly_Registered_Members.txt'))

    # Google Sheets member roster (service account with read-only access)
    GOOGLE_SHEETS_CREDENTIALS = os.environ.get(
        'GOOGLE_SHEETS_CREDENTIALS', os.path.join(BASE_DIR, 'service-account.json'))
    GOOGLE_SHEET_ID = os.environ.get('GOOGLE_SHEET_ID', '')
    GOOGLE_SHEET_RANGE = os.environ.get('GOOGLE_SHEET_RANGE', 'A1:B100')

    # Admin login. There is no default password: the admin area stays locked
    # until ADMIN_PASSWORD is set.
    ADMIN_USERNAME = os.environ.get('ADMIN_USERNAME', 'admin')
    ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', '')

    # Mock mode uses local test data instead of Google Sheets and a real Pi-hole.
    MOCK_MODE = _env_flag(
        'MOCK_MODE',
        default=(not os.path.exists(GOOGLE_SHEETS_CREDENTIALS)
                 or not GOOGLE_SHEET_ID
                 or not os.path.exists(PIHOLE_DB_PATH)),
    )
