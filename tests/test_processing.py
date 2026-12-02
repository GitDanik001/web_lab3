import base64
from io import BytesIO
import numpy as np
from PIL import Image
import pytest
from processing import split_image, color_counts, histogram_url, image_url


def test_split_odd_dimensions():
    img = np.arange(5 * 7 * 3, dtype=np.uint8).reshape(5, 7, 3)
    a, b, c, d = split_image(img)
    assert [p.shape[:2] for p in (a, b, c, d)] == [(2, 3), (2, 4), (3, 3), (3, 4)]
    restored = np.vstack((np.hstack((a, b)), np.hstack((c, d))))
    assert np.array_equal(restored, img)
    assert np.array_equal(sum(color_counts(p) for p in (a, b, c, d)), color_counts(img))


def test_color_counts():
    img = np.full((2, 3, 3), [255, 0, 100], dtype=np.uint8)
    hist = color_counts(img)
    assert hist.shape == (3, 256)
    assert hist[0, 255] == hist[1, 0] == hist[2, 100] == 6
    assert np.all(hist.sum(axis=1) == 6)


def test_tiny_image():
    with pytest.raises(ValueError):
        split_image(np.zeros((1, 5, 3), dtype=np.uint8))


def test_png_results():
    img = np.zeros((2, 3, 3), dtype=np.uint8)
    for url in (image_url(img), histogram_url(img)):
        with Image.open(BytesIO(base64.b64decode(url.split(',', 1)[1]))) as out:
            assert out.format == 'PNG'
