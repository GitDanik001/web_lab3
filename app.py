import os
import secrets
from flask import Flask, render_template, request, session
from PIL import Image, ImageOps, UnidentifiedImageError
import numpy as np
from processing import split_image, image_url, histogram_url

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY') or secrets.token_hex(32)
app.config['MAX_CONTENT_LENGTH'] = 8 * 1024 * 1024


@app.route('/', methods=['GET', 'POST'])
def index():
    results = []
    error = None
    if request.method == 'POST':
        expected = session.pop('captcha', None)
        file = request.files.get('image')
        if expected is None or request.form.get('captcha', '').strip() != str(expected):
            error = 'Неверный ответ на CAPTCHA.'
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
    # Новый простой арифметический CAPTCHA для следующего запроса.
    a, b = secrets.randbelow(9) + 1, secrets.randbelow(9) + 1
    session['captcha'] = a + b
    return render_template('index.html', results=results, error=error, a=a, b=b)


@app.errorhandler(413)
def too_large(error):
    return 'Файл слишком большой (максимум 8 МБ). Вернитесь на главную страницу.', 413


if __name__ == '__main__':
    app.run()
