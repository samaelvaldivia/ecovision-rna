# Ficha del conjunto de datos

## Fuente

EcoVision utiliza tres categorías del conjunto **TrashNet**, creado por Gary Thung y Mindy Yang para un proyecto de Stanford CS229.

Repositorio original: https://github.com/garythung/trashnet

## Clases utilizadas

| Carpeta TrashNet | Etiqueta EcoVision | Cantidad original aproximada |
|---|---|---:|
| `cardboard` | `carton` | 403 |
| `metal` | `metal` | 410 |
| `plastic` | `plastico` | 482 |

El programa realiza una partición determinista por clase: 70% entrenamiento, 15% validación y 15% prueba, con semilla 42.

## Decisiones de alcance

- “Metal/lata” es una presentación comprensible de la clase `metal`; no todas sus imágenes son latas.
- “Plástico/botella” representa `plastic`; no todas sus imágenes son botellas.
- TrashNet fue fotografiado principalmente con fondos sencillos. Por ello, la generalización a calles, basureros o fondos complejos debe evaluarse con datos adicionales.
- El conjunto completo no se incluye en el repositorio final para evitar duplicación y peso innecesario. El script de entrenamiento lo descarga desde la fuente.

## Licencia y atribución

La fuente original se distribuye con licencia MIT. Toda reutilización debe conservar la atribución correspondiente.

Las seis imágenes de `samples/` proceden de la partición de prueba creada desde TrashNet y se incluyen exclusivamente como material demostrativo con la misma atribución.
