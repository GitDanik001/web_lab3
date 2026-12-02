from io import BytesIO
from PIL import Image
from app import app


def test_upload():
    with app.test_client() as client:
        assert client.get('/').status_code == 200
        with client.session_transaction() as session:
            answer = str(session['captcha'])
        buffer = BytesIO()
        Image.new('RGB', (7, 5), 'red').save(buffer, format='PNG')
        buffer.seek(0)
        response = client.post('/', data={'captcha': answer, 'image': (buffer, 'test.png')})
        assert response.status_code == 200
        assert response.data.count(b'download="image_') == 5
        assert response.data.count(b'download="histogram_') == 5


def test_invalid_captcha():
    with app.test_client() as client:
        client.get('/')
        response = client.post('/', data={'captcha': '-1'})
        assert 'Неверный ответ' in response.get_data(as_text=True)
