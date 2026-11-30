import app.routes.auth as auth_routes
from app.models import RadiusModel


def test_public_pages_render(client):
    for path in ('/', '/about', '/faq', '/link_your_device', '/admin/login'):
        assert client.get(path).status_code == 200, path


def test_admin_api_requires_login(client):
    assert client.get('/admin/api/devices').status_code == 401
    assert client.get('/admin/dashboard').status_code == 302


def test_admin_rejects_wrong_password(client):
    client.post('/admin/login', data={'username': 'admin', 'password': 'wrong'})
    assert client.get('/admin/api/stats').status_code == 401


def test_admin_login_and_api(client):
    resp = client.post('/admin/login', data={'username': 'admin', 'password': 'correct-horse'})
    assert resp.status_code == 302
    assert client.get('/admin/api/stats').status_code == 200
    bad = client.post('/admin/api/device/toggle_status',
                      json={'student_id': '1', 'status': 'Whatever', 'mac_address': 'AA:BB:CC:DD:EE:FF'})
    assert bad.status_code == 400


def test_link_device_uses_mock_mac_and_ignores_forwarded_header(client, monkeypatch):
    monkeypatch.setattr(auth_routes, 'get_mac_address', lambda ip=None: None)
    resp = client.post('/link_your_device',
                       data={'student_id': '12345', 'telephone': '555-5555'},
                       headers={'X-Forwarded-For': '10.9.9.9'})
    assert resp.status_code == 200
    body = resp.get_data(as_text=True)
    assert '10.9.9.9' not in body
    macs = [d.get('mac_address') for d in RadiusModel.get_all_devices()]
    assert any(m and m.startswith('02:AE:CC:') for m in macs)


def test_unknown_student_is_rejected(client, monkeypatch):
    monkeypatch.setattr(auth_routes, 'get_mac_address', lambda ip=None: None)
    resp = client.post('/link_your_device', data={'student_id': '000', 'telephone': '000'})
    assert 'verification failed' in resp.get_data(as_text=True)
