from io import BytesIO
import base64
import numpy as np
from PIL import Image
from matplotlib.figure import Figure


def split_image(image):
    """Разделение RGB-массива на четыре части без потери пикселей."""
    h, w = image.shape[:2]
    if h < 2 or w < 2:
        raise ValueError('Минимальный размер изображения — 2 × 2.')
    y, x = h // 2, w // 2
    return [image[:y, :x].copy(), image[:y, x:].copy(),
            image[y:, :x].copy(), image[y:, x:].copy()]


def color_counts(image):
    """Количество пикселей каждой интенсивности для R, G, B."""
    return np.array([np.bincount(image[:, :, i].ravel(), minlength=256)
                     for i in range(3)])


def encode_png(buffer):
    return 'data:image/png;base64,' + base64.b64encode(buffer.getvalue()).decode('ascii')


def image_url(image):
    buffer = BytesIO()
    Image.fromarray(image).save(buffer, format='PNG')
    return encode_png(buffer)


def histogram_url(image):
    fig = Figure(figsize=(6, 3), layout='tight')
    ax = fig.subplots()
    for counts, color, label in zip(color_counts(image), ['red', 'green', 'blue'], 'RGB'):
        ax.plot(np.arange(256), counts, color=color, label=label)
    ax.set(xlim=(0, 255), xlabel='Интенсивность', ylabel='Количество пикселей')
    ax.grid(alpha=0.2)
    ax.legend()
    buffer = BytesIO()
    fig.savefig(buffer, format='png', dpi=100)
    return encode_png(buffer)
