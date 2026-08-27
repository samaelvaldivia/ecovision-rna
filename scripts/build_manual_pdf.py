"""Genera el manual técnico ilustrado de EcoVision RNA en PDF."""

from __future__ import annotations

import json
from pathlib import Path

from reportlab.graphics.charts.lineplots import LinePlot
from reportlab.graphics.shapes import Circle, Drawing, Line, Rect, String
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.fonts import addMapping
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    HRFlowable,
    Image,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "output" / "pdf" / "Manual_EcoVision_RNA_GitHub_Javier_Valdivia.pdf"
METRICS = json.loads((ROOT / "models" / "metrics.json").read_text(encoding="utf-8"))
HISTORY = json.loads((ROOT / "models" / "training_history.json").read_text(encoding="utf-8"))

PAGE_W, PAGE_H = letter
MARGIN_X = 17 * mm
MARGIN_TOP = 18 * mm
MARGIN_BOTTOM = 17 * mm

INK = colors.HexColor("#17312D")
MUTED = colors.HexColor("#58706B")
GREEN = colors.HexColor("#0F766E")
GREEN_DARK = colors.HexColor("#073B36")
LIME = colors.HexColor("#22C55E")
PALE = colors.HexColor("#EAF7F2")
PALE_BLUE = colors.HexColor("#EAF6FB")
PALE_AMBER = colors.HexColor("#FFF6DB")
LINE_COLOR = colors.HexColor("#CFE2DC")
WHITE = colors.white


def register_fonts() -> None:
    base = Path("/usr/share/fonts/truetype/dejavu")
    pdfmetrics.registerFont(TTFont("DejaVu", str(base / "DejaVuSans.ttf")))
    pdfmetrics.registerFont(TTFont("DejaVu-Bold", str(base / "DejaVuSans-Bold.ttf")))
    pdfmetrics.registerFont(TTFont("DejaVu-Mono", str(base / "DejaVuSansMono.ttf")))
    addMapping("DejaVu", 0, 0, "DejaVu")
    addMapping("DejaVu", 1, 0, "DejaVu-Bold")


register_fonts()

styles = getSampleStyleSheet()
BODY = ParagraphStyle(
    "Body",
    fontName="DejaVu",
    fontSize=8.6,
    leading=12.4,
    textColor=INK,
    spaceAfter=5,
)
SMALL = ParagraphStyle(
    "Small",
    parent=BODY,
    fontSize=7.4,
    leading=10.1,
    textColor=MUTED,
    spaceAfter=3,
)
TITLE = ParagraphStyle(
    "Title",
    fontName="DejaVu-Bold",
    fontSize=23,
    leading=27,
    textColor=GREEN_DARK,
    spaceAfter=8,
)
H1 = ParagraphStyle(
    "H1",
    fontName="DejaVu-Bold",
    fontSize=17.5,
    leading=21,
    textColor=GREEN_DARK,
    spaceAfter=8,
)
H2 = ParagraphStyle(
    "H2",
    fontName="DejaVu-Bold",
    fontSize=11,
    leading=14,
    textColor=GREEN,
    spaceBefore=5,
    spaceAfter=4,
)
H3 = ParagraphStyle(
    "H3",
    fontName="DejaVu-Bold",
    fontSize=8.8,
    leading=11,
    textColor=INK,
    spaceAfter=2,
)
BULLET = ParagraphStyle(
    "Bullet",
    parent=BODY,
    leftIndent=10,
    firstLineIndent=-7,
    bulletIndent=0,
    spaceAfter=3,
)
CODE = ParagraphStyle(
    "Code",
    fontName="DejaVu-Mono",
    fontSize=7.1,
    leading=9.6,
    textColor=colors.HexColor("#E6FFFA"),
    backColor=GREEN_DARK,
    borderPadding=(7, 8, 7, 8),
    borderRadius=5,
    spaceBefore=4,
    spaceAfter=7,
)
CAPTION = ParagraphStyle(
    "Caption",
    parent=SMALL,
    alignment=TA_CENTER,
    fontSize=7,
    leading=9,
    spaceBefore=3,
)
REF = ParagraphStyle(
    "Ref",
    parent=SMALL,
    fontSize=6.8,
    leading=9.2,
    leftIndent=10,
    firstLineIndent=-10,
    spaceAfter=3,
)


def para(text: str, style: ParagraphStyle = BODY) -> Paragraph:
    return Paragraph(text, style)


def bullet(text: str) -> Paragraph:
    return Paragraph(f"• {text}", BULLET)


def code(text: str) -> Paragraph:
    safe = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\n", "<br/>")
    return Paragraph(safe, CODE)


def rule() -> HRFlowable:
    return HRFlowable(width="100%", thickness=0.7, color=LINE_COLOR, spaceBefore=4, spaceAfter=7)


def section(number: str, title: str, subtitle: str) -> list:
    return [
        para(f"{number}  {title}", H1),
        para(subtitle, ParagraphStyle("Sub", parent=BODY, fontSize=9.2, leading=13, textColor=MUTED)),
        rule(),
    ]


def callout(title: str, text: str, tone: str = "green") -> Table:
    palette = {
        "green": (PALE, GREEN),
        "blue": (PALE_BLUE, colors.HexColor("#0284C7")),
        "amber": (PALE_AMBER, colors.HexColor("#B7791F")),
    }
    background, accent = palette[tone]
    table = Table(
        [[para(title, H3), para(text, BODY)]],
        colWidths=[37 * mm, 127 * mm],
        hAlign="LEFT",
    )
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), background),
                ("BOX", (0, 0), (-1, -1), 0.7, accent),
                ("LINEBEFORE", (0, 0), (0, -1), 4, accent),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    return table


def styled_table(data: list[list], widths: list[float], header: bool = True, small: bool = False) -> Table:
    header_style = ParagraphStyle(
        "TableHeader",
        parent=H3,
        textColor=WHITE,
        fontSize=8.1 if small else 8.6,
        leading=10.2,
    )
    converted = []
    for row_index, row in enumerate(data):
        converted.append(
            [
                cell
                if hasattr(cell, "wrap")
                else para(str(cell), header_style if header and row_index == 0 else (SMALL if small else BODY))
                for cell in row
            ]
        )
    table = Table(converted, colWidths=widths, repeatRows=1 if header else 0, hAlign="LEFT")
    commands = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.45, LINE_COLOR),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("ROWBACKGROUNDS", (0, 1 if header else 0), (-1, -1), [WHITE, colors.HexColor("#F7FAF9")]),
    ]
    if header:
        commands += [
            ("BACKGROUND", (0, 0), (-1, 0), GREEN_DARK),
            ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
        ]
    table.setStyle(TableStyle(commands))
    return table


def metric_cards() -> Table:
    values = [
        ("92,35 %", "Exactitud de prueba"),
        ("92,50 %", "Macro F1"),
        ("196", "Imágenes de prueba"),
        ("414.051", "Parámetros"),
    ]
    cells = []
    for value, label in values:
        cells.append(
            Table(
                [
                    [para(value, ParagraphStyle("Metric", parent=H1, alignment=TA_CENTER, fontSize=16, textColor=GREEN))],
                    [para(label, ParagraphStyle("MetricLabel", parent=SMALL, alignment=TA_CENTER))],
                ],
                colWidths=[40 * mm],
            )
        )
    table = Table([cells], colWidths=[42 * mm] * 4)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), PALE),
                ("BOX", (0, 0), (-1, -1), 0.7, LINE_COLOR),
                ("INNERGRID", (0, 0), (-1, -1), 0.7, LINE_COLOR),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    return table


def architecture_drawing() -> Drawing:
    drawing = Drawing(470, 150)
    labels = [
        ("Imagen", "JPG / PNG"),
        ("Validación", "formato y tamaño"),
        ("160 x 160", "RGB + margen"),
        ("MobileNetV2", "rasgos visuales"),
        ("Softmax", "3 probabilidades"),
        ("Interfaz", "resultado + guía"),
    ]
    box_w, box_h, y = 66, 52, 52
    start_x, gap = 3, 13
    for index, (top, bottom) in enumerate(labels):
        x = start_x + index * (box_w + gap)
        fill = GREEN_DARK if index in {0, 3, 5} else PALE
        text = WHITE if index in {0, 3, 5} else INK
        drawing.add(Rect(x, y, box_w, box_h, 6, 6, fillColor=fill, strokeColor=GREEN, strokeWidth=0.8))
        drawing.add(String(x + box_w / 2, y + 31, top, textAnchor="middle", fontName="DejaVu-Bold", fontSize=7.4, fillColor=text))
        drawing.add(String(x + box_w / 2, y + 17, bottom, textAnchor="middle", fontName="DejaVu", fontSize=5.8, fillColor=text))
        if index < len(labels) - 1:
            x1 = x + box_w + 2
            x2 = x + box_w + gap - 2
            drawing.add(Line(x1, y + 26, x2, y + 26, strokeColor=GREEN, strokeWidth=1.5))
            drawing.add(Line(x2 - 4, y + 29, x2, y + 26, strokeColor=GREEN, strokeWidth=1.5))
            drawing.add(Line(x2 - 4, y + 23, x2, y + 26, strokeColor=GREEN, strokeWidth=1.5))
    drawing.add(String(235, 126, "Flujo completo: de la fotografía a una salida interpretable", textAnchor="middle", fontName="DejaVu-Bold", fontSize=10, fillColor=GREEN_DARK))
    return drawing


def training_chart() -> Drawing:
    width, height = 470, 225
    drawing = Drawing(width, height)
    plot = LinePlot()
    plot.x = 45
    plot.y = 38
    plot.width = 385
    plot.height = 145
    train = [(i + 1, v * 100) for i, v in enumerate(HISTORY["accuracy"])]
    val = [(i + 1, v * 100) for i, v in enumerate(HISTORY["val_accuracy"])]
    plot.data = [train, val]
    plot.lines[0].strokeColor = GREEN
    plot.lines[0].strokeWidth = 2.3
    plot.lines[1].strokeColor = colors.HexColor("#0284C7")
    plot.lines[1].strokeWidth = 2.3
    plot.lines[0].symbol = Circle(0, 0, 2.2, fillColor=GREEN, strokeColor=GREEN)
    plot.lines[1].symbol = Circle(0, 0, 2.2, fillColor=colors.HexColor("#0284C7"), strokeColor=colors.HexColor("#0284C7"))
    plot.xValueAxis.valueMin = 1
    plot.xValueAxis.valueMax = len(train)
    plot.xValueAxis.valueStep = 1
    plot.yValueAxis.valueMin = 60
    plot.yValueAxis.valueMax = 100
    plot.yValueAxis.valueStep = 10
    plot.xValueAxis.labelTextFormat = "%d"
    plot.yValueAxis.labelTextFormat = "%d%%"
    plot.xValueAxis.labels.fontName = "DejaVu"
    plot.yValueAxis.labels.fontName = "DejaVu"
    plot.xValueAxis.labels.fontSize = 7
    plot.yValueAxis.labels.fontSize = 7
    drawing.add(plot)
    drawing.add(String(235, 207, "Evolución de la exactitud durante el entrenamiento", textAnchor="middle", fontName="DejaVu-Bold", fontSize=10, fillColor=GREEN_DARK))
    drawing.add(Line(96, 18, 125, 18, strokeColor=GREEN, strokeWidth=2.3))
    drawing.add(String(132, 15, "Entrenamiento", fontName="DejaVu", fontSize=7, fillColor=INK))
    drawing.add(Line(250, 18, 279, 18, strokeColor=colors.HexColor("#0284C7"), strokeWidth=2.3))
    drawing.add(String(286, 15, "Validación", fontName="DejaVu", fontSize=7, fillColor=INK))
    return drawing


def two_columns(left: list, right: list, widths=(82 * mm, 82 * mm)) -> Table:
    table = Table([[left, right]], colWidths=list(widths), hAlign="LEFT")
    table.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (0, -1), 0),
                ("RIGHTPADDING", (0, 0), (0, -1), 6),
                ("LEFTPADDING", (1, 0), (1, -1), 6),
                ("RIGHTPADDING", (1, 0), (1, -1), 0),
            ]
        )
    )
    return table


def page_decor(canvas, doc) -> None:
    page = canvas.getPageNumber()
    canvas.saveState()
    canvas.setFillColor(GREEN_DARK)
    canvas.rect(0, PAGE_H - 8 * mm, PAGE_W, 8 * mm, stroke=0, fill=1)
    canvas.setFillColor(WHITE)
    canvas.setFont("DejaVu-Bold", 7.4)
    canvas.drawString(MARGIN_X, PAGE_H - 5.3 * mm, "ECOVISION RNA · MANUAL TÉCNICO")
    canvas.drawRightString(PAGE_W - MARGIN_X, PAGE_H - 5.3 * mm, "Javier Samael Valdivia Arce · 2026")
    canvas.setStrokeColor(LINE_COLOR)
    canvas.line(MARGIN_X, 13 * mm, PAGE_W - MARGIN_X, 13 * mm)
    canvas.setFillColor(MUTED)
    canvas.setFont("DejaVu", 7)
    canvas.drawString(MARGIN_X, 8.5 * mm, "Proyecto académico de Redes Neuronales Artificiales")
    canvas.drawRightString(PAGE_W - MARGIN_X, 8.5 * mm, f"Página {page} de 18")
    canvas.restoreState()


class ManualDocTemplate(BaseDocTemplate):
    def __init__(self, filename: str):
        super().__init__(
            filename,
            pagesize=letter,
            rightMargin=MARGIN_X,
            leftMargin=MARGIN_X,
            topMargin=MARGIN_TOP,
            bottomMargin=MARGIN_BOTTOM,
            title="Manual técnico EcoVision RNA",
            author="Javier Samael Valdivia Arce",
            subject="Clasificador de residuos con MobileNetV2 y Streamlit",
        )
        frame = Frame(
            MARGIN_X,
            MARGIN_BOTTOM,
            PAGE_W - 2 * MARGIN_X,
            PAGE_H - MARGIN_TOP - MARGIN_BOTTOM,
            id="normal",
            leftPadding=0,
            rightPadding=0,
            topPadding=0,
            bottomPadding=0,
        )
        self.addPageTemplates(PageTemplate(id="manual", frames=[frame], onPage=page_decor))


def cover(story: list) -> None:
    story += [Spacer(1, 22 * mm)]
    band = Table(
        [[para("PROYECTO COMPLETO · LISTO PARA GITHUB Y STREAMLIT", ParagraphStyle("CoverTag", parent=H3, textColor=WHITE, alignment=TA_CENTER))]],
        colWidths=[164 * mm],
    )
    band.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), GREEN), ("BOX", (0, 0), (-1, -1), 0, GREEN), ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
    story += [band, Spacer(1, 13 * mm)]
    story += [
        para("EcoVision RNA", ParagraphStyle("CoverTitle", parent=TITLE, fontSize=34, leading=38, alignment=TA_CENTER)),
        para("Clasificación inteligente de residuos con redes neuronales", ParagraphStyle("CoverSub", parent=BODY, fontSize=14, leading=19, alignment=TA_CENTER, textColor=GREEN)),
        Spacer(1, 9 * mm),
        architecture_drawing(),
        Spacer(1, 6 * mm),
        callout(
            "Resultado verificado",
            "Modelo MobileNetV2 entrenado, archivo Keras incluido, 92,35 % de exactitud en 196 imágenes de prueba y una interfaz Streamlit funcional.",
        ),
        Spacer(1, 10 * mm),
        styled_table(
            [
                ["Autor", "Javier Samael Valdivia Arce"],
                ["Área", "Ingeniería de Sistemas · Redes Neuronales Artificiales"],
                ["Versión", "1.0 · agosto de 2026"],
                ["Entregables", "Repositorio GitHub, aplicación, modelo, entrenamiento, pruebas, manual y guion de video"],
            ],
            [38 * mm, 126 * mm],
            header=False,
        ),
        Spacer(1, 10 * mm),
        para("Manual de instalación, funcionamiento, publicación, evaluación y entrega académica", ParagraphStyle("CoverFoot", parent=BODY, alignment=TA_CENTER, textColor=MUTED, fontSize=9)),
        PageBreak(),
    ]


def build_story() -> list:
    story: list = []
    cover(story)

    # 2. Resumen y cumplimiento
    story += section("01", "Resumen ejecutivo", "Qué se construyó, cómo responde a la consigna y qué evidencia incluye.")
    story += [metric_cards(), Spacer(1, 6)]
    story += [
        para("EcoVision RNA es una aplicación web que identifica tres categorías de residuos - cartón, metal/lata y plástico/botella - a partir de una fotografía. La red neuronal usa aprendizaje por transferencia con MobileNetV2 y entrega probabilidades completas, un indicador de incertidumbre y una recomendación educativa."),
        para("La solución incluye el ciclo completo esperado en una práctica de RNA: datos, partición reproducible, preprocesamiento, entrenamiento, ajuste fino, evaluación con datos separados, exportación del modelo, inferencia, interfaz, pruebas, automatización y documentación."),
        para("Correspondencia con los criterios de evaluación", H2),
        styled_table(
            [
                ["Criterio", "Evidencia concreta en el repositorio"],
                ["Calidad del desarrollo · 40 %", "Modelo real, validación de imágenes, probabilidades, umbral, métricas, pruebas, CI y Docker."],
                ["Explicación en video · 30 %", "Guion cronometrado de 3 minutos y demostración con muestras incluidas."],
                ["Cumplimiento · 20 %", "Plantilla de enlace para Moodle, instrucciones de YouTube/Drive y lista de verificación."],
                ["Originalidad · 10 %", "Tema ambiental, interfaz personalizada, recomendaciones y tratamiento explícito de incertidumbre."],
            ],
            [48 * mm, 116 * mm],
            small=True,
        ),
        Spacer(1, 6),
        callout("Punto esencial", "La exactitud no se estimó con las mismas imágenes usadas para ajustar los pesos. Se informa sobre un conjunto de prueba independiente de 196 imágenes.", "blue"),
        para("Contenido del ZIP", H2),
        bullet("Código de la app, módulos de inferencia y configuración."),
        bullet("Modelo <font name='DejaVu-Mono'>.keras</font>, etiquetas, historial, métricas y matriz de confusión."),
        bullet("Script reproducible, cuaderno Google Colab y seis imágenes de demostración."),
        bullet("README, manuales breves, pruebas, GitHub Actions, Dockerfile y licencia MIT."),
        PageBreak(),
    ]

    # 3. Problema y objetivos
    story += section("02", "Problema, alcance y objetivos", "Definición académica del caso de uso antes de elegir el modelo.")
    story += [
        para("Problema", H2),
        para("La separación incorrecta de residuos reduce la calidad del reciclaje. Una fotografía contiene variaciones de color, textura, forma, posición e iluminación; por eso, reglas manuales simples no suelen generalizar bien. Una red neuronal convolucional puede aprender representaciones visuales útiles a partir de ejemplos etiquetados."),
        callout("Pregunta de investigación", "¿Puede un modelo compacto, preentrenado y ajustado con TrashNet distinguir cartón, metal y plástico con suficiente precisión para una demostración web educativa?", "green"),
        para("Objetivo general", H2),
        para("Desarrollar y documentar una aplicación de RNA capaz de clasificar imágenes de residuos en tres categorías, mostrar el nivel de confianza y ejecutarse localmente o en la nube."),
        para("Objetivos específicos", H2),
        bullet("Preparar un subconjunto de TrashNet y dividirlo de forma determinista en entrenamiento, validación y prueba."),
        bullet("Adaptar MobileNetV2 mediante aprendizaje por transferencia y ajuste fino controlado."),
        bullet("Medir exactitud, precisión, recall, F1 y matriz de confusión sobre datos no usados en el ajuste."),
        bullet("Construir una interfaz Streamlit comprensible, con validación, incertidumbre y recomendaciones."),
        bullet("Entregar un repositorio reproducible, verificable y listo para publicar en GitHub."),
        para("Alcance y exclusiones", H2),
        styled_table(
            [
                ["Incluye", "No incluye"],
                ["Una imagen con un residuo principal", "Detección de múltiples objetos o segmentación"],
                ["Tres categorías académicas", "Todas las normas municipales o residuos peligrosos"],
                ["Inferencia orientativa", "Certificación industrial o decisión ambiental vinculante"],
                ["Fotografías JPG/PNG/WEBP", "Video en tiempo real o cámara móvil nativa"],
            ],
            [82 * mm, 82 * mm],
        ),
        para("Criterio de éxito", H2),
        para("Se considera un prototipo satisfactorio si la aplicación carga el modelo sin errores, valida archivos, produce tres probabilidades coherentes, supera un desempeño base razonable y puede explicarse de forma reproducible en un video de 2 a 5 minutos."),
        PageBreak(),
    ]

    # 4. Teoría
    story += section("03", "Fundamentos de RNA y CNN", "Conceptos necesarios para explicar qué aprende el sistema sin convertir la presentación en una caja negra.")
    left = [
        para("Neurona artificial", H2),
        para("Una neurona calcula una suma ponderada de sus entradas y aplica una función no lineal. Durante el entrenamiento, los pesos cambian para reducir una función de pérdida."),
        code("z = w1·x1 + w2·x2 + ... + b\ny = activación(z)"),
        para("Aprendizaje supervisado", H2),
        para("Cada fotografía posee una etiqueta conocida. La predicción se compara con esa etiqueta mediante entropía cruzada y el error se propaga hacia atrás para actualizar pesos con Adam."),
        para("Convoluciones", H2),
        para("Una CNN aplica filtros locales compartidos que responden a bordes, texturas y patrones. Capas profundas combinan rasgos simples en representaciones más abstractas."),
    ]
    right = [
        para("Clasificación multiclase", H2),
        para("La salida tiene tres unidades softmax. Sus valores son no negativos y suman aproximadamente 1. La clase con mayor probabilidad es la candidata, pero el sistema también aplica un umbral."),
        code("p_i = exp(z_i) / Σ exp(z_j)\nclase = argmax(p)"),
        para("Época, lote y generalización", H2),
        bullet("Época: una pasada sobre el conjunto de entrenamiento."),
        bullet("Lote: subconjunto procesado antes de una actualización."),
        bullet("Generalización: desempeño sobre datos no vistos."),
        bullet("Sobreajuste: memorizar entrenamiento y fallar fuera de él."),
        para("Por qué una CNN", H2),
        para("Las fotografías conservan estructura espacial. Una CNN explota vecindad y reutiliza filtros, por lo que requiere menos parámetros que una red totalmente conectada equivalente."),
    ]
    story += [two_columns(left, right), Spacer(1, 8)]
    story += [
        architecture_drawing(),
        callout("Interpretación correcta", "Una probabilidad de 0,80 no significa que el objeto sea objetivamente 80 % plástico. Es la salida relativa del modelo bajo sus datos y supuestos; por eso se informan limitaciones y un umbral.", "amber"),
        para("Fuente conceptual: tutorial oficial de aprendizaje por transferencia de TensorFlow [1] y documentación de MobileNetV2 de Keras [2].", SMALL),
        PageBreak(),
    ]

    # 5. MobileNetV2
    story += section("04", "MobileNetV2 y aprendizaje por transferencia", "Decisión técnica central: reutilizar conocimiento visual y ajustar solo lo necesario.")
    story += [
        para("Por qué MobileNetV2", H2),
        para("MobileNetV2 fue diseñada para ser eficiente. Emplea bloques residuales invertidos y convoluciones separables en profundidad, reduciendo el costo respecto de arquitecturas más pesadas. En este proyecto se usa <b>alpha=0.35</b>, entrada 160 x 160 y pesos aprendidos previamente en ImageNet [2]."),
        para("Estrategia en dos fases", H2),
        styled_table(
            [
                ["Fase", "Capas entrenables", "Tasa de aprendizaje", "Propósito"],
                ["1. Extracción de rasgos", "Base congelada; cabeza nueva", "1e-3", "Aprender la separación de tres clases sin destruir rasgos generales."],
                ["2. Ajuste fino", "Últimas 20 capas; BatchNorm congelada", "1e-5", "Adaptar rasgos altos con pasos pequeños y menor riesgo de sobreajuste."],
            ],
            [35 * mm, 45 * mm, 31 * mm, 53 * mm],
            small=True,
        ),
        para("Cabeza de clasificación", H2),
        code("MobileNetV2(include_top=False, weights='imagenet', alpha=0.35)\n→ GlobalAveragePooling2D\n→ Dropout(0.25)\n→ Dense(3, activation='softmax')"),
        two_columns(
            [
                para("Ventajas", H2),
                bullet("Menor tiempo de entrenamiento que partir de cero."),
                bullet("Representaciones visuales ya útiles."),
                bullet("Modelo compacto de 414.051 parámetros."),
                bullet("Adecuado para una demostración web."),
            ],
            [
                para("Riesgos controlados", H2),
                bullet("Diferencia entre ImageNet y residuos reales."),
                bullet("Sobreajuste por conjunto relativamente pequeño."),
                bullet("Sensibilidad a fondos e iluminación."),
                bullet("Confianza no necesariamente calibrada."),
            ],
        ),
        para("Normalización coherente", H2),
        para("MobileNetV2 espera valores escalados al intervalo aproximado [-1, 1]. La capa <font name='DejaVu-Mono'>Rescaling(1/127.5, offset=-1)</font> está incorporada al modelo; así, entrenamiento, ejecución local y despliegue comparten exactamente la misma transformación [2]."),
        callout("Decisión de ingeniería", "Guardar el preprocesamiento dentro del modelo reduce discrepancias entre el código que entrena y el código que predice.", "blue"),
        PageBreak(),
    ]

    # 6. Datos
    story += section("05", "Datos, partición y trazabilidad", "Qué imágenes se usaron, cómo se separaron y qué limitaciones deben declararse.")
    story += [
        para("TrashNet", H2),
        para("El repositorio público TrashNet contiene 2.527 imágenes distribuidas en seis clases. EcoVision selecciona <b>cardboard</b> (403), <b>metal</b> (410) y <b>plastic</b> (482), para un total de 1.295 imágenes. La fuente original advierte que muchas fotografías tienen fondo blanco o simple [3]."),
        styled_table(
            [
                ["Clase en origen", "Nombre en la app", "Total", "Entrenamiento", "Validación", "Prueba"],
                ["cardboard", "cartón", "403", "282", "60", "61"],
                ["metal", "metal/lata", "410", "287", "61", "62"],
                ["plastic", "plástico/botella", "482", "337", "72", "73"],
                ["TOTAL", "3 clases", "1.295", "906", "193", "196"],
            ],
            [31 * mm, 37 * mm, 20 * mm, 27 * mm, 25 * mm, 24 * mm],
            small=True,
        ),
        para("División 70/15/15", H2),
        para("La separación se hace por clase con semilla 42. Esto conserva proporciones, permite repetir la selección y evita evaluar con las imágenes usadas para optimizar los pesos. El conjunto de validación guía el entrenamiento; el de prueba se reserva para el informe final."),
        para("Muestras incluidas para la demostración", H2),
    ]
    image_cells = []
    for filename, label in [("carton_1.jpg", "Cartón"), ("metal_1.jpg", "Metal"), ("plastico_1.jpg", "Plástico")]:
        img = Image(str(ROOT / "samples" / filename), width=48 * mm, height=36 * mm, kind="proportional")
        image_cells.append([img, para(label, CAPTION)])
    samples = Table([image_cells], colWidths=[54.5 * mm] * 3)
    samples.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("ALIGN", (0, 0), (-1, -1), "CENTER"), ("BOX", (0, 0), (-1, -1), 0.5, LINE_COLOR), ("INNERGRID", (0, 0), (-1, -1), 0.5, LINE_COLOR), ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    story += [samples, Spacer(1, 5)]
    story += [
        callout("Uso responsable", "El conjunto es adecuado para una práctica académica, no para afirmar desempeño industrial. Las imágenes de demostración proceden de TrashNet y conservan su atribución en DATASET.md.", "amber"),
        para("No se sube el conjunto completo al repositorio: el script lo descarga desde la fuente oficial, lo que mantiene el ZIP liviano y la procedencia verificable."),
        PageBreak(),
    ]

    # 7. Preprocesamiento
    story += section("06", "Preprocesamiento y aumento de datos", "Transformaciones que hacen compatible una fotografía del usuario con la entrada del modelo.")
    story += [
        para("Camino de una imagen", H2),
        styled_table(
            [
                ["Paso", "Operación", "Razón"],
                ["1", "Validar bytes, formato y archivo íntegro", "Evitar entradas vacías, dañadas o no admitidas."],
                ["2", "Corregir orientación EXIF y convertir a RGB", "Unificar canales y respetar la orientación de la cámara."],
                ["3", "Exigir mínimo 32 x 32 y máximo 40 Mpx", "Evitar entradas inútiles o descompresión excesiva."],
                ["4", "Añadir margen hasta formar un cuadrado", "Conservar proporciones sin estirar el objeto."],
                ["5", "Redimensionar a 160 x 160 con LANCZOS", "Cumplir la forma de entrada del modelo."],
                ["6", "Crear lote float32 de forma [1,160,160,3]", "TensorFlow procesa lotes, incluso si hay una imagen."],
                ["7", "Reescalar internamente a [-1,1]", "Alinear la entrada con MobileNetV2."],
            ],
            [17 * mm, 72 * mm, 75 * mm],
            small=True,
        ),
        para("Aumento de datos durante entrenamiento", H2),
        para("Solo el conjunto de entrenamiento recibe transformaciones aleatorias. Esto crea variaciones plausibles sin duplicar archivos y ayuda a que el modelo no dependa de una única posición o iluminación."),
        styled_table(
            [
                ["Capa", "Configuración", "Qué simula"],
                ["RandomFlip", "horizontal", "Orientación izquierda/derecha"],
                ["RandomRotation", "±8 %", "Inclinación moderada"],
                ["RandomZoom", "10 %", "Distancia variable"],
                ["RandomContrast", "10 %", "Iluminación y cámara"],
            ],
            [48 * mm, 39 * mm, 77 * mm],
        ),
        para("Validaciones defensivas", H2),
        two_columns(
            [
                bullet("Máximo 10 MB por archivo."),
                bullet("Formatos JPEG, PNG y WEBP."),
                bullet("Reapertura tras <font name='DejaVu-Mono'>verify()</font>."),
            ],
            [
                bullet("Rechazo de valores de salida no finitos."),
                bullet("Comprobación de cantidad de etiquetas."),
                bullet("Mensaje comprensible para cada error."),
            ],
        ),
        callout("Importante", "El aumento aleatorio no se aplica en validación, prueba ni inferencia. Alterar las imágenes de prueba haría menos clara la medición.", "blue"),
        PageBreak(),
    ]

    # 8. Entrenamiento
    story += section("07", "Entrenamiento reproducible", "Ejecución, hiperparámetros, controles contra sobreajuste y artefactos generados.")
    story += [
        para("Configuración de la ejecución incluida", H2),
        styled_table(
            [
                ["Elemento", "Valor", "Comentario"],
                ["Semilla", "42", "Python, NumPy y TensorFlow; determinismo cuando está disponible."],
                ["Tamaño", "160 x 160 RGB", "Equilibrio entre detalle y costo."],
                ["Lote", "32", "Buen compromiso para CPU/Colab."],
                ["Fase congelada", "6 épocas efectivas", "Adam 1e-3."],
                ["Ajuste fino", "1 época efectiva", "Últimas 20 capas; Adam 1e-5."],
                ["Pérdida", "Sparse categorical cross-entropy", "Etiquetas enteras, salida softmax."],
                ["Regularización", "Dropout 0,25", "Reduce coadaptación en la cabeza."],
                ["Callbacks", "EarlyStopping + ReduceLROnPlateau", "Controlan sobreajuste y estancamiento."],
            ],
            [38 * mm, 48 * mm, 78 * mm],
            small=True,
        ),
        training_chart(),
        para("Lectura de la curva", H2),
        para("La exactitud de validación alcanzó 94,82 % en la última época registrada, mientras la de entrenamiento fue 93,38 %. Esta cercanía no garantiza ausencia de sesgo, pero no muestra una divergencia severa en la ejecución incluida."),
        para("Comando para repetir", H2),
        code("pip install -r requirements-dev.txt\npython training/train_mobilenetv2.py --epochs 10 --fine-tune-epochs 3"),
        callout("Tiempo y hardware", "La duración depende de CPU/GPU y conexión. El cuaderno Colab permite usar un entorno administrado; el modelo final ya está incluido, por lo que entrenar otra vez no es obligatorio para ejecutar la app.", "green"),
        PageBreak(),
    ]

    # 9. Métricas
    story += section("08", "Evaluación: métricas y método", "Cómo demostrar desempeño sin depender de una sola cifra.")
    story += [
        para("Métricas", H2),
        styled_table(
            [
                ["Métrica", "Definición", "Qué responde"],
                ["Exactitud", "aciertos / total", "¿Qué fracción total fue correcta?"],
                ["Precisión", "VP / (VP + FP)", "Cuando predice una clase, ¿cuántas veces acierta?"],
                ["Recall", "VP / (VP + FN)", "De los objetos reales de una clase, ¿cuántos encuentra?"],
                ["F1", "2PR / (P + R)", "¿Cómo equilibra precisión y recall?"],
                ["Macro F1", "promedio del F1 de cada clase", "¿Rinde de forma equilibrada entre clases?"],
            ],
            [31 * mm, 54 * mm, 79 * mm],
            small=True,
        ),
        para("Procedimiento", H2),
        bullet("El modelo genera un vector de tres probabilidades para cada una de las 196 imágenes de prueba."),
        bullet("La clase predicha es el índice de la probabilidad máxima."),
        bullet("Se acumulan pares clase real/clase predicha en una matriz 3 x 3."),
        bullet("Se calculan VP, FP y FN por clase; luego precisión, recall y F1."),
        bullet("El Macro F1 es el promedio simple de los tres F1; cada clase pesa igual."),
        para("Por qué no basta la exactitud", H2),
        para("Si una clase fuera mucho más frecuente, un modelo podría mejorar la exactitud ignorando las minoritarias. Aquí las clases están relativamente balanceadas, pero Macro F1 sigue siendo útil porque evidencia el rendimiento de cada categoría."),
        styled_table(
            [
                ["Clase", "Precisión", "Recall", "F1", "Soporte"],
                ["Cartón", "100,00 %", "93,44 %", "96,61 %", "61"],
                ["Metal/lata", "88,89 %", "90,32 %", "89,60 %", "62"],
                ["Plástico/botella", "89,47 %", "93,15 %", "91,28 %", "73"],
            ],
            [51 * mm, 30 * mm, 29 * mm, 28 * mm, 26 * mm],
        ),
        callout("Conclusión métrica", "92,35 % de exactitud y 92,50 % de Macro F1 indican un resultado sólido para la demostración. El mayor margen de mejora está en la separación entre metal y plástico.", "blue"),
        PageBreak(),
    ]

    # 10. Resultados
    story += section("09", "Resultados y matriz de confusión", "Evidencia visual de los aciertos y de los tipos de error.")
    cm = Image(str(ROOT / "assets" / "confusion_matrix.png"), width=112 * mm, height=91 * mm, kind="proportional")
    story += [
        Table([[cm]], colWidths=[164 * mm], style=[("ALIGN", (0, 0), (-1, -1), "CENTER")]),
        para("Filas: clase real. Columnas: predicción del modelo. La diagonal representa aciertos.", CAPTION),
        styled_table(
            [
                ["Clase real", "Aciertos", "Errores", "Interpretación"],
                ["Cartón", "57 / 61", "2 metal + 2 plástico", "Mejor precisión: ninguna imagen de otra clase fue predicha como cartón."],
                ["Metal", "56 / 62", "6 plástico", "La principal confusión del modelo es metal que parece plástico."],
                ["Plástico", "68 / 73", "5 metal", "Buen recall; comparte señales visuales con envases metálicos."],
            ],
            [32 * mm, 27 * mm, 38 * mm, 67 * mm],
            small=True,
        ),
        Spacer(1, 5),
        callout("Lectura honesta", "Los 15 errores de 196 casos no invalidan el proyecto; permiten localizar el siguiente experimento: recolectar fondos reales, envases deformados y ejemplos difíciles de metal/plástico.", "amber"),
        para("Riesgos de interpretación", H2),
        bullet("El resultado refleja TrashNet, no toda la variedad de residuos del mundo real."),
        bullet("La evaluación no incluye robustez por cámara, país, marca, suciedad o iluminación."),
        bullet("Una predicción correcta no determina por sí sola si un objeto está limpio o es reciclable localmente."),
        PageBreak(),
    ]

    # 11. Arquitectura software
    story += section("10", "Arquitectura del sistema", "Separación de responsabilidades desde el archivo cargado hasta la respuesta visible.")
    story += [architecture_drawing()]
    story += [
        para("Componentes", H2),
        styled_table(
            [
                ["Componente", "Responsabilidad", "Entrada / salida"],
                ["app.py", "Interfaz Streamlit, pestañas, umbral y visualización", "Archivo o muestra → página web"],
                ["src/inference.py", "Validación, encuadre, tensor e inferencia", "bytes/PIL → Prediction"],
                ["src/config.py", "Rutas, tamaños, colores y nombres", "Constantes compartidas"],
                ["src/recommendations.py", "Texto educativo por clase", "etiqueta → acción sugerida"],
                ["modelo .keras", "Preprocesamiento aprendido + red + softmax", "[N,160,160,3] → [N,3]"],
                ["metrics.json", "Resultados verificables en la interfaz", "métricas de prueba"],
            ],
            [41 * mm, 76 * mm, 47 * mm],
            small=True,
        ),
        para("Secuencia de inferencia", H2),
        code("1. image_from_bytes(archivo)\n2. prepare_image(imagen)\n3. model.predict(lote)\n4. argmax(probabilidades)\n5. confianza < umbral ? 'incierto' : clase\n6. mostrar tabla, gráfico y recomendación"),
        para("Tratamiento de incertidumbre", H2),
        para("El usuario puede mover el umbral entre 0,50 y 0,90; el valor inicial es 0,60. Si la probabilidad máxima queda por debajo, la app no oculta las probabilidades, pero solicita una mejor fotografía. Esto es más responsable que convertir cualquier máximo en una afirmación absoluta."),
        callout("Rendimiento", "El modelo se carga con caché de recurso; Streamlit reutiliza la misma instancia entre interacciones y evita recargar aproximadamente 4 MB en cada predicción.", "green"),
        PageBreak(),
    ]

    # 12. Estructura
    story += section("11", "Estructura del repositorio", "Cómo ubicar cada archivo y qué conviene modificar antes de la entrega.")
    story += [
        code("EcoVision_RNA_GitHub/\n├── app.py                      # interfaz web\n├── src/                        # inferencia y configuración\n├── models/                     # modelo .keras y métricas\n├── training/                   # script y cuaderno Colab\n├── samples/                    # 6 imágenes de demo\n├── tests/                      # pruebas automáticas\n├── scripts/                    # validación y manual PDF\n├── assets/                     # logo y matriz de confusión\n├── docs/                       # video, GitHub y Moodle\n├── output/pdf/                 # este manual\n├── .github/workflows/tests.yml # integración continua\n├── requirements.txt            # dependencias de ejecución\n├── Dockerfile                  # contenedor opcional\n└── README.md                   # portada de GitHub"),
        para("Archivos que no deben faltar", H2),
        styled_table(
            [
                ["Archivo", "Si falta...", "Comprobación"],
                ["models/ecovision_mobilenetv2.keras", "La app se detiene antes de clasificar.", "Es un ZIP Keras válido y carga con TensorFlow."],
                ["models/labels.json", "No existe orden confiable de clases.", "Lista: carton, metal, plastico."],
                ["requirements.txt", "La nube no sabe qué instalar.", "Versiones fijadas y compatibles."],
                ["app.py", "Streamlit no tiene punto de entrada.", "AppTest lo ejecuta sin excepciones."],
                ["README.md", "GitHub pierde instrucciones y contexto.", "Inicio rápido, métricas, fuentes y límites."],
            ],
            [53 * mm, 61 * mm, 50 * mm],
            small=True,
        ),
        para("Personalización mínima", H2),
        bullet("En README.md, reemplazar <font name='DejaVu-Mono'>samaelvaldivia</font> por el usuario real de GitHub."),
        bullet("En docs/ENTREGA_MOODLE.txt, pegar la URL de Streamlit y el enlace público/no listado del video."),
        bullet("Si se cambia el nombre del repositorio, actualizar comandos y enlaces antes de grabar."),
        bullet("No reemplazar las métricas por cifras inventadas; la evidencia se conserva en JSON y PNG."),
        para("Reproducibilidad", H2),
        para("La semilla, el origen de los datos, la arquitectura, el orden de clases, el historial y la versión de TensorFlow están registrados. El modelo se almacena en el formato Keras v3 recomendado, que contiene configuración y pesos [4]."),
        callout("Antes del primer commit", "Revisar que no haya claves, contraseñas, tokens ni archivos personales. GitHub recomienda no agregar información sensible a un repositorio remoto [7].", "amber"),
        PageBreak(),
    ]

    # 13. Instalación
    story += section("12", "Instalación y ejecución local", "Procedimiento completo para Windows, Linux y macOS.")
    story += [
        para("Requisitos", H2),
        bullet("Python 3.12 de 64 bits."),
        bullet("4 GB de RAM como mínimo; 8 GB recomendados."),
        bullet("Aproximadamente 2 GB libres para entorno y dependencias."),
        bullet("Git solo es necesario para publicar o clonar."),
        para("1. Descomprimir y abrir terminal", H2),
        code("cd ruta/a/EcoVision_RNA_GitHub"),
        para("2. Crear un entorno aislado", H2),
        code("python -m venv .venv\n\n# Windows PowerShell\n.venv\\Scripts\\Activate.ps1\n\n# Windows CMD\n.venv\\Scripts\\activate.bat\n\n# Linux/macOS\nsource .venv/bin/activate"),
        para("3. Instalar", H2),
        code("python -m pip install --upgrade pip\npip install -r requirements.txt"),
        para("4. Verificar y ejecutar", H2),
        code("python scripts/check_project.py\nstreamlit run app.py"),
        para("5. Abrir", H2),
        para("El navegador normalmente se abre en <font name='DejaVu-Mono'>http://localhost:8501</font>. Para detener el servidor, volver a la terminal y presionar <font name='DejaVu-Mono'>Ctrl+C</font>."),
        callout("No entrenar para probar", "El modelo final está dentro del ZIP. El entrenamiento es reproducible, pero no forma parte de la instalación normal de la app.", "green"),
        para("Alternativa con Make", H2),
        code("make install\nmake check\nmake run"),
        PageBreak(),
    ]

    # 14. GitHub
    story += section("13", "Publicación en GitHub", "De carpeta local a repositorio remoto con historial, README y verificación automática.")
    story += [
        para("A. Crear el repositorio vacío", H2),
        bullet("Entrar en GitHub y elegir New repository."),
        bullet("Nombre sugerido: <font name='DejaVu-Mono'>ecovision-rna</font>."),
        bullet("Elegir Public para facilitar evaluación, o Private solo si la plataforma lo permite."),
        bullet("No marcar README, .gitignore ni licencia: ya están incluidos."),
        para("B. Inicializar y publicar", H2),
        code("git init\ngit branch -M main\ngit add .\ngit status\ngit commit -m 'Proyecto final EcoVision RNA'\ngit remote add origin https://github.com/samaelvaldivia/ecovision-rna.git\ngit push -u origin main"),
        para("C. Comprobar en GitHub", H2),
        styled_table(
            [
                ["Comprobación", "Resultado esperado"],
                ["README", "Se ve la descripción, métricas y diagrama."],
                ["Archivo del modelo", "Aparece en models/ y su tamaño ronda 4 MB."],
                ["Actions", "El flujo tests termina en verde."],
                ["Secrets", "No hay .env, token, clave ni credencial."],
                ["Enlace", "Abre en ventana privada sin pedir permisos, si la entrega exige acceso público."],
            ],
            [54 * mm, 110 * mm],
        ),
        para("Actualizaciones posteriores", H2),
        code("git add .\ngit commit -m 'Mejora documentación y demo'\ngit push"),
        callout("Autenticación", "GitHub ya no acepta la contraseña de la cuenta para operaciones Git por HTTPS. Usa el flujo del navegador/Git Credential Manager, una clave SSH o un token personal según la guía oficial.", "blue"),
        para("Secuencia basada en la documentación oficial para agregar código local y hacer push [7][8]."),
        PageBreak(),
    ]

    # 15. Streamlit y Docker
    story += section("14", "Despliegue en Streamlit Community Cloud", "Cómo obtener una URL pública a partir del repositorio de GitHub.")
    story += [
        para("Despliegue recomendado", H2),
        styled_table(
            [
                ["Paso", "Acción"],
                ["1", "Entrar en share.streamlit.io y conectar la cuenta de GitHub."],
                ["2", "Seleccionar el repositorio ecovision-rna y la rama main."],
                ["3", "Indicar app.py como archivo principal."],
                ["4", "En Advanced settings elegir Python 3.12 si está disponible."],
                ["5", "Presionar Deploy y esperar la instalación de requirements.txt."],
                ["6", "Abrir la URL, probar las tres muestras y copiar el enlace."],
            ],
            [18 * mm, 146 * mm],
        ),
        para("Por qué requirements.txt está en la raíz", H2),
        para("Streamlit Community Cloud reconoce archivos de dependencias y recomienda mantener uno solo para la aplicación. El proyecto fija versiones verificadas de Streamlit, TensorFlow CPU, Pillow, NumPy y pandas [5]."),
        para("Actualización automática", H2),
        para("Cuando se hace <font name='DejaVu-Mono'>git push</font>, el servicio observa el repositorio y vuelve a ejecutar la aplicación. Si cambian dependencias puede requerir un reinicio o redeploy [6]."),
        para("Alternativa con Docker", H2),
        code("docker build -t ecovision-rna .\ndocker run --rm -p 8501:8501 ecovision-rna\n# abrir http://localhost:8501"),
        para("Diagnóstico rápido de nube", H2),
        bullet("Verificar que el repositorio y el archivo del modelo sean accesibles."),
        bullet("Abrir Manage app → Logs y buscar la primera excepción."),
        bullet("Confirmar que no existe otro archivo de dependencias en conflicto."),
        bullet("Reiniciar la app después de cambiar requirements.txt."),
        callout("URL de entrega", "La URL válida es la de la app desplegada, no la dirección localhost. Probarla en una ventana privada antes de colocarla en Moodle.", "amber"),
        PageBreak(),
    ]

    # 16. Uso
    story += section("15", "Funcionamiento de la aplicación", "Recorrido del usuario y forma correcta de interpretar la salida.")
    story += [
        para("Pestaña Clasificar", H2),
        styled_table(
            [
                ["Acción", "Qué ocurre", "Qué mostrar en el video"],
                ["Cargar foto", "Se validan tamaño, formato, integridad y resolución.", "Elegir una imagen clara."],
                ["Elegir muestra", "La app lee una imagen incluida en samples/.", "Usar dos clases distintas."],
                ["Analizar", "El modelo genera tres probabilidades.", "Señalar clase y confianza."],
                ["Aplicar umbral", "Si el máximo es bajo, se informa incertidumbre.", "Mover el control lateral."],
                ["Recomendar", "Se muestra una acción educativa por material.", "Aclarar que depende de normas locales."],
            ],
            [36 * mm, 73 * mm, 55 * mm],
            small=True,
        ),
        para("Pestaña Modelo y métricas", H2),
        bullet("Resume clases, tamaño de entrada, exactitud y Macro F1."),
        bullet("Presenta precisión, recall, F1 y soporte por clase."),
        bullet("Incluye matriz de confusión y limitaciones."),
        para("Pestaña Cómo funciona", H2),
        para("Explica el flujo en seis pasos: entrada, validación, preprocesamiento, red neuronal, decisión y explicación. Es la pantalla más útil para exponer la arquitectura en pocos segundos."),
        para("Ejemplo de lectura", H2),
        callout("Salida hipotética", "Plástico/botella 82 %, metal/lata 13 %, cartón 5 %. La clase candidata es plástico porque tiene el máximo. Con umbral 0,60 se acepta; con umbral 0,90 se comunica incertidumbre.", "blue"),
        para("Buenas fotografías", H2),
        two_columns(
            [
                para("Conviene", H3),
                bullet("Un objeto principal."),
                bullet("Buena luz y foco."),
                bullet("Fondo relativamente simple."),
                bullet("Objeto completo en el encuadre."),
            ],
            [
                para("Evitar", H3),
                bullet("Varios residuos mezclados."),
                bullet("Reflejos o sombras extremas."),
                bullet("Objeto demasiado pequeño."),
                bullet("Imágenes ajenas a las tres clases."),
            ],
        ),
        PageBreak(),
    ]

    # 17. QA y solución
    story += section("16", "Pruebas, seguridad y solución de problemas", "Qué se verificó y cómo resolver los fallos más frecuentes.")
    story += [
        para("Comprobaciones ejecutadas", H2),
        styled_table(
            [
                ["Comando", "Cobertura", "Resultado incluido"],
                ["pytest", "Validación, preprocesamiento, salida del modelo y arranque Streamlit", "7 pruebas superadas"],
                ["ruff check .", "Estilo y errores estáticos de Python", "Sin incidencias"],
                ["check_project.py", "Archivos, JSON, matriz, ZIP Keras y modelo", "OK"],
                ["streamlit run app.py", "Arranque del servidor local", "Sin error de inicio"],
            ],
            [43 * mm, 77 * mm, 44 * mm],
            small=True,
        ),
        para("Problemas frecuentes", H2),
        styled_table(
            [
                ["Síntoma", "Causa probable", "Solución"],
                ["python no se reconoce", "Python no está en PATH", "Instalar Python 3.12 y marcar Add to PATH; reabrir terminal."],
                ["No module named streamlit", "Entorno no activado o instalación incompleta", "Activar .venv y ejecutar pip install -r requirements.txt."],
                ["No se encontró el modelo", "ZIP incompleto o carpeta cambiada", "Restaurar models/ecovision_mobilenetv2.keras."],
                ["App lenta al inicio", "TensorFlow carga el modelo", "Esperar la primera carga; las siguientes usan caché."],
                ["Push rechazado", "Remoto con historial o autenticación", "Usar repo vacío y completar autenticación oficial; no forzar sin revisar."],
                ["Deploy falla", "Dependencia, versión o archivo ausente", "Abrir logs, confirmar Python 3.12, requirements y modelo."],
                ["Predicción extraña", "Foto fuera de distribución", "Mejorar luz/fondo, subir umbral y explicar limitación."],
            ],
            [39 * mm, 55 * mm, 70 * mm],
            small=True,
        ),
        para("Privacidad y seguridad", H2),
        bullet("La app no necesita contraseñas, API keys ni base de datos."),
        bullet("No se registran intencionalmente las imágenes; el hosting puede mantener registros técnicos."),
        bullet("No subir fotografías con datos personales o sensibles para una simple demostración."),
        bullet("Las recomendaciones de reciclaje son educativas y no sustituyen reglas municipales."),
        callout("Control final", "Ejecutar las cuatro comprobaciones después de cualquier cambio y antes de grabar. Si se reentrena, actualizar métricas, matriz y explicación del video.", "green"),
        PageBreak(),
    ]

    # 18. Video, entrega, conclusión, referencias
    story += section("17", "Video, entrega y referencias", "Guion de 3 minutos, lista de verificación y fuentes técnicas primarias.")
    story += [
        para("Guion recomendado · 3:00", H2),
        styled_table(
            [
                ["Tiempo", "Pantalla", "Mensaje central"],
                ["0:00-0:25", "Portada/app", "Problema, objetivo y tres clases."],
                ["0:25-0:55", "Cómo funciona", "MobileNetV2, transferencia, 160 x 160 y softmax."],
                ["0:55-1:45", "Clasificar", "Probar dos imágenes y leer probabilidades."],
                ["1:45-2:10", "Umbral", "Mostrar incertidumbre y uso responsable."],
                ["2:10-2:40", "Métricas", "92,35 %; Macro F1 92,50 %; matriz."],
                ["2:40-3:00", "GitHub/conclusión", "Repositorio, limitaciones y enlace de app."],
            ],
            [26 * mm, 41 * mm, 97 * mm],
            small=True,
        ),
        para("Lista de entrega", H2),
        two_columns(
            [
                bullet("Probar la URL en ventana privada."),
                bullet("Grabar entre 2 y 5 minutos."),
                bullet("Mostrar funcionamiento real."),
                bullet("Subir como público/no listado."),
            ],
            [
                bullet("Habilitar acceso si se usa Drive."),
                bullet("Pegar enlace en ENTREGA_MOODLE.txt."),
                bullet("Abrir el enlace desde otra cuenta."),
                bullet("Guardar copia del ZIP final."),
            ],
        ),
        para("Conclusión", H2),
        para("EcoVision RNA demuestra de extremo a extremo una aplicación de redes neuronales: parte de datos trazables, reutiliza MobileNetV2, mide con prueba separada, comunica incertidumbre y ofrece una interfaz desplegable. El resultado es sólido para el objetivo académico, pero sus límites impiden presentarlo como clasificador universal."),
        para("Referencias", H2),
        para("[1] TensorFlow. Transfer learning and fine-tuning. https://www.tensorflow.org/tutorials/images/transfer_learning", REF),
        para("[2] Keras. MobileNet, MobileNetV2, and MobileNetV3. https://keras.io/api/applications/mobilenet/", REF),
        para("[3] Gary Thung y Mindy Yang. TrashNet dataset. https://github.com/garythung/trashnet", REF),
        para("[4] TensorFlow. Save, serialize, and export models. https://www.tensorflow.org/guide/keras/serialization_and_saving", REF),
        para("[5] Streamlit. App dependencies. https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies", REF),
        para("[6] Streamlit. Deploy your app. https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy", REF),
        para("[7] GitHub Docs. Adding locally hosted code to GitHub. https://docs.github.com/en/migrations/importing-source-code/using-the-command-line-to-import-source-code/adding-locally-hosted-code-to-github", REF),
        para("[8] GitHub Docs. Pushing commits to a remote repository. https://docs.github.com/en/get-started/using-git/pushing-commits-to-a-remote-repository", REF),
        para("Versiones verificadas para esta entrega: TensorFlow CPU 2.21.0 y Streamlit 1.61.1 (agosto de 2026).", SMALL),
    ]
    return story


def main() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    document = ManualDocTemplate(str(OUTPUT))
    document.build(build_story())
    print(OUTPUT)


if __name__ == "__main__":
    main()
