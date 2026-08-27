"""Copia muestras deterministas del conjunto de prueba al repositorio."""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path, help="Carpeta splits/test")
    parser.add_argument("destination", type=Path, nargs="?", default=Path("samples"))
    parser.add_argument("--per-class", type=int, default=2)
    args = parser.parse_args()

    args.destination.mkdir(parents=True, exist_ok=True)
    for label_dir in sorted(path for path in args.source.iterdir() if path.is_dir()):
        images = sorted(
            path for path in label_dir.iterdir() if path.suffix.lower() in {".jpg", ".jpeg", ".png"}
        )[: args.per_class]
        for index, image in enumerate(images, start=1):
            suffix = ".jpg" if image.suffix.lower() in {".jpg", ".jpeg"} else image.suffix.lower()
            target = args.destination / f"{label_dir.name}_{index}{suffix}"
            shutil.copy2(image, target)
            print(target)


if __name__ == "__main__":
    main()

