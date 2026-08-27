# Model Card - EcoVision RNA v1.0

## Resumen

Clasificador educativo de imágenes con tres salidas: `carton`, `metal` y `plastico`. Se basa en MobileNetV2 con aprendizaje por transferencia y una cabeza softmax.

## Uso previsto

- Demostración universitaria del funcionamiento de una RNA convolucional.
- Clasificación exploratoria de una fotografía con un objeto principal.
- Enseñanza del ciclo datos-entrenamiento-evaluación-despliegue.

## Usos no previstos

- Decisiones industriales automatizadas.
- Identificación de residuos peligrosos, médicos o químicos.
- Sustitución de normas municipales o inspección humana.
- Clasificación fuera de las tres categorías entrenadas.

## Datos y evaluación

- Fuente: TrashNet.
- Clases: cardboard, metal, plastic.
- División: 70/15/15 por clase; semilla 42.
- Arquitectura: MobileNetV2 `alpha=0.35`, entrada 160 × 160, 414.051 parámetros.
- Evaluación: 196 imágenes de prueba no usadas durante el ajuste.
- Exactitud de prueba: **0,9235**.
- Macro F1: **0,9250**.
- F1 por clase: cartón 0,9661; metal 0,8960; plástico 0,9128.
- Matriz de confusión y resultados completos: `models/metrics.json` y `assets/confusion_matrix.png`.

Las métricas describen esta partición de TrashNet. No demuestran el mismo rendimiento con fotografías de otra distribución.

## Mitigaciones

- Umbral configurable de incertidumbre.
- Visualización de todas las probabilidades.
- Validación de archivos y dimensiones.
- Advertencias explícitas sobre alcance y generalización.
- Código de entrenamiento y evaluación reproducible.
