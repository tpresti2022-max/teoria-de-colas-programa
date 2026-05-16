"""
Aplicación educativa de Teoría de Colas
Modelos M/M/1 y M/M/c con análisis de costos.
"""

import math

import numpy as np
import plotly.graph_objects as go
import streamlit as st

from models.costs import calcular_costos, costos_por_servidores
from models.mm1 import calcular_mm1, pn_mm1
from models.mmc import calcular_mmc, pn_mmc
from utils.formatting import DESCRIPCIONES_METRICAS, formatear_numero

# ─── Configuración de página ─────────────────────────────────────────────────

st.set_page_config(
    page_title="Teoría de Colas",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── CSS personalizado ────────────────────────────────────────────────────────

st.markdown(
    """
    <style>
        /* Tarjetas de métricas */
        .metric-card {
            background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
            border-radius: 12px;
            padding: 18px 14px;
            color: white;
            text-align: center;
            margin-bottom: 10px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.15);
        }
        .metric-card .metric-label {
            font-size: 0.8rem;
            font-weight: 600;
            letter-spacing: 0.05em;
            opacity: 0.85;
            margin-bottom: 4px;
        }
        .metric-card .metric-value {
            font-size: 1.9rem;
            font-weight: 700;
            margin-bottom: 2px;
        }
        .metric-card .metric-unit {
            font-size: 0.72rem;
            opacity: 0.7;
        }

        /* Tarjeta de costo */
        .cost-card-green {
            background: linear-gradient(135deg, #134e5e 0%, #71b280 100%);
            border-radius: 12px;
            padding: 18px 14px;
            color: white;
            text-align: center;
            box-shadow: 0 4px 15px rgba(0,0,0,0.15);
        }
        .cost-card-red {
            background: linear-gradient(135deg, #8b0000 0%, #c0392b 100%);
            border-radius: 12px;
            padding: 18px 14px;
            color: white;
            text-align: center;
            box-shadow: 0 4px 15px rgba(0,0,0,0.15);
        }
        .cost-card-gold {
            background: linear-gradient(135deg, #b8860b 0%, #f0c040 100%);
            border-radius: 12px;
            padding: 18px 14px;
            color: white;
            text-align: center;
            box-shadow: 0 4px 15px rgba(0,0,0,0.15);
        }

        /* Alerta de inestabilidad */
        .unstable-alert {
            background: #ff4b4b22;
            border-left: 4px solid #ff4b4b;
            border-radius: 4px;
            padding: 12px 16px;
            margin: 10px 0;
        }

        /* Sección de teoría */
        .theory-section {
            background: #0e1117;
            border: 1px solid #2a2a2a;
            border-radius: 8px;
            padding: 16px;
            margin: 8px 0;
        }

        /* Título principal */
        .main-title {
            font-size: 2.4rem;
            font-weight: 800;
            background: linear-gradient(90deg, #4facfe 0%, #00f2fe 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }

        /* Separador con gradiente */
        hr.gradient {
            border: none;
            height: 2px;
            background: linear-gradient(90deg, #4facfe, #00f2fe, transparent);
            margin: 16px 0;
        }

        /* Tarjeta de glosario */
        .glossary-card {
            background: #1a1d29;
            border: 1px solid #2a2f3e;
            border-left: 4px solid #4facfe;
            border-radius: 10px;
            padding: 20px 22px;
            margin-bottom: 14px;
            transition: transform 0.15s, border-left-color 0.15s;
            min-height: 165px;
        }
        .glossary-card:hover {
            transform: translateY(-2px);
            border-left-color: #00f2fe;
            box-shadow: 0 6px 20px rgba(0, 242, 254, 0.12);
        }
        .glossary-card .glossary-symbol {
            font-size: 2rem;
            font-weight: 700;
            color: #4facfe;
            font-family: "Cambria Math", "Times New Roman", serif;
            line-height: 1;
            margin-bottom: 6px;
        }
        .glossary-card .glossary-name {
            font-size: 0.95rem;
            font-weight: 700;
            color: #ffffff;
            margin-bottom: 10px;
        }
        .glossary-card .glossary-desc {
            font-size: 0.88rem;
            color: #c5cad6;
            line-height: 1.5;
        }
        .glossary-card .glossary-unit {
            display: inline-block;
            margin-top: 10px;
            padding: 2px 10px;
            font-size: 0.72rem;
            background: rgba(79, 172, 254, 0.15);
            color: #4facfe;
            border-radius: 12px;
            font-weight: 600;
            letter-spacing: 0.04em;
            text-transform: uppercase;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


# ─── Helpers de UI ───────────────────────────────────────────────────────────


def tarjeta_metrica(label: str, valor: str, unidad: str = "") -> str:
    return f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{valor}</div>
        <div class="metric-unit">{unidad}</div>
    </div>
    """


SIMBOLOS_METRICAS = {
    "rho": "ρ",
    "P0": "P₀",
    "L": "L",
    "Lq": "Lq",
    "W": "W",
    "Wq": "Wq",
    "C_erlang": "C(c, a)",
}


def tarjeta_glosario(simbolo: str, nombre: str, descripcion: str, unidad: str) -> str:
    return f"""
    <div class="glossary-card">
        <div class="glossary-symbol">{simbolo}</div>
        <div class="glossary-name">{nombre}</div>
        <div class="glossary-desc">{descripcion}</div>
        <div class="glossary-unit">{unidad}</div>
    </div>
    """


def mostrar_glosario(incluir_erlang: bool = False) -> None:
    """Renderiza el glosario de métricas en una grilla de tarjetas profesional."""
    st.markdown("### 📖 Glosario de métricas")
    st.markdown(
        "Significado de cada métrica calculada. Pasá el mouse sobre cada tarjeta."
    )
    st.markdown("")

    claves = ["rho", "P0", "L", "Lq", "W", "Wq"]
    if incluir_erlang:
        claves.append("C_erlang")

    # Grilla de 3 columnas
    for i in range(0, len(claves), 3):
        cols = st.columns(3)
        for j, clave in enumerate(claves[i:i + 3]):
            info = DESCRIPCIONES_METRICAS[clave]
            with cols[j]:
                st.markdown(
                    tarjeta_glosario(
                        SIMBOLOS_METRICAS[clave],
                        info["nombre"],
                        info["descripcion"],
                        info["unidad"],
                    ),
                    unsafe_allow_html=True,
                )

    st.markdown("---")
    st.info(
        "💡 **Ley de Little** (universal para cualquier sistema en estado estacionario): "
        "**L = λ · W**  y  **Lq = λ · Wq**. "
        "Relaciona el número promedio de clientes con el tiempo promedio que permanecen."
    )

    if incluir_erlang:
        st.info(
            "💡 **Intensidad de tráfico**  **a = λ/μ**  (en *Erlangs*) — "
            "unidades de trabajo que llegan al sistema. Para estabilidad: a < c, es decir ρ = a/c < 1."
        )


def tarjeta_costo(label: str, valor: float, estilo: str = "green") -> str:
    return f"""
    <div class="cost-card-{estilo}">
        <div class="metric-label">{label}</div>
        <div class="metric-value">${valor:,.4f}</div>
        <div class="metric-unit">por unidad de tiempo</div>
    </div>
    """


def convertir_tiempo(valor: float, unidad: str) -> tuple[float, float, float]:
    """
    Convierte un tiempo a horas, minutos y segundos según la unidad base.

    Args:
        valor:  Tiempo en la unidad base.
        unidad: "Horas", "Minutos" o "Segundos".

    Returns:
        Tupla (horas, minutos, segundos).
    """
    if unidad == "Horas":
        horas = valor
    elif unidad == "Minutos":
        horas = valor / 60
    else:  # Segundos
        horas = valor / 3600

    minutos = horas * 60
    segundos = horas * 3600
    return horas, minutos, segundos


def mostrar_metricas(resultados: dict, pn_func, pn_n: int, unidad: str, *pn_args) -> None:
    """Renderiza las tarjetas de métricas y la probabilidad Pn."""
    cols = st.columns(3)
    metricas_orden = ["rho", "P0", "L", "Lq", "W", "Wq"]

    for i, clave in enumerate(metricas_orden):
        if clave not in resultados:
            continue
        info = DESCRIPCIONES_METRICAS[clave]
        valor = resultados[clave]
        with cols[i % 3]:
            st.markdown(
                tarjeta_metrica(info["nombre"], formatear_numero(valor), info["unidad"]),
                unsafe_allow_html=True,
            )

    # Erlang C solo en M/M/c
    if "C_erlang" in resultados:
        st.markdown("")
        col_e, _ = st.columns([1, 2])
        with col_e:
            info = DESCRIPCIONES_METRICAS["C_erlang"]
            st.markdown(
                tarjeta_metrica(info["nombre"], formatear_numero(resultados["C_erlang"]), info["unidad"]),
                unsafe_allow_html=True,
            )

    # ── Tabla de conversión W y Wq ──
    st.markdown("---")
    st.markdown("#### ⏱️ Conversión de tiempos")
    W_h, W_m, W_s = convertir_tiempo(resultados["W"], unidad)
    Wq_h, Wq_m, Wq_s = convertir_tiempo(resultados["Wq"], unidad)

    col_t1, col_t2, col_t3, col_t4 = st.columns(4)
    with col_t1:
        st.markdown("**Métrica**")
        st.markdown("W (en sistema)")
        st.markdown("Wq (en cola)")
    with col_t2:
        st.markdown(f"**{unidad}**")
        st.markdown(f"`{formatear_numero(resultados['W'])}`")
        st.markdown(f"`{formatear_numero(resultados['Wq'])}`")
    with col_t3:
        st.markdown("**Minutos**")
        st.markdown(f"`{W_m:.4f}`")
        st.markdown(f"`{Wq_m:.4f}`")
    with col_t4:
        st.markdown("**Segundos**")
        st.markdown(f"`{W_s:.4f}`")
        st.markdown(f"`{Wq_s:.4f}`")

    # ── Probabilidad Pn ──
    st.markdown("---")
    col_pn, col_res = st.columns([1, 2])
    with col_pn:
        n_val = st.number_input(
            "Calcular P(n): valor de n",
            min_value=0,
            max_value=50,
            value=pn_n,
            step=1,
            key=f"pn_input_{id(pn_func)}",
        )
    with col_res:
        prob = pn_func(n_val, *pn_args)
        st.markdown(
            tarjeta_metrica(
                f"P(N = {n_val}) — Probabilidad de {n_val} clientes en sistema",
                formatear_numero(prob),
                "probabilidad",
            ),
            unsafe_allow_html=True,
        )


def mostrar_costos(L: float, Lq: float, c: int, Cw: float, Cs: float) -> None:
    """Muestra tarjetas de costos con ambas convenciones (igual que QM for Windows)."""
    costos = calcular_costos(L, Lq, c, Cw, Cs)

    # Costo de servicio (igual para ambas convenciones)
    col_s, _ = st.columns([1, 2])
    with col_s:
        st.markdown(
            tarjeta_costo(f"Costo de servicio  (Cs × {c})", costos["costo_servicio"], "green"),
            unsafe_allow_html=True,
        )

    st.markdown("#### Convención 1 — Costo por clientes en **cola** (Cw × Lq)")
    st.caption("Equivale a: *Labor + # WAITING × wait cost* en QM for Windows.")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(
            tarjeta_costo(f"Costo de espera  (Cw × Lq)", costos["costo_espera_lq"], "red"),
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            tarjeta_costo("Costo total  (Cs·c + Cw·Lq)", costos["costo_total_lq"], "gold"),
            unsafe_allow_html=True,
        )

    st.markdown("#### Convención 2 — Costo por clientes en **sistema** (Cw × L)")
    st.caption("Equivale a: *Labor + # IN SYSTEM × wait cost* en QM for Windows. "
               "Fuente: Hillier & Lieberman, cap. 17.")
    col3, col4 = st.columns(2)
    with col3:
        st.markdown(
            tarjeta_costo("Costo de espera  (Cw × L)", costos["costo_espera_l"], "red"),
            unsafe_allow_html=True,
        )
    with col4:
        st.markdown(
            tarjeta_costo("Costo total  (Cs·c + Cw·L)", costos["costo_total_l"], "gold"),
            unsafe_allow_html=True,
        )


def grafico_costos_vs_c(lambda_: float, mu: float, Cw: float, Cs: float) -> go.Figure:
    """Genera el gráfico interactivo de costo total vs número de servidores."""
    datos = costos_por_servidores(lambda_, mu, Cw, Cs, c_min=1, c_max=15)

    if not datos:
        return None

    cs = [d["c"] for d in datos]
    c_espera = [d["costo_espera_l"] for d in datos]
    c_servicio = [d["costo_servicio"] for d in datos]
    c_total = [d["costo_total_l"] for d in datos]

    idx_optimo = int(np.argmin(c_total))
    c_optimo = cs[idx_optimo]

    fig = go.Figure()

    fig.add_trace(go.Bar(
        name="Costo de espera (Cw·L)",
        x=cs,
        y=c_espera,
        marker_color="#e74c3c",
        opacity=0.8,
    ))
    fig.add_trace(go.Bar(
        name="Costo de servicio (Cs·c)",
        x=cs,
        y=c_servicio,
        marker_color="#27ae60",
        opacity=0.8,
    ))
    fig.add_trace(go.Scatter(
        name="Costo total",
        x=cs,
        y=c_total,
        mode="lines+markers",
        line=dict(color="#f39c12", width=3),
        marker=dict(size=8),
    ))

    # Marcar mínimo
    fig.add_vline(
        x=c_optimo,
        line_dash="dash",
        line_color="#00f2fe",
        annotation_text=f"  c óptimo = {c_optimo}",
        annotation_font_color="#00f2fe",
    )

    fig.update_layout(
        barmode="stack",
        title=dict(text="Análisis de costo total vs número de servidores", font=dict(size=16)),
        xaxis=dict(title="Número de servidores (c)", tickmode="linear", dtick=1),
        yaxis=dict(title="Costo por unidad de tiempo ($)"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        template="plotly_dark",
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        height=420,
    )

    return fig, c_optimo, datos[idx_optimo]


# ─── Sidebar ──────────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("## ⚙️ Parámetros del sistema")
    st.markdown("---")

    modelo = st.radio(
        "Seleccionar modelo",
        ["M/M/1 — Un servidor", "M/M/c — Múltiples servidores"],
        index=0,
    )
    es_mmc = modelo.startswith("M/M/c")

    st.markdown("### Tasas")
    lambda_ = st.number_input(
        "λ — Tasa de llegadas",
        min_value=0.01,
        max_value=1000.0,
        value=2.0,
        step=0.1,
        format="%.2f",
        help="Clientes que llegan por unidad de tiempo (distribución Poisson).",
    )
    mu = st.number_input(
        "μ — Tasa de servicio por servidor",
        min_value=0.01,
        max_value=1000.0,
        value=3.0,
        step=0.1,
        format="%.2f",
        help="Clientes atendidos por unidad de tiempo por cada servidor.",
    )

    c = 1
    if es_mmc:
        st.markdown("### Servidores")
        c = st.number_input(
            "c — Número de servidores",
            min_value=1,
            max_value=50,
            value=2,
            step=1,
            help="Servidores en paralelo (todos con tasa de servicio μ).",
        )

    st.markdown("### Costos")
    Cw = st.number_input(
        "Cw — Costo por cliente en sistema",
        min_value=0.0,
        value=10.0,
        step=1.0,
        format="%.2f",
        help="Costo por unidad de tiempo de tener un cliente en el sistema.",
    )
    Cs = st.number_input(
        "Cs — Costo por servidor",
        min_value=0.0,
        value=20.0,
        step=1.0,
        format="%.2f",
        help="Costo por unidad de tiempo de operar un servidor.",
    )

    st.markdown("### Unidad de tiempo")
    unidad_tiempo = st.selectbox(
        "Las tasas λ y μ están en:",
        ["Horas", "Minutos", "Segundos"],
        index=0,
        help="Se usa para convertir W y Wq a otras unidades.",
    )

    st.markdown("---")
    # Mostrar rho en tiempo real
    rho_actual = lambda_ / (c * mu)
    color_rho = "🟢" if rho_actual < 0.7 else ("🟡" if rho_actual < 1.0 else "🔴")
    st.markdown(f"**Factor de utilización ρ:** {color_rho} `{rho_actual:.4f}`")
    if rho_actual >= 1:
        st.error("⚠️ Sistema inestable (ρ ≥ 1)")


# ─── Cuerpo principal ─────────────────────────────────────────────────────────

st.markdown(
    '<div class="main-title">📊 Teoría de Colas</div>',
    unsafe_allow_html=True,
)
st.markdown(
    "Calculadora educativa para modelos **M/M/1** y **M/M/c** — "
    "con métricas de desempeño, análisis de costos y teoría integrada."
)
st.markdown('<hr class="gradient">', unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
# PESTAÑA M/M/1
# ═══════════════════════════════════════════════════════════════════════════════

if not es_mmc:
    st.markdown("## Modelo M/M/1")
    st.markdown(
        "Cola con **un solo servidor**, llegadas Poisson (λ), tiempos de servicio "
        "exponenciales (μ), capacidad ilimitada, disciplina FIFO."
    )

    try:
        res = calcular_mm1(lambda_, mu)
    except ValueError as e:
        st.error(f"🚫 {e}")
        st.stop()

    tab_res, tab_glosario, tab_costos, tab_teoria = st.tabs(
        ["📈 Resultados", "📖 Glosario", "💰 Análisis de costos", "📚 Teoría y fórmulas"]
    )

    # ── Resultados ──
    with tab_res:
        st.markdown("### Métricas de desempeño")
        mostrar_metricas(res, pn_mm1, 3, unidad_tiempo, lambda_, mu)

    # ── Glosario ──
    with tab_glosario:
        mostrar_glosario(incluir_erlang=False)

    # ── Costos ──
    with tab_costos:
        mostrar_costos(res["L"], res["Lq"], 1, Cw, Cs)

    # ── Teoría ──
    with tab_teoria:
        st.markdown("### Supuestos del modelo M/M/1")
        st.markdown(
            "- Llegadas: proceso de Poisson con tasa λ (intervalos exponenciales).\n"
            "- Tiempos de servicio: distribución exponencial con media 1/μ.\n"
            "- Un solo servidor, cola infinita, disciplina FIFO.\n"
            "- Condición de estabilidad: **ρ = λ/μ < 1**."
        )

        st.markdown("### Fórmulas")

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Factor de utilización**")
            st.latex(r"\rho = \frac{\lambda}{\mu}")

            st.markdown("**Probabilidad de sistema vacío**")
            st.latex(r"P_0 = 1 - \rho")

            st.markdown("**Probabilidad de n clientes**")
            st.latex(r"P_n = (1 - \rho)\,\rho^n")

            st.markdown("**Clientes promedio en sistema**")
            st.latex(r"L = \frac{\rho}{1-\rho} = \frac{\lambda}{\mu - \lambda}")

        with col2:
            st.markdown("**Clientes promedio en cola**")
            st.latex(r"L_q = \frac{\rho^2}{1-\rho} = \frac{\lambda^2}{\mu(\mu-\lambda)}")

            st.markdown("**Tiempo promedio en sistema**")
            st.latex(r"W = \frac{1}{\mu - \lambda}")

            st.markdown("**Tiempo promedio en cola**")
            st.latex(r"W_q = \frac{\lambda}{\mu(\mu - \lambda)}")

            st.markdown("**Ley de Little**")
            st.latex(r"L = \lambda W \qquad L_q = \lambda W_q")

        st.markdown("### Valores calculados con los parámetros actuales")
        st.markdown(
            f"λ = {lambda_}, μ = {mu} &nbsp;→&nbsp; "
            f"ρ = {formatear_numero(res['rho'])}, "
            f"L = {formatear_numero(res['L'])}, "
            f"Lq = {formatear_numero(res['Lq'])}, "
            f"W = {formatear_numero(res['W'])}, "
            f"Wq = {formatear_numero(res['Wq'])}"
        )


# ═══════════════════════════════════════════════════════════════════════════════
# PESTAÑA M/M/c
# ═══════════════════════════════════════════════════════════════════════════════

else:
    st.markdown(f"## Modelo M/M/c  (c = {c} servidores)")
    st.markdown(
        f"Cola con **{c} servidores en paralelo**, llegadas Poisson (λ), tiempos de servicio "
        "exponenciales (μ por servidor), capacidad ilimitada, disciplina FIFO."
    )

    try:
        res = calcular_mmc(lambda_, mu, c)
    except ValueError as e:
        st.error(f"🚫 {e}")
        st.stop()

    tab_res, tab_glosario, tab_costos, tab_teoria = st.tabs(
        ["📈 Resultados", "📖 Glosario", "💰 Análisis de costos", "📚 Teoría y fórmulas"]
    )

    # ── Resultados ──
    with tab_res:
        st.markdown("### Métricas de desempeño")
        mostrar_metricas(res, pn_mmc, 3, unidad_tiempo, lambda_, mu, c)

    # ── Glosario ──
    with tab_glosario:
        mostrar_glosario(incluir_erlang=True)

    # ── Costos ──
    with tab_costos:
        mostrar_costos(res["L"], res["Lq"], c, Cw, Cs)

        st.markdown("---")
        st.markdown("### Costo total vs número de servidores")
        st.markdown(
            "El siguiente gráfico muestra cómo varía el costo total al cambiar c de 1 a 15 "
            "servidores (solo se muestran valores estables con ρ < 1)."
        )

        resultado_grafico = grafico_costos_vs_c(lambda_, mu, Cw, Cs)

        if resultado_grafico:
            fig, c_opt, datos_opt = resultado_grafico
            st.plotly_chart(fig, use_container_width=True)

            st.success(
                f"✅ **Número óptimo de servidores: c = {c_opt}** — "
                f"Costo mínimo (conv. 2) = ${datos_opt['costo_total_l']:,.4f}/ut "
                f"(espera Cw·L: ${datos_opt['costo_espera_l']:,.4f} + "
                f"servicio: ${datos_opt['costo_servicio']:,.4f})"
            )

            if c != c_opt:
                exceso = calcular_costos(res["L"], res["Lq"], c, Cw, Cs)["costo_total_l"] - datos_opt["costo_total_l"]
                st.info(
                    f"Con c = {c} servidores (selección actual) el costo es "
                    f"${exceso:,.4f}/ut más alto que con el c óptimo."
                )
        else:
            st.warning("No hay valores de c estables para graficar con los parámetros actuales.")

    # ── Teoría ──
    with tab_teoria:
        st.markdown("### Supuestos del modelo M/M/c")
        st.markdown(
            "- Llegadas: proceso de Poisson con tasa λ.\n"
            "- Tiempos de servicio: exponencial con media 1/μ (igual para todos los servidores).\n"
            "- c servidores idénticos en paralelo, cola infinita, disciplina FIFO.\n"
            "- Condición de estabilidad: **ρ = λ/(c·μ) < 1**."
        )

        st.markdown("### Fórmulas")
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Intensidad de tráfico e utilización**")
            st.latex(r"a = \frac{\lambda}{\mu}, \qquad \rho = \frac{a}{c} = \frac{\lambda}{c\mu}")

            st.markdown("**Probabilidad de sistema vacío**")
            st.latex(
                r"P_0 = \left[\sum_{n=0}^{c-1}\frac{a^n}{n!} + "
                r"\frac{a^c}{c!\,(1-\rho)}\right]^{-1}"
            )

            st.markdown("**Probabilidad de n clientes**")
            st.latex(
                r"P_n = \begin{cases}"
                r"\dfrac{a^n}{n!}\,P_0 & n \leq c \\[6pt]"
                r"\dfrac{a^n}{c!\,c^{n-c}}\,P_0 & n > c"
                r"\end{cases}"
            )

        with col2:
            st.markdown("**Fórmula de Erlang C (prob. de esperar)**")
            st.latex(
                r"C(c,a) = \frac{a^c}{c!\,(1-\rho)}\,P_0"
            )

            st.markdown("**Clientes promedio en cola y sistema**")
            st.latex(r"L_q = C(c,a)\,\frac{\rho}{1-\rho}")
            st.latex(r"L = L_q + \frac{\lambda}{\mu}")

            st.markdown("**Tiempos promedio**")
            st.latex(r"W_q = \frac{L_q}{\lambda}, \qquad W = W_q + \frac{1}{\mu}")

        a_actual = lambda_ / mu
        st.markdown("### Valores calculados con los parámetros actuales")
        st.markdown(
            f"λ = {lambda_}, μ = {mu}, c = {c} &nbsp;→&nbsp; "
            f"a = {formatear_numero(a_actual)}, "
            f"ρ = {formatear_numero(res['rho'])}, "
            f"C(c,a) = {formatear_numero(res['C_erlang'])}, "
            f"L = {formatear_numero(res['L'])}, "
            f"Lq = {formatear_numero(res['Lq'])}, "
            f"W = {formatear_numero(res['W'])}, "
            f"Wq = {formatear_numero(res['Wq'])}"
        )


# ─── Footer ───────────────────────────────────────────────────────────────────

st.markdown("---")
st.markdown(
    "<small>📖 Referencias: Hillier & Lieberman (2021), *Introduction to Operations Research*, cap. 17. "
    "| Taha (2017), *Operations Research: An Introduction*, cap. 15.</small>",
    unsafe_allow_html=True,
)
