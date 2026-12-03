from io import BytesIO
from urllib.parse import parse_qs
from PIL import Image
import pytest
from app import app


@pytest.fixture(autouse=True)
def captcha_config(monkeypatch):
    # Искусственные ключи существуют только в процессе pytest.
    monkeypatch.setitem(app.config, 'RECAPTCHA_SITE_KEY', 'unit-test-site')
    monkeypatch.setitem(app.config, 'RECAPTCHA_SECRET_KEY', 'unit-test-secret')


def mock_google(monkeypatch, success):
    def fake_urlopen(url, data, timeout):
        assert url == 'https://www.google.com/recaptcha/api/siteverify'
        assert parse_qs(data.decode()) == {
            'secret': ['unit-test-secret'], 'response': ['test-token']
        }
        return BytesIO(b'{"success": true}' if success else b'{"success": false}')
    monkeypatch.setattr('app.urlopen', fake_urlopen)


def image_form(token='test-token'):
    buffer = BytesIO()
    Image.new('RGB', (7, 5), 'red').save(buffer, format='PNG')
    buffer.seek(0)
    return {'g-recaptcha-response': token, 'image': (buffer, 'test.png')}


def test_upload(monkeypatch):
    mock_google(monkeypatch, True)
    with app.test_client() as client:
        page = client.get('/')
        assert page.status_code == 200
        assert b'class="g-recaptcha"' in page.data
        response = client.post('/', data=image_form())
        assert response.status_code == 200
        assert response.data.count(b'download="image_') == 5
        assert response.data.count(b'download="histogram_') == 5


def test_invalid_captcha(monkeypatch):
    mock_google(monkeypatch, False)
    with app.test_client() as client:
        response = client.post('/', data=image_form())
        assert 'Проверка CAPTCHA не пройдена' in response.get_data(as_text=True)
        assert b'download="image_' not in response.data


def test_missing_captcha(monkeypatch):
    def unexpected_call(*args, **kwargs):
        pytest.fail('Без токена запрос к Google не нужен')
    monkeypatch.setattr('app.urlopen', unexpected_call)
    with app.test_client() as client:
        response = client.post('/', data=image_form(''))
        assert 'Подтвердите, что вы не робот' in response.get_data(as_text=True)
        assert b'download="image_' not in response.data


def test_google_unavailable(monkeypatch):
    def unavailable(*args, **kwargs):
        raise TimeoutError('Google unavailable')
    monkeypatch.setattr('app.urlopen', unavailable)
    with app.test_client() as client:
        response = client.post('/', data=image_form())
        assert 'Проверка CAPTCHA не пройдена' in response.get_data(as_text=True)
        assert b'download="image_' not in response.data


def test_missing_keys(monkeypatch):
    monkeypatch.setitem(app.config, 'RECAPTCHA_SECRET_KEY', '')
    with app.test_client() as client:
        response = client.post('/', data=image_form())
        assert 'Google reCAPTCHA не настроена' in response.get_data(as_text=True)
        assert b'download="image_' not in response.data
