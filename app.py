"""Aplicación web de EcoVision RNA."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from src.config import (
    COLORS,
    CONFUSION_MATRIX_PATH,
    DEFAULT_CONFIDENCE_THRESHOLD,
    DISPLAY_NAMES,
    LABELS_PATH,
    METRICS_PATH,
    MODEL_PATH,
    SAMPLES_DIR,
)
from src.inference import ImageValidationError, image_from_bytes, load_json, load_labels, predict
from src.recommendations import recommendation_for

st.set_page_config(
    page_title="EcoVision RNA",
    page_icon="♻️",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_resource(show_spinner="Cargando la red neuronal...")
def load_model(path: Path):
    import tensorflow as tf

    return tf.keras.models.load_model(path, compile=False)


def percent(value: float) -> str:
    return f"{value * 100:.1f}%"


def sample_files() -> list[Path]:
    if not SAMPLES_DIR.exists():
        return []
    return sorted(path for path in SAMPLES_DIR.iterdir() if path.suffix.lower() in {".jpg", ".png"})


def render_header() -> None:
    st.markdown(
        """
        <style>
          .block-container {padding-top: 1.6rem; padding-bottom: 3rem;}
          .hero {padding: 1.3rem 1.5rem; border-radius: 18px; background: linear-gradient(120deg,#073b36,#0f766e 62%,#22c55e); color:white; margin-bottom:1.2rem;}
          .hero h1 {margin:0; font-size:2.15rem; color:white;}
          .hero p {margin:.35rem 0 0; font-size:1.02rem; opacity:.92;}
          .result-card {border:1px solid #cfe5df; border-radius:16px; padding:1.1rem 1.2rem; background:white; box-shadow:0 6px 20px rgba(15,118,110,.08);}
          .small-note {font-size:.86rem; color:#52635f;}
        </style>
        <div class="hero">
          <h1>♻️ EcoVision RNA</h1>
          <p>Clasificación educativa de cartón, metal/lata y plástico/botella mediante MobileNetV2.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


render_header()

if not MODEL_PATH.exists() or not LABELS_PATH.exists():
    st.error("No se encontró el modelo final. Ejecuta el entrenamiento antes de iniciar la aplicación.")
    st.code("python training/train_mobilenetv2.py\nstreamlit run app.py", language="bash")
    st.stop()

labels = load_labels(LABELS_PATH)
metrics = load_json(METRICS_PATH)
model = load_model(MODEL_PATH)

with st.sidebar:
    st.image("assets/logo.svg", width="stretch")
    st.subheader("Control de confianza")
    threshold = st.slider(
        "Umbral mínimo",
        min_value=0.50,
        max_value=0.90,
        value=DEFAULT_CONFIDENCE_THRESHOLD,
        step=0.05,
        help="Por debajo del umbral la aplicación informa incertidumbre en lugar de presentar una respuesta absoluta.",
    )
    st.caption("Modelo: MobileNetV2 0.35 · entrada 160 × 160 px")
    if metrics:
        st.metric("Exactitud de prueba", percent(float(metrics.get("test_accuracy", 0))))
        st.metric("Macro F1", percent(float(metrics.get("macro_f1", 0))))
    st.divider()
    st.caption("Proyecto académico de Javier Samael Valdivia Arce · 2026")

tab_predict, tab_model, tab_about = st.tabs(["Clasificar", "Modelo y métricas", "Cómo funciona"])

with tab_predict:
    left, right = st.columns([1.02, 0.98], gap="large")
    with left:
        st.subheader("1. Selecciona una imagen")
        uploaded = st.file_uploader(
            "Fotografía del residuo",
            type=["jpg", "jpeg", "png", "webp"],
            help="Máximo 10 MB. Para mejores resultados usa un objeto principal, buena luz y fondo simple.",
        )
        samples = sample_files()
        sample_name = st.selectbox(
            "O utiliza una muestra incluida",
            ["Ninguna"] + [path.name for path in samples],
        )

        data = None
        source_name = None
        if uploaded is not None:
            data = uploaded.getvalue()
            source_name = uploaded.name
        elif sample_name != "Ninguna":
            sample_path = SAMPLES_DIR / sample_name
            data = sample_path.read_bytes()
            source_name = sample_name

        image = None
        if data is not None:
            try:
                image = image_from_bytes(data)
                st.image(image, caption=f"Entrada: {source_name}", width="stretch")
            except ImageValidationError as exc:
                st.error(str(exc))

    with right:
        st.subheader("2. Resultado de la red neuronal")
        if image is None:
            st.info("Carga una fotografía o elige una muestra para comenzar.")
        else:
            with st.spinner("Analizando patrones visuales..."):
                result = predict(model, image, labels, threshold)

            recommendation = recommendation_for(result.label)
            if result.is_uncertain:
                st.warning(
                    f"Resultado incierto: la mayor probabilidad fue {percent(result.confidence)}. "
                    "Prueba otra fotografía con mejor luz o fondo más simple."
                )
            else:
                st.success(
                    f"{recommendation['icon']} Clasificación: {recommendation['title']} "
                    f"({percent(result.confidence)} de confianza)"
                )

            st.markdown(
                f"""
                <div class="result-card">
                  <strong>Acción sugerida:</strong> {recommendation['action']}<br>
                  <span class="small-note">{recommendation['note']}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.write("")
            chart = pd.DataFrame(
                {
                    "Clase": [DISPLAY_NAMES.get(label, label) for label in labels],
                    "Probabilidad": [result.probabilities[label] for label in labels],
                    "Color": [COLORS.get(label, "#0f766e") for label in labels],
                }
            ).set_index("Clase")
            st.bar_chart(chart[["Probabilidad"]], horizontal=True)
            st.dataframe(
                chart[["Probabilidad"]].map(percent),
                width="stretch",
                column_config={"Probabilidad": st.column_config.TextColumn("Probabilidad")},
            )

with tab_model:
    st.subheader("Arquitectura y evaluación")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Clases", len(labels))
    c2.metric("Tamaño de entrada", "160 × 160")
    c3.metric("Exactitud", percent(float(metrics.get("test_accuracy", 0))))
    c4.metric("Macro F1", percent(float(metrics.get("macro_f1", 0))))
    st.markdown(
        "MobileNetV2, preentrenada en ImageNet, funciona como extractor de características. "
        "La cabeza de clasificación fue adaptada a tres clases de TrashNet. El modelo incluye "
        "aumento de datos, reescalado, promedio global, dropout y una salida softmax."
    )
    per_class = metrics.get("per_class", {})
    if per_class:
        table = pd.DataFrame(per_class).T.rename_axis("Clase")
        table.index = [DISPLAY_NAMES.get(i, i) for i in table.index]
        st.dataframe(table, width="stretch")
    if CONFUSION_MATRIX_PATH.exists():
        st.image(str(CONFUSION_MATRIX_PATH), caption="Matriz de confusión del conjunto de prueba", width="stretch")
    with st.expander("Limitaciones y uso responsable"):
        st.markdown(
            "- Es una demostración académica de tres clases, no un sistema industrial.\n"
            "- El conjunto TrashNet usa fondos relativamente simples; fotografías reales pueden variar.\n"
            "- La clase metal se presenta como metal/lata y la clase plástico como plástico/botella.\n"
            "- Una probabilidad alta no reemplaza la normativa municipal de reciclaje.\n"
            "- El umbral de incertidumbre evita convertir toda salida en una afirmación categórica."
        )

with tab_about:
    st.subheader("Flujo de funcionamiento")
    st.markdown(
        """
        1. **Entrada:** el usuario carga una imagen JPG, PNG o WEBP.
        2. **Validación:** se comprueba formato, tamaño, integridad y resolución.
        3. **Preprocesamiento:** se corrige orientación, se convierte a RGB, se encuadra sin deformar y se redimensiona.
        4. **RNA:** MobileNetV2 extrae rasgos y la capa softmax calcula tres probabilidades.
        5. **Decisión:** se selecciona la clase más probable y se compara con el umbral.
        6. **Explicación:** se muestran las probabilidades completas, la confianza y una recomendación educativa.
        """
    )
    st.info("Consulta README.md y el manual PDF del repositorio para instalación, GitHub, Streamlit y grabación del video.")

