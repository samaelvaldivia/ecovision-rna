"""Mensajes educativos posteriores a la inferencia."""

RECOMMENDATIONS = {
    "carton": {
        "icon": "📦",
        "title": "Cartón",
        "action": "Retira cinta, grapas y restos; mantenlo seco y aplánalo.",
        "note": "La aceptación exacta depende del sistema de recolección de tu municipio.",
    },
    "metal": {
        "icon": "🥫",
        "title": "Metal / lata",
        "action": "Vacía y enjuaga el envase; evita bordes cortantes expuestos.",
        "note": "No incluyas aerosoles o recipientes peligrosos sin consultar una ruta especializada.",
    },
    "plastico": {
        "icon": "🧴",
        "title": "Plástico / botella",
        "action": "Vacía, enjuaga y compacta solo si la norma local lo recomienda.",
        "note": "Comprueba el código del plástico: no todos los polímeros se recuperan igual.",
    },
}


def recommendation_for(label: str) -> dict[str, str]:
    """Devuelve una recomendación segura para una etiqueta conocida."""
    return RECOMMENDATIONS.get(
        label,
        {
            "icon": "🔎",
            "title": "Resultado no reconocido",
            "action": "Consulta la guía local de separación de residuos.",
            "note": "La clasificación automática es orientativa.",
        },
    )

