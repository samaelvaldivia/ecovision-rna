# ♻️ EcoVision RNA

**Aplicación web de clasificación educativa de residuos mediante Redes Neuronales Artificiales.**

Autor: **Javier Samael Valdivia Arce** · Ingeniería de Sistemas · 2026

EcoVision RNA recibe una fotografía y estima si el objeto corresponde a **cartón**, **metal/lata** o **plástico/botella**. La solución recorre el ciclo completo de aprendizaje profundo: preparación de datos, aprendizaje por transferencia con MobileNetV2, evaluación, serialización del modelo y despliegue web con Streamlit.

## Características

- Modelo MobileNetV2 preentrenado en ImageNet y adaptado a tres clases.
- Interfaz web clara para subir JPG, PNG o WEBP.
- Validación de tamaño, integridad, formato y resolución.
- Probabilidades completas, no solo una etiqueta.
- Umbral de incertidumbre configurable.
- Recomendaciones educativas por categoría.
- Métricas por clase y matriz de confusión.
- Script reproducible, cuaderno Colab, pruebas y GitHub Actions.
- Dockerfile para ejecución portable.

## Resultado obtenido

La ejecución incluida en este repositorio se evaluó con **196 imágenes nunca usadas para ajustar el modelo**:

| Métrica | Resultado |
|---|---:|
| Exactitud de prueba | **92,35%** |
| Macro F1 | **92,50%** |
| F1 cartón | 96,61% |
| F1 metal/lata | 89,60% |
| F1 plástico/botella | 91,28% |
| Parámetros | 414.051 |

Los resultados completos y la matriz de confusión están en `models/metrics.json` y `assets/confusion_matrix.png`.

## Arquitectura

```mermaid
flowchart LR
  A[Fotografía] --> B[Validación y encuadre]
  B --> C[160 x 160 RGB]
  C --> D[Normalización]
  D --> E[MobileNetV2]
  E --> F[Global Average Pooling]
  F --> G[Dropout]
  G --> H[Softmax: 3 clases]
  H --> I[Probabilidades y umbral]
  I --> J[Resultado y recomendación]
```

## Inicio rápido

Requiere Python 3.12.

```bash
python -m venv .venv
```

Activa el entorno:

```bash
# Windows
.venv\Scripts\activate

# Linux/macOS
source .venv/bin/activate
```

Instala y ejecuta:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

Abre `http://localhost:8501`.

## Entrenamiento reproducible

El ZIP ya contiene el modelo final. Para volver a entrenarlo:

```bash
pip install -r requirements-dev.txt
python training/train_mobilenetv2.py --epochs 10 --fine-tune-epochs 3
```

El script descarga TrashNet desde su repositorio oficial, selecciona `cardboard`, `metal` y `plastic`, crea una división 70/15/15, entrena, evalúa y actualiza:

- `models/ecovision_mobilenetv2.keras`
- `models/labels.json`
- `models/metrics.json`
- `models/confusion_matrix.csv`
- `assets/confusion_matrix.png`

## Pruebas y calidad

```bash
pytest
ruff check .
python scripts/check_project.py
```

## Publicación en GitHub

```bash
git init
git branch -M main
git add .
git commit -m "Proyecto final EcoVision RNA"
git remote add origin https://github.com/samaelvaldivia/ecovision-rna.git
git push -u origin main
```

## Despliegue en Streamlit Community Cloud

1. Publica el repositorio en GitHub.
2. Entra en https://share.streamlit.io.
3. Selecciona repositorio, rama `main` y archivo `app.py`.
4. Elige Python 3.12 y despliega.
5. Copia la URL pública en `docs/ENTREGA_MOODLE.txt`.

Streamlit instalará las dependencias declaradas en `requirements.txt`.

## Video de 2 a 5 minutos

El guion listo para grabar está en `docs/GUIA_VIDEO_3_MINUTOS.md`. Debe mostrar:

1. Problema y objetivo.
2. Arquitectura MobileNetV2.
3. Clasificación de al menos dos imágenes.
4. Probabilidades y umbral de incertidumbre.
5. Métricas y conclusión.

## Estructura

```text
EcoVision_RNA_GitHub/
├── app.py
├── src/                    # inferencia, configuración y recomendaciones
├── models/                 # modelo, etiquetas y métricas finales
├── training/               # entrenamiento Python y cuaderno Colab
├── samples/                # imágenes para demostración
├── tests/                  # pruebas automáticas
├── scripts/                # verificación integral
├── assets/                 # logo y matriz de confusión
├── docs/                   # guías breves de GitHub, video y Moodle
├── output/pdf/             # manual técnico ilustrado de 18 páginas
├── .github/workflows/      # integración continua
├── requirements.txt
└── Dockerfile
```

## Limitaciones

Este es un proyecto académico de tres clases. TrashNet contiene fondos relativamente simples; el rendimiento puede disminuir con fondos complejos, residuos deformados, varios objetos o condiciones de iluminación distintas. La salida no sustituye la normativa local de reciclaje.

## Fuentes principales

- TensorFlow: https://www.tensorflow.org/tutorials/images/transfer_learning
- Keras MobileNetV2: https://keras.io/api/applications/mobilenet/
- Streamlit: https://docs.streamlit.io/deploy/streamlit-community-cloud
- TrashNet: https://github.com/garythung/trashnet

## Licencia

Código propio bajo licencia MIT. El conjunto TrashNet pertenece a sus autores y debe citarse conforme a su repositorio.
