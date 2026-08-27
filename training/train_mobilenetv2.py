"""Entrenamiento reproducible de EcoVision RNA con TrashNet y MobileNetV2."""

from __future__ import annotations

import argparse
import csv
import json
import os
import random
import shutil
import urllib.request
import zipfile
from pathlib import Path

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")

import matplotlib.pyplot as plt
import numpy as np
import tensorflow as tf

SEED = 42
IMAGE_SIZE = (160, 160)
CLASS_MAP = {"cardboard": "carton", "metal": "metal", "plastic": "plastico"}
DEFAULT_DATASET_URL = (
    "https://github.com/garythung/trashnet/raw/master/data/dataset-resized.zip"
)


def configure_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    tf.random.set_seed(seed)
    try:
        tf.config.experimental.enable_op_determinism()
    except Exception:
        pass


def download_dataset(url: str, destination: Path) -> Path:
    destination.parent.mkdir(parents=True, exist_ok=True)
    if not destination.exists():
        print(f"Descargando TrashNet desde {url}")
        urllib.request.urlretrieve(url, destination)
    return destination


def locate_source(extract_dir: Path) -> Path:
    candidates = [extract_dir / "dataset-resized"] + list(extract_dir.rglob("dataset-resized"))
    for candidate in candidates:
        if candidate.is_dir() and all((candidate / key).is_dir() for key in CLASS_MAP):
            return candidate
    raise FileNotFoundError("No se encontró la carpeta dataset-resized con las clases esperadas")


def prepare_splits(zip_path: Path, work_dir: Path, seed: int) -> Path:
    extract_dir = work_dir / "extracted"
    split_dir = work_dir / "splits"
    if split_dir.exists() and all((split_dir / part).is_dir() for part in ("train", "val", "test")):
        return split_dir

    shutil.rmtree(extract_dir, ignore_errors=True)
    shutil.rmtree(split_dir, ignore_errors=True)
    extract_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path) as archive:
        archive.extractall(extract_dir)
    source = locate_source(extract_dir)

    rng = random.Random(seed)
    for source_name, target_name in CLASS_MAP.items():
        files = sorted(
            p for p in (source / source_name).iterdir() if p.suffix.lower() in {".jpg", ".jpeg", ".png"}
        )
        rng.shuffle(files)
        n = len(files)
        n_train = int(n * 0.70)
        n_val = int(n * 0.15)
        partitions = {
            "train": files[:n_train],
            "val": files[n_train : n_train + n_val],
            "test": files[n_train + n_val :],
        }
        for partition, selected in partitions.items():
            destination = split_dir / partition / target_name
            destination.mkdir(parents=True, exist_ok=True)
            for item in selected:
                shutil.copy2(item, destination / item.name)
    return split_dir


def make_datasets(split_dir: Path, batch_size: int):
    common = dict(image_size=IMAGE_SIZE, batch_size=batch_size, seed=SEED)
    train = tf.keras.utils.image_dataset_from_directory(split_dir / "train", shuffle=True, **common)
    val = tf.keras.utils.image_dataset_from_directory(split_dir / "val", shuffle=False, **common)
    test = tf.keras.utils.image_dataset_from_directory(split_dir / "test", shuffle=False, **common)
    class_names = list(train.class_names)
    autotune = tf.data.AUTOTUNE
    return train.prefetch(autotune), val.prefetch(autotune), test.prefetch(autotune), class_names


def build_model(num_classes: int):
    augmentation = tf.keras.Sequential(
        [
            tf.keras.layers.RandomFlip("horizontal", seed=SEED),
            tf.keras.layers.RandomRotation(0.08, seed=SEED),
            tf.keras.layers.RandomZoom(0.10, seed=SEED),
            tf.keras.layers.RandomContrast(0.10, seed=SEED),
        ],
        name="aumento_datos",
    )
    base = tf.keras.applications.MobileNetV2(
        input_shape=(*IMAGE_SIZE, 3),
        include_top=False,
        weights="imagenet",
        alpha=0.35,
    )
    base.trainable = False
    inputs = tf.keras.Input(shape=(*IMAGE_SIZE, 3), name="imagen_rgb")
    x = augmentation(inputs)
    x = tf.keras.layers.Rescaling(1.0 / 127.5, offset=-1, name="normalizacion_mobilenet")(x)
    x = base(x, training=False)
    x = tf.keras.layers.GlobalAveragePooling2D(name="promedio_global")(x)
    x = tf.keras.layers.Dropout(0.25, name="dropout")(x)
    outputs = tf.keras.layers.Dense(num_classes, activation="softmax", name="clasificador")(x)
    model = tf.keras.Model(inputs, outputs, name="ecovision_mobilenetv2")
    return model, base


def compute_metrics(y_true: np.ndarray, y_prob: np.ndarray, labels: list[str]) -> dict:
    y_pred = np.argmax(y_prob, axis=1)
    n = len(labels)
    matrix = np.zeros((n, n), dtype=int)
    for true, pred in zip(y_true, y_pred, strict=True):
        matrix[int(true), int(pred)] += 1
    per_class = {}
    f1_values = []
    for i, label in enumerate(labels):
        tp = matrix[i, i]
        fp = matrix[:, i].sum() - tp
        fn = matrix[i, :].sum() - tp
        precision = float(tp / (tp + fp)) if tp + fp else 0.0
        recall = float(tp / (tp + fn)) if tp + fn else 0.0
        f1 = float(2 * precision * recall / (precision + recall)) if precision + recall else 0.0
        f1_values.append(f1)
        per_class[label] = {
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "f1": round(f1, 4),
            "support": int(matrix[i, :].sum()),
        }
    return {
        "confusion_matrix": matrix.tolist(),
        "test_accuracy": round(float(np.mean(y_true == y_pred)), 4),
        "macro_f1": round(float(np.mean(f1_values)), 4),
        "per_class": per_class,
        "test_samples": int(len(y_true)),
    }


def plot_confusion(matrix: np.ndarray, labels: list[str], output: Path) -> None:
    fig, ax = plt.subplots(figsize=(6.6, 5.4))
    image = ax.imshow(matrix, cmap="YlGn")
    ax.set_xticks(range(len(labels)), labels=labels)
    ax.set_yticks(range(len(labels)), labels=labels)
    ax.set_xlabel("Predicción")
    ax.set_ylabel("Clase real")
    ax.set_title("EcoVision RNA - Matriz de confusión")
    for i in range(len(labels)):
        for j in range(len(labels)):
            ax.text(j, i, str(matrix[i, j]), ha="center", va="center", color="#16302b")
    fig.colorbar(image, ax=ax, fraction=0.046, pad=0.04)
    fig.tight_layout()
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=180, bbox_inches="tight")
    plt.close(fig)


def save_history(history: dict[str, list[float]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        json.dump({k: [round(float(x), 6) for x in v] for k, v in history.items()}, handle, indent=2)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset-zip", type=Path)
    parser.add_argument("--dataset-url", default=DEFAULT_DATASET_URL)
    parser.add_argument("--work-dir", type=Path, default=Path("training_runs/trashnet"))
    parser.add_argument("--output-dir", type=Path, default=Path("models"))
    parser.add_argument("--assets-dir", type=Path, default=Path("assets"))
    parser.add_argument("--epochs", type=int, default=10)
    parser.add_argument("--fine-tune-epochs", type=int, default=3)
    parser.add_argument("--batch-size", type=int, default=32)
    args = parser.parse_args()

    configure_seed(SEED)
    dataset_zip = args.dataset_zip or download_dataset(args.dataset_url, args.work_dir / "dataset-resized.zip")
    split_dir = prepare_splits(dataset_zip.resolve(), args.work_dir.resolve(), SEED)
    train_ds, val_ds, test_ds, labels = make_datasets(split_dir, args.batch_size)

    model, base = build_model(len(labels))
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    callbacks = [
        tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=3, restore_best_weights=True),
        tf.keras.callbacks.ReduceLROnPlateau(monitor="val_loss", patience=2, factor=0.3, min_lr=1e-6),
    ]
    first = model.fit(train_ds, validation_data=val_ds, epochs=args.epochs, callbacks=callbacks)
    history = dict(first.history)

    if args.fine_tune_epochs > 0:
        base.trainable = True
        for layer in base.layers[:-20]:
            layer.trainable = False
        for layer in base.layers[-20:]:
            if isinstance(layer, tf.keras.layers.BatchNormalization):
                layer.trainable = False
        model.compile(
            optimizer=tf.keras.optimizers.Adam(learning_rate=1e-5),
            loss="sparse_categorical_crossentropy",
            metrics=["accuracy"],
        )
        second = model.fit(
            train_ds,
            validation_data=val_ds,
            epochs=args.fine_tune_epochs,
            callbacks=callbacks,
        )
        for key, values in second.history.items():
            history.setdefault(key, []).extend(values)

    y_true = np.concatenate([labels_batch.numpy() for _, labels_batch in test_ds])
    y_prob = model.predict(test_ds, verbose=1)
    metrics = compute_metrics(y_true, y_prob, labels)
    metrics.update(
        {
            "architecture": "MobileNetV2 alpha=0.35",
            "input_size": list(IMAGE_SIZE),
            "seed": SEED,
            "dataset": "TrashNet; clases cardboard, metal y plastic",
            "split": "70/15/15 estratificado por clase",
            "parameters": int(model.count_params()),
            "tensorflow_version": tf.__version__,
        }
    )

    args.output_dir.mkdir(parents=True, exist_ok=True)
    model.save(args.output_dir / "ecovision_mobilenetv2.keras")
    (args.output_dir / "labels.json").write_text(json.dumps(labels, indent=2), encoding="utf-8")
    (args.output_dir / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    save_history(history, args.output_dir / "training_history.json")

    matrix = np.asarray(metrics["confusion_matrix"], dtype=int)
    with (args.output_dir / "confusion_matrix.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["real/pred"] + labels)
        for label, row in zip(labels, matrix, strict=True):
            writer.writerow([label] + row.tolist())
    plot_confusion(matrix, labels, args.assets_dir / "confusion_matrix.png")
    print(json.dumps(metrics, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
