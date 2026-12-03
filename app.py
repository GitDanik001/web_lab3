import os
import json
from urllib.parse import urlencode
from urllib.request import urlopen
from flask import Flask, render_template, request
from PIL import Image, ImageOps, UnidentifiedImageError
import numpy as np
from processing import split_image, image_url, histogram_url

app = Flask(__name__)
app.config['RECAPTCHA_SITE_KEY'] = os.environ.get('RECAPTCHA_SITE_KEY', '')
app.config['RECAPTCHA_SECRET_KEY'] = os.environ.get('RECAPTCHA_SECRET_KEY', '')
app.config['MAX_CONTENT_LENGTH'] = 8 * 1024 * 1024



def verify_recaptcha(token):
    """Проверяем токен Google reCAPTCHA на сервере."""
    secret = app.config['RECAPTCHA_SECRET_KEY']
    if not secret or not token:
        return False

    data = urlencode({'secret': secret, 'response': token}).encode('utf-8')
    try:
        with urlopen('https://www.google.com/recaptcha/api/siteverify',
                     data=data, timeout=8) as response:
            result = json.load(response)
        return result.get('success') is True and not result.get('error-codes')
    except (OSError, ValueError):
        # При недоступности Google обработку не разрешаем.
        return False


@app.route('/', methods=['GET', 'POST'])
def index():
    results = []
    error = None
    if request.method == 'POST':
        token = request.form.get('g-recaptcha-response', '').strip()
        file = request.files.get('image')
        if not app.config['RECAPTCHA_SITE_KEY'] or not app.config['RECAPTCHA_SECRET_KEY']:
            error = 'Google reCAPTCHA не настроена на сервере.'
        elif not token:
            error = 'Подтвердите, что вы не робот.'
        elif not verify_recaptcha(token):
            error = 'Проверка CAPTCHA не пройдена. Попробуйте ещё раз.'
        elif not file or not file.filename:
            error = 'Выберите изображение.'
        else:
            try:
                with Image.open(file.stream) as source:
                    if source.format not in ('JPEG', 'PNG'):
                        raise ValueError('Поддерживаются только JPEG и PNG.')
                    if source.width * source.height > 4_000_000:
                        raise ValueError('Максимальный размер — 4 млн пикселей.')
                    image = np.array(ImageOps.exif_transpose(source).convert('RGB'))
                parts = split_image(image)
                names = ['Исходное изображение', 'Верхняя левая часть',
                         'Верхняя правая часть', 'Нижняя левая часть',
                         'Нижняя правая часть']
                for i, (name, part) in enumerate(zip(names, [image] + parts)):
                    results.append(dict(name=name, number=i, width=part.shape[1],
                                        height=part.shape[0], image=image_url(part),
                                        histogram=histogram_url(part)))
            except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
                error = 'Не удалось прочитать изображение.'
            except ValueError as exc:
                error = str(exc)
    return render_template('index.html', results=results, error=error,
                           site_key=app.config['RECAPTCHA_SITE_KEY'],
                           captcha_configured=bool(app.config['RECAPTCHA_SITE_KEY']
                                                   and app.config['RECAPTCHA_SECRET_KEY']))


@app.errorhandler(413)
def too_large(error):
    return 'Файл слишком большой (максимум 8 МБ). Вернитесь на главную страницу.', 413


if __name__ == '__main__':
    app.run()
