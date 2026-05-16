"""Modelo M/M/1: cola con un solo servidor, llegadas y servicios Poisson."""

import math


def calcular_mm1(lambda_: float, mu: float) -> dict:
    """
    Calcula todas las métricas de desempeño del modelo M/M/1.

    Convención de costos: Cw se aplica sobre L (clientes promedio en sistema),
    no solo en cola. Ver Hillier & Lieberman, cap. 17.

    Args:
        lambda_: Tasa de llegadas (clientes/unidad de tiempo). Debe ser > 0.
        mu:      Tasa de servicio (clientes/unidad de tiempo). Debe ser > 0.

    Returns:
        Diccionario con las métricas: rho, P0, L, Lq, W, Wq.

    Raises:
        ValueError: Si el sistema es inestable (rho >= 1) o parámetros inválidos.
    """
    if lambda_ <= 0 or mu <= 0:
        raise ValueError("λ y μ deben ser positivos.")

    rho = lambda_ / mu

    if rho >= 1:
        raise ValueError(
            f"Sistema inestable: ρ = λ/μ = {rho:.4f} ≥ 1. "
            "Se requiere λ < μ para que la cola no crezca indefinidamente."
        )

    P0 = 1.0 - rho
    L = rho / (1.0 - rho)
    Lq = rho ** 2 / (1.0 - rho)
    W = 1.0 / (mu - lambda_)
    Wq = lambda_ / (mu * (mu - lambda_))

    return {
        "rho": rho,
        "P0": P0,
        "L": L,
        "Lq": Lq,
        "W": W,
        "Wq": Wq,
    }


def pn_mm1(n: int, lambda_: float, mu: float) -> float:
    """
    Probabilidad de que haya exactamente n clientes en el sistema M/M/1.

    Fórmula: P(n) = (1 - ρ) · ρ^n

    Args:
        n:       Número de clientes en el sistema (0, 1, 2, ...).
        lambda_: Tasa de llegadas.
        mu:      Tasa de servicio.

    Returns:
        Probabilidad P(N = n), valor en [0, 1].
    """
    rho = lambda_ / mu
    return (1.0 - rho) * (rho ** n)
