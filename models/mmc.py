"""Modelo M/M/c: cola con c servidores en paralelo, llegadas y servicios Poisson."""

import math


def _calcular_P0(a: float, c: int, rho: float) -> float:
    """
    Calcula la probabilidad de sistema vacío P0 para M/M/c.

    Args:
        a:   Intensidad de tráfico = λ/μ (Erlangs).
        c:   Número de servidores.
        rho: Utilización por servidor = λ/(c·μ).

    Returns:
        P0 en (0, 1].
    """
    # Suma de los términos n = 0 .. c-1
    suma = sum((a ** n) / math.factorial(n) for n in range(c))
    # Término para n >= c (serie geométrica resuelta)
    termino_c = (a ** c) / (math.factorial(c) * (1.0 - rho))
    return 1.0 / (suma + termino_c)


def calcular_mmc(lambda_: float, mu: float, c: int) -> dict:
    """
    Calcula todas las métricas de desempeño del modelo M/M/c.

    Convención de costos: Cw se aplica sobre L (clientes promedio en sistema).

    Args:
        lambda_: Tasa de llegadas (clientes/unidad de tiempo). Debe ser > 0.
        mu:      Tasa de servicio por servidor. Debe ser > 0.
        c:       Número de servidores en paralelo. Debe ser >= 1.

    Returns:
        Diccionario con: rho, P0, C_erlang, L, Lq, W, Wq.

    Raises:
        ValueError: Si el sistema es inestable (rho >= 1) o parámetros inválidos.
    """
    if lambda_ <= 0 or mu <= 0:
        raise ValueError("λ y μ deben ser positivos.")
    if c < 1:
        raise ValueError("El número de servidores c debe ser ≥ 1.")

    rho = lambda_ / (c * mu)   # utilización por servidor
    a = lambda_ / mu            # intensidad de tráfico (Erlangs)

    if rho >= 1:
        raise ValueError(
            f"Sistema inestable: ρ = λ/(c·μ) = {rho:.4f} ≥ 1. "
            f"Con c={c} servidores se necesita λ < c·μ = {c*mu:.4f}."
        )

    P0 = _calcular_P0(a, c, rho)

    # Fórmula de Erlang C: probabilidad de esperar
    C_erlang = ((a ** c) / (math.factorial(c) * (1.0 - rho))) * P0

    Lq = C_erlang * rho / (1.0 - rho)
    Wq = Lq / lambda_
    W = Wq + 1.0 / mu
    L = Lq + a          # L = Lq + λ/μ

    return {
        "rho": rho,
        "P0": P0,
        "C_erlang": C_erlang,
        "L": L,
        "Lq": Lq,
        "W": W,
        "Wq": Wq,
    }


def pn_mmc(n: int, lambda_: float, mu: float, c: int) -> float:
    """
    Probabilidad de que haya exactamente n clientes en el sistema M/M/c.

    Fórmula:
        P(n) = (a^n / n!) · P0           si n ≤ c
        P(n) = (a^n / (c! · c^(n-c))) · P0  si n > c

    Args:
        n:       Número de clientes en el sistema.
        lambda_: Tasa de llegadas.
        mu:      Tasa de servicio por servidor.
        c:       Número de servidores.

    Returns:
        Probabilidad P(N = n), valor en [0, 1].
    """
    a = lambda_ / mu
    metricas = calcular_mmc(lambda_, mu, c)
    P0 = metricas["P0"]

    if n <= c:
        return ((a ** n) / math.factorial(n)) * P0
    else:
        return ((a ** n) / (math.factorial(c) * (c ** (n - c)))) * P0
