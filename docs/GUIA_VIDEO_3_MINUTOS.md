# Guion demostrativo de 3 minutos

## 0:00-0:20 - Presentación

“Mi nombre es Javier Samael Valdivia Arce. Presento EcoVision RNA, una aplicación web que utiliza una red neuronal convolucional para clasificar residuos en tres categorías: cartón, metal o lata, y plástico o botella.”

## 0:20-0:45 - Problema y objetivo

“La separación incorrecta dificulta el reciclaje. El objetivo académico es demostrar cómo una fotografía puede convertirse en una predicción mediante aprendizaje por transferencia, sin afirmar que el sistema reemplaza la normativa municipal.”

## 0:45-1:20 - Tecnología

Mostrar brevemente el repositorio y decir:

“La solución está programada en Python. Utiliza TensorFlow y MobileNetV2, preentrenada en ImageNet, como extractor de características; luego se adapta una salida de tres clases usando imágenes de TrashNet. Streamlit proporciona la interfaz web.”

## 1:20-2:15 - Demostración

1. Abrir la aplicación.
2. Elegir una muestra de cartón y mostrar la predicción.
3. Cargar una fotografía propia de botella o lata.
4. Explicar las tres probabilidades y el umbral de confianza.
5. Mostrar la recomendación ambiental.

Texto sugerido:

“La red no responde solamente con una etiqueta: muestra las probabilidades completas. Si la confianza queda por debajo del umbral, EcoVision informa que el resultado es incierto y solicita una mejor fotografía.”

## 2:15-2:45 - Evaluación y calidad

Abrir “Modelo y métricas”:

“El modelo se evaluó con un conjunto de prueba separado. El repositorio conserva la matriz de confusión, las métricas por clase, el código de entrenamiento, pruebas automáticas y documentación reproducible.”

## 2:45-3:00 - Cierre

“EcoVision RNA demuestra de forma práctica el ciclo completo de una RNA: datos, entrenamiento, evaluación, despliegue e interacción con el usuario. El código está publicado en GitHub y la aplicación puede ejecutarse en Streamlit Community Cloud.”

## Lista de grabación

- Resolución mínima: 1280 x 720.
- Audio claro y sin música dominante.
- Cursor visible; aumentar zoom del navegador si hace falta.
- Duración final: entre 2 y 5 minutos.
- Revisar que no aparezcan contraseñas ni datos personales.
- Subir a YouTube como “No listado” o a Drive con acceso mediante enlace.

