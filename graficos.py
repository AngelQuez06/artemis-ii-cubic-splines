"""Funciones de visualización 3D y 2D con Plotly."""

import numpy as np
import plotly.graph_objects as go
from mision_artemis import POS_LUNA, RADIO_LUNA_U, RADIO_TIERRA_U


def crear_superficie_planeta(radio: float, cx: float, cy: float, cz: float, tipo: str) -> go.Surface:
    """Genera una esfera 3D con textura procedimental e iluminación WebGL."""
    u = np.linspace(0.0, 2.0 * np.pi, 40)
    v = np.linspace(0.0, np.pi, 40)
    x = radio * np.outer(np.cos(u), np.sin(v)) + cx
    y = radio * np.outer(np.sin(u), np.sin(v)) + cy
    z = radio * np.outer(np.ones_like(u), np.cos(v)) + cz

    if tipo == "tierra":
        surf_color = np.outer(np.sin(u * 4.0), np.cos(v * 3.0))
        cscale = [[0.0, "#0d2b45"], [0.3, "#1f77b4"], [0.5, "#2ca02c"], [1.0, "#1b5e20"]]
    else:
        surf_color = np.outer(np.cos(u * 6.0), np.sin(v * 6.0))
        cscale = [[0.0, "#3a3a3a"], [0.5, "#7f7f7f"], [1.0, "#d3d3d3"]]

    return go.Surface(
        x=x, y=y, z=z,
        surfacecolor=surf_color,
        colorscale=cscale,
        showscale=False,
        hoverinfo="skip",
        lighting=dict(ambient=0.6, diffuse=0.8, roughness=0.4, specular=0.6, fresnel=0.4),
    )


def crear_figura_3d(tray: dict, idx: int) -> go.Figure:
    """Construye el visor espacial 3D a escala real de Tierra, Luna y trayectoria Orion."""
    x, y, z = tray["x"], tray["y"], tray["z"]
    fig = go.Figure()

    fig.add_trace(crear_superficie_planeta(RADIO_TIERRA_U, 0.0, 0.0, 0.0, "tierra"))
    fig.add_trace(crear_superficie_planeta(RADIO_LUNA_U, *POS_LUNA, "luna"))

    # Trayectoria futura proyectada (contexto completo)
    fig.add_trace(go.Scatter3d(
        x=x, y=y, z=z,
        mode="lines",
        line=dict(color="rgba(255, 75, 75, 0.28)", width=3, dash="dot"),
        name="Ruta proyectada",
    ))
    # Trayectoria recorrida hasta el instante actual
    fig.add_trace(go.Scatter3d(
        x=x[: idx + 1], y=y[: idx + 1], z=z[: idx + 1],
        mode="lines",
        line=dict(color="#ff4b4b", width=5),
        name="Recorrido Artemis II",
    ))
    # Posición actual de la nave Orion
    fig.add_trace(go.Scatter3d(
        x=[x[idx]], y=[y[idx]], z=[z[idx]],
        mode="markers",
        marker=dict(size=7, color="#ffd700", symbol="diamond"),
        name="Nave Orion",
    ))

    axis_style = dict(
        showbackground=False,
        gridcolor="rgba(128, 128, 128, 0.2)",
        zerolinecolor="rgba(128, 128, 128, 0.4)",
    )
    fig.update_layout(
        title="Visor Espacial Principal 3D (1 unidad = 1,000 km)",
        scene=dict(
            aspectmode="data",
            xaxis=dict(**axis_style, title="X (10³ km)"),
            yaxis=dict(**axis_style, title="Y (10³ km)"),
            zaxis=dict(**axis_style, title="Z (10³ km)"),
            bgcolor="rgba(0,0,0,0)",
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=560,
        margin=dict(l=0, r=0, b=0, t=40),
    )
    return fig


def crear_figura_2d(tray: dict, idx: int, eje_vertical: str, titulo: str) -> go.Figure:
    """Construye una proyección 2D (X-Y planta o X-Z perfil) de forma uniforme."""
    x = tray["x"]
    v = tray[eje_vertical]

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=[0.0], y=[0.0], mode="markers",
        marker=dict(size=18, color="#1f77b4"), name="Tierra",
    ))
    fig.add_trace(go.Scatter(
        x=[POS_LUNA[0]], y=[0.0], mode="markers",
        marker=dict(size=10, color="#7f7f7f"), name="Luna",
    ))
    fig.add_trace(go.Scatter(
        x=x, y=v, mode="lines",
        line=dict(color="rgba(255, 75, 75, 0.3)", width=2, dash="dot"),
        name="Ruta proyectada",
    ))
    fig.add_trace(go.Scatter(
        x=x[: idx + 1], y=v[: idx + 1], mode="lines",
        line=dict(color="#ff4b4b", width=3), name="Artemis II",
    ))
    fig.add_trace(go.Scatter(
        x=[x[idx]], y=[v[idx]], mode="markers",
        marker=dict(size=10, color="#ffd700", symbol="diamond"), name="Orion",
    ))
    fig.update_layout(
        title=titulo,
        height=380,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(title="X (10³ km)", gridcolor="rgba(128, 128, 128, 0.2)"),
        yaxis=dict(title=f"{eje_vertical.upper()} (10³ km)", gridcolor="rgba(128, 128, 128, 0.2)"),
    )
    return fig
