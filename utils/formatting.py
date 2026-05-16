"""Utilidades de formateo y presentación para la app de teoría de colas."""


def formatear_numero(valor: float, decimales: int = 4) -> str:
    """
    Formatea un número flotante con el número de decimales indicado.

    Args:
        valor:    Número a formatear.
        decimales: Cantidad de decimales (por defecto 4).

    Returns:
        String formateado, ej: "0.6667".
    """
    return f"{valor:.{decimales}f}"


# Descripciones pedagógicas de cada métrica
DESCRIPCIONES_METRICAS = {
    "rho": {
        "nombre": "ρ (Rho) — Factor de utilización",
        "descripcion": "Fracción del tiempo que cada servidor está ocupado atendiendo clientes. "
                       "Indica cuán 'cargado' está el sistema. Debe ser < 1 para estabilidad.",
        "unidad": "adimensional",
    },
    "P0": {
        "nombre": "P₀ — Probabilidad de sistema vacío",
        "descripcion": "Probabilidad de que no haya ningún cliente en el sistema "
                       "(ni en cola ni siendo atendido). Un P₀ alto indica baja carga.",
        "unidad": "probabilidad",
    },
    "L": {
        "nombre": "L — Clientes promedio en el sistema",
        "descripcion": "Número esperado de clientes presentes en el sistema en cualquier momento, "
                       "contando tanto los que esperan en cola como los que están siendo atendidos. "
                       "Relacionado con W por la Ley de Little: L = λ·W.",
        "unidad": "clientes",
    },
    "Lq": {
        "nombre": "Lq — Clientes promedio en cola",
        "descripcion": "Número esperado de clientes esperando en la cola (sin contar a los que "
                       "están siendo atendidos). Relacionado con Wq: Lq = λ·Wq.",
        "unidad": "clientes",
    },
    "W": {
        "nombre": "W — Tiempo promedio en el sistema",
        "descripcion": "Tiempo esperado que un cliente pasa dentro del sistema desde su llegada "
                       "hasta que termina de ser atendido. Incluye tiempo de espera + tiempo de servicio.",
        "unidad": "unidades de tiempo",
    },
    "Wq": {
        "nombre": "Wq — Tiempo promedio de espera en cola",
        "descripcion": "Tiempo esperado que un cliente pasa únicamente esperando en la cola, "
                       "antes de que comience su atención. W = Wq + 1/μ.",
        "unidad": "unidades de tiempo",
    },
    "C_erlang": {
        "nombre": "C(c, a) — Fórmula de Erlang C",
        "descripcion": "Probabilidad de que un cliente que llega deba esperar en cola "
                       "(todos los servidores están ocupados). También llamada probabilidad de espera.",
        "unidad": "probabilidad",
    },
}


def formatear_metrica(clave: str, valor: float) -> dict:
    """
    Devuelve nombre, valor formateado y descripción de una métrica.

    Args:
        clave:  Identificador de la métrica (ej: 'rho', 'L', 'Wq').
        valor:  Valor numérico calculado.

    Returns:
        Dict con 'nombre', 'valor', 'descripcion', 'unidad'.
    """
    info = DESCRIPCIONES_METRICAS.get(clave, {
        "nombre": clave,
        "descripcion": "Métrica del sistema.",
        "unidad": "",
    })
    return {
        "nombre": info["nombre"],
        "valor": formatear_numero(valor),
        "valor_float": valor,
        "descripcion": info["descripcion"],
        "unidad": info["unidad"],
    }
