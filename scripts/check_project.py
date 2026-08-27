"""Verifica que el repositorio contenga los componentes de entrega."""

from __future__ import annotations

import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = [
    "app.py",
    "README.md",
    "requirements.txt",
    "models/ecovision_mobilenetv2.keras",
    "models/labels.json",
    "models/metrics.json",
    "training/train_mobilenetv2.py",
    "training/EcoVision_Entrenamiento_Colab.ipynb",
    "docs/GUIA_VIDEO_3_MINUTOS.md",
    "output/pdf/Manual_EcoVision_RNA_GitHub_Javier_Valdivia.pdf",
]


def main() -> None:
    missing = [item for item in REQUIRED if not (ROOT / item).exists()]
    if missing:
        raise SystemExit("Faltan archivos: " + ", ".join(missing))

    labels = json.loads((ROOT / "models/labels.json").read_text(encoding="utf-8"))
    metrics = json.loads((ROOT / "models/metrics.json").read_text(encoding="utf-8"))
    if labels != ["carton", "metal", "plastico"]:
        raise SystemExit(f"Orden inesperado de clases: {labels}")
    if not 0 <= float(metrics.get("test_accuracy", -1)) <= 1:
        raise SystemExit("Métrica test_accuracy inválida")

    model = ROOT / "models/ecovision_mobilenetv2.keras"
    if not zipfile.is_zipfile(model):
        raise SystemExit("El archivo .keras no es un contenedor Keras válido")
    print(f"OK: repositorio completo; modelo {model.stat().st_size / 1_048_576:.2f} MiB")


if __name__ == "__main__":
    main()
