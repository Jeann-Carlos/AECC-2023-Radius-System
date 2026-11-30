import os
import sys
import tempfile

import pytest

# Configure the app for an isolated mock-mode run before anything imports config.py.
_TMP = tempfile.mkdtemp(prefix='aecc-test-')
os.environ.update({
    'INSTANCE_DIR': _TMP,
    'RADIUS_DB_PATH': os.path.join(_TMP, 'radius.db'),
    'PIHOLE_DB_PATH': os.path.join(_TMP, 'gravity.db'),
    'LEGACY_MEMBERS_FILE': os.path.join(_TMP, 'Newly_Registered_Members.txt'),
    'GOOGLE_SHEETS_CREDENTIALS': os.path.join(_TMP, 'missing.json'),
    'MOCK_MODE': 'true',
    'SECRET_KEY': 'test-secret-key',
    'ADMIN_USERNAME': 'admin',
    'ADMIN_PASSWORD': 'correct-horse',
})
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app  # noqa: E402


@pytest.fixture
def app():
    app = create_app()
    app.config['TESTING'] = True
    return app


@pytest.fixture
def client(app):
    return app.test_client()
