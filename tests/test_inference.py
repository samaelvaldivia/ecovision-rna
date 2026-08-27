import io

import numpy as np
import pytest
from PIL import Image

from src.inference import ImageValidationError, fit_square, image_from_bytes, predict, prepare_image


class DummyModel:
    def predict(self, batch, verbose=0):
        assert batch.shape == (1, 160, 160, 3)
        return np.array([[0.10, 0.20, 0.70]], dtype=np.float32)


def image_bytes(size=(120, 80), image_format="PNG"):
    image = Image.new("RGB", size, "#1d8f69")
    buffer = io.BytesIO()
    image.save(buffer, format=image_format)
    return buffer.getvalue()


def test_image_validation_and_rgb_conversion():
    image = image_from_bytes(image_bytes())
    assert image.mode == "RGB"
    assert image.size == (120, 80)


def test_rejects_empty_file():
    with pytest.raises(ImageValidationError):
        image_from_bytes(b"")


def test_fit_square_does_not_deform():
    image = Image.new("RGB", (100, 50), "white")
    square = fit_square(image)
    assert square.size == (100, 100)


def test_prepare_image_contract():
    batch = prepare_image(Image.new("RGB", (64, 90), "white"))
    assert batch.shape == (1, 160, 160, 3)
    assert batch.dtype == np.float32


def test_prediction_and_uncertainty():
    result = predict(DummyModel(), Image.new("RGB", (90, 90)), ["carton", "metal", "plastico"], 0.75)
    assert result.label == "plastico"
    assert result.confidence == pytest.approx(0.70, abs=1e-6)
    assert result.is_uncertain is True
    assert sum(result.probabilities.values()) == pytest.approx(1.0)

