"""
Análisis de costos para modelos de colas.

Se calculan DOS convenciones (como hace QM for Windows):
    1. Costo con # EN COLA   = Cs·c + Cw·Lq
    2. Costo con # EN SISTEMA = Cs·c + Cw·L   (Hillier & Lieberman, cap. 17)

Donde:
    Cw = costo por cliente por unidad de tiempo esperando.
    Cs = costo por servidor por unidad de tiempo.
    Lq = clientes promedio en cola.
    L  = clientes promedio en el sistema.
"""


def calcular_costos(L: float, Lq: float, c: int, Cw: float, Cs: float) -> dict:
    """
    Calcula los costos operativos con ambas convenciones.

    Args:
        L:  Número promedio de clientes en el sistema.
        Lq: Número promedio de clientes en cola.
        c:  Número de servidores.
        Cw: Costo por cliente por unidad de tiempo.
        Cs: Costo por servidor por unidad de tiempo.

    Returns:
        Diccionario con ambas convenciones de costo.
    """
    costo_servicio = Cs * c

    # Convención 1: solo clientes en cola (QM: "Labor + # WAITING * wait cost")
    costo_espera_lq = Cw * Lq
    costo_total_lq = costo_servicio + costo_espera_lq

    # Convención 2: clientes en todo el sistema (QM: "Labor + # IN SYSTEM * wait cost")
    costo_espera_l = Cw * L
    costo_total_l = costo_servicio + costo_espera_l

    return {
        "costo_servicio": costo_servicio,
        "costo_espera_lq": costo_espera_lq,
        "costo_total_lq": costo_total_lq,
        "costo_espera_l": costo_espera_l,
        "costo_total_l": costo_total_l,
    }


def costos_por_servidores(
    lambda_: float,
    mu: float,
    Cw: float,
    Cs: float,
    c_min: int = 1,
    c_max: int = 10,
) -> list[dict]:
    """
    Evalúa el costo total del sistema M/M/c para c entre c_min y c_max.

    Solo incluye valores de c que hacen el sistema estable (ρ < 1).

    Args:
        lambda_: Tasa de llegadas.
        mu:      Tasa de servicio por servidor.
        Cw:      Costo de espera por cliente por unidad de tiempo.
        Cs:      Costo por servidor por unidad de tiempo.
        c_min:   Número mínimo de servidores a evaluar.
        c_max:   Número máximo de servidores a evaluar.

    Returns:
        Lista de dicts con c, rho, L, Lq, costo_espera, costo_servicio, costo_total.
    """
    from .mmc import calcular_mmc

    resultados = []
    for c in range(c_min, c_max + 1):
        try:
            metricas = calcular_mmc(lambda_, mu, c)
            costos = calcular_costos(metricas["L"], metricas["Lq"], c, Cw, Cs)
            resultados.append(
                {
                    "c": c,
                    "rho": metricas["rho"],
                    "L": metricas["L"],
                    "Lq": metricas["Lq"],
                    **costos,
                }
            )
        except ValueError:
            # Sistema inestable para este c, lo saltamos
            continue

    return resultados
