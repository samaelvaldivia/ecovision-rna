"""Configuración central del proyecto."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT / "models" / "ecovision_mobilenetv2.keras"
LABELS_PATH = ROOT / "models" / "labels.json"
METRICS_PATH = ROOT / "models" / "metrics.json"
SAMPLES_DIR = ROOT / "samples"
CONFUSION_MATRIX_PATH = ROOT / "assets" / "confusion_matrix.png"

IMAGE_SIZE = (160, 160)
MAX_FILE_BYTES = 10 * 1024 * 1024
DEFAULT_CONFIDENCE_THRESHOLD = 0.60

DISPLAY_NAMES = {
    "carton": "Cartón",
    "metal": "Metal / lata",
    "plastico": "Plástico / botella",
}

COLORS = {
    "carton": "#B7791F",
    "metal": "#64748B",
    "plastico": "#0EA5E9",
}

