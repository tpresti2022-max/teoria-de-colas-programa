# 📊 Teoría de Colas — Calculadora Educativa

Aplicación web educativa para resolver ejercicios de **Teoría de Colas** (modelos M/M/1 y M/M/c)
con análisis de costos, visualizaciones interactivas y teoría integrada.

Construida con Python y Streamlit — desplegable en un clic.

---

## Características

- **M/M/1**: métricas completas (ρ, L, Lq, W, Wq, P₀, Pₙ) con fórmulas en LaTeX.
- **M/M/c**: mismas métricas más la Fórmula de Erlang C.
- **Análisis de costos**: costo de espera (Cw·L), costo de servicio (Cs·c) y costo total.
- **Gráfico interactivo**: costo total vs número de servidores (busca el c óptimo automáticamente).
- **Validación en tiempo real**: detecta y explica sistemas inestables (ρ ≥ 1).
- **Explicaciones pedagógicas** de cada métrica en lenguaje claro.
- Interfaz completamente en **español**.

---

## Ejecutar localmente

### 1. Clonar el repositorio

```bash
git clone <tu-repo>
cd teoria-colas
```

### 2. Crear entorno virtual e instalar dependencias

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Ejecutar la aplicación

```bash
streamlit run app.py
```

Se abrirá automáticamente en `http://localhost:8501`.

---

## Desplegar en Streamlit Community Cloud (gratis)

1. Subí el proyecto a un repositorio **público** en GitHub.
2. Entrá a [share.streamlit.io](https://share.streamlit.io) e iniciá sesión con tu cuenta de GitHub.
3. Hacé clic en **"New app"**, seleccioná tu repositorio y el archivo `app.py`.
4. Hacé clic en **"Deploy"** — en 2 minutos tenés un link para compartir.

> **Requisito:** el repositorio debe tener `requirements.txt` en la raíz (ya incluido).

---

## Estructura del proyecto

```
teoria-colas/
├── app.py                  # Aplicación principal de Streamlit
├── models/
│   ├── __init__.py
│   ├── mm1.py              # Cálculos M/M/1
│   ├── mmc.py              # Cálculos M/M/c
│   └── costs.py            # Análisis de costos
├── utils/
│   ├── __init__.py
│   └── formatting.py       # Formateo y descripciones pedagógicas
├── requirements.txt
├── .gitignore
└── README.md
```

---

## Convención de costos

Siguiendo a **Hillier & Lieberman** (2021, cap. 17):

| Componente | Fórmula | Descripción |
|---|---|---|
| Costo de espera | Cw × L | Costo por tener clientes en el sistema |
| Costo de servicio | Cs × c | Costo de operar los servidores |
| **Costo total** | **Cw·L + Cs·c** | Costo operativo total por unidad de tiempo |

---

## Ejemplo de validación (M/M/1)

Con λ = 2, μ = 3:

| Métrica | Valor esperado (libro) | App |
|---|---|---|
| ρ | 0.6667 | 0.6667 |
| L | 2.0000 | 2.0000 |
| Lq | 1.3333 | 1.3333 |
| W | 1.0000 | 1.0000 |
| Wq | 0.6667 | 0.6667 |

---

## Dependencias

- [Streamlit](https://streamlit.io/) — framework web
- [NumPy](https://numpy.org/) — operaciones numéricas
- [Plotly](https://plotly.com/python/) — gráficos interactivos
