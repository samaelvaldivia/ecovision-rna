"""Validación de imágenes, preprocesamiento e inferencia."""

from __future__ import annotations

import io
import json
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

from src.config import IMAGE_SIZE, MAX_FILE_BYTES

ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}


@dataclass(frozen=True)
class Prediction:
    label: str
    confidence: float
    probabilities: dict[str, float]
    is_uncertain: bool


class ImageValidationError(ValueError):
    """Error comprensible para el usuario al leer una imagen."""


def load_labels(path: Path) -> list[str]:
    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, list) or not data or not all(isinstance(x, str) for x in data):
        raise ValueError("labels.json debe contener una lista no vacía de textos")
    return data


def load_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as handle:
        value = json.load(handle)
    return value if isinstance(value, dict) else {}


def image_from_bytes(data: bytes, max_bytes: int = MAX_FILE_BYTES) -> Image.Image:
    """Valida tamaño/formato y devuelve una copia RGB orientada correctamente."""
    if not data:
        raise ImageValidationError("El archivo está vacío.")
    if len(data) > max_bytes:
        raise ImageValidationError("La imagen supera el límite de 10 MB.")
    try:
        with Image.open(io.BytesIO(data)) as source:
            source.verify()
        with Image.open(io.BytesIO(data)) as source:
            if source.format not in ALLOWED_FORMATS:
                raise ImageValidationError("Usa una imagen JPG, PNG o WEBP.")
            image = ImageOps.exif_transpose(source).convert("RGB")
            if image.width < 32 or image.height < 32:
                raise ImageValidationError("La imagen es demasiado pequeña; mínimo 32 x 32 px.")
            if image.width * image.height > 40_000_000:
                raise ImageValidationError("La resolución es excesiva; reduce la imagen.")
            return image.copy()
    except ImageValidationError:
        raise
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise ImageValidationError("El archivo no es una imagen válida o está dañado.") from exc


def fit_square(image: Image.Image, background=(245, 248, 247)) -> Image.Image:
    """Añade margen sin deformar el objeto central."""
    size = max(image.size)
    canvas = Image.new("RGB", (size, size), background)
    offset = ((size - image.width) // 2, (size - image.height) // 2)
    canvas.paste(image, offset)
    return canvas


def prepare_image(image: Image.Image, target_size: tuple[int, int] = IMAGE_SIZE) -> np.ndarray:
    """Convierte una imagen en lote float32. El modelo incluye su reescalado."""
    fitted = fit_square(image).resize(target_size, Image.Resampling.LANCZOS)
    array = np.asarray(fitted, dtype=np.float32)
    return np.expand_dims(array, axis=0)


def predict(
    model: Any,
    image: Image.Image,
    labels: Sequence[str],
    threshold: float,
) -> Prediction:
    batch = prepare_image(image)
    raw = np.asarray(model.predict(batch, verbose=0), dtype=np.float64)
    if raw.ndim != 2 or raw.shape[0] != 1 or raw.shape[1] != len(labels):
        raise RuntimeError("La salida del modelo no coincide con labels.json")
    probabilities = raw[0]
    if not np.isfinite(probabilities).all():
        raise RuntimeError("El modelo produjo valores no finitos")
    index = int(np.argmax(probabilities))
    label = labels[index]
    confidence = float(probabilities[index])
    return Prediction(
        label=label,
        confidence=confidence,
        probabilities={name: float(probabilities[i]) for i, name in enumerate(labels)},
        is_uncertain=confidence < threshold,
    )
