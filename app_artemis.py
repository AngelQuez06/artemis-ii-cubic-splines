"""Interfaz interactiva en Streamlit para el Simulador Misión Artemis II."""

import numpy as np
import pandas as pd
import streamlit as st

from graficos import crear_figura_2d, crear_figura_3d
from mision_artemis import (
    DURACION_MISION_DIAS,
    RADIO_LUNA_U,
    RADIO_TIERRA_U,
    calcular_telemetria,
    generar_trayectoria_artemis,
)

st.set_page_config(page_title="Simulador Artemis II", layout="wide")
st.title("Simulador Misión Artemis II")
st.caption(
    "Modelo cinemático de trayectoria de retorno libre mediante Splines Cúbicos Naturales Parametrizados "
    "(1 unidad espacial = 1,000 km; aproximación geométrica $C^2$, no integrador gravitacional)."
)


@st.cache_data
def obtener_trayectoria_cacheada(inclinacion: float, cruce_x: float) -> dict:
    return generar_trayectoria_artemis(inclinacion=inclinacion, cruce_x=cruce_x)


# Panel lateral de control
st.sidebar.header("Panel de Control de Vuelo")
inclinacion = st.sidebar.slider("Inclinación Orbital (Eje Z, 10³ km)", min_value=0, max_value=80, value=15)
cruce_x = st.sidebar.slider("Punto de Cruce (Eje X, 10³ km)", min_value=100, max_value=250, value=180)

st.sidebar.header("Tiempo de Misión")
dias_objetivo = st.sidebar.slider(
    "Días de vuelo transcurridos",
    min_value=0.0,
    max_value=DURACION_MISION_DIAS,
    value=4.0,
    step=0.1,
)

# Cálculo de trayectoria y selección exacta de índice (sin desfase off-by-one)
tray = obtener_trayectoria_cacheada(inclinacion, cruce_x)
resolucion = len(tray["t"])
idx = int(round((dias_objetivo / DURACION_MISION_DIAS) * (resolucion - 1)))
idx = min(max(idx, 0), resolucion - 1)

tel = calcular_telemetria(tray, idx)
dist_luna_u = tel["dist_luna_km"] / 1000.0
dist_tierra_u = tel["dist_tierra_km"] / 1000.0

# Estado de navegación
st.subheader("Estado de Navegación")
if dias_objetivo >= DURACION_MISION_DIAS:
    st.success(
        f"Reentrada y acuatizaje confirmados. Distancia al centro terrestre: {tel['dist_tierra_km']:,.0f} km."
    )
elif dist_tierra_u < RADIO_TIERRA_U and 0.1 < dias_objetivo < DURACION_MISION_DIAS - 0.1:
    st.error(f"Colisión con la Tierra. Distancia al centro: {tel['dist_tierra_km']:,.0f} km.")
elif dist_luna_u < RADIO_LUNA_U:
    st.error(f"Impacto lunar detectado. Distancia al centro lunar: {tel['dist_luna_km']:,.0f} km.")
elif dist_luna_u <= 15.0:
    st.warning(
        f"Máximo acercamiento (Perilunio). Sobrevuelo lunar a {tel['dist_luna_km']:,.0f} km del centro "
        f"({tel['dist_luna_km'] - RADIO_LUNA_U * 1000:,.0f} km de altitud)."
    )
else:
    st.info(
        f"Navegando en espacio profundo. Distancia a la Tierra: {tel['dist_tierra_km']:,.0f} km | "
        f"Distancia a la Luna: {tel['dist_luna_km']:,.0f} km."
    )

# Visor 3D principal
st.plotly_chart(crear_figura_3d(tray, idx), width="stretch")

# Pestañas de análisis 2D y telemetría
tab1, tab2 = st.tabs(["Análisis Gráfico 2D", "Cinemática y Telemetría"])

with tab1:
    col_izq, col_der = st.columns(2)
    with col_izq:
        st.plotly_chart(crear_figura_2d(tray, idx, "y", "Plano X-Y (Planta)"), width="stretch")
    with col_der:
        st.plotly_chart(crear_figura_2d(tray, idx, "z", "Plano X-Z (Perfil Orbital)"), width="stretch")

with tab2:
    st.markdown("### Detalles de Vuelo en Tiempo Real")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Velocidad Relativa", f"{tel['velocidad_kmh']:,.1f} km/h", delta=f"{tel['delta_v_kmh']:+.2f} km/h")
    c2.metric("Aceleración", f"{tel['aceleracion_kmh2']:,.2f} km/h²")
    c3.metric("Fuerza G Aparente", f"{tel['fuerzas_g']:.5f} G")
    c4.metric("Odómetro", f"{tel['odometro_km']:,.0f} km")

    st.markdown("---")
    st.markdown("### Coordenada Actual del Vehículo")
    col_x, col_y, col_z = st.columns(3)
    col_x.metric("Posición X", f"{tray['x'][idx] * 1000:,.2f} km")
    col_y.metric("Posición Y", f"{tray['y'][idx] * 1000:,.2f} km")
    col_z.metric("Posición Z", f"{tray['z'][idx] * 1000:,.2f} km")
    st.markdown("---")

    st.markdown("### Sistema de Coordenadas")
    df_telemetria = pd.DataFrame({
        "Tiempo (Días)": np.round(tray["t"][: idx + 1], 2),
        "Coordenada X (km)": np.round(tray["x"][: idx + 1] * 1000, 2),
        "Coordenada Y (km)": np.round(tray["y"][: idx + 1] * 1000, 2),
        "Coordenada Z (km)": np.round(tray["z"][: idx + 1] * 1000, 2),
    })
    st.dataframe(df_telemetria, width="stretch")

    st.download_button(
        label="Descargar Telemetría (CSV)",
        data=df_telemetria.to_csv(index=False).encode("utf-8"),
        file_name="artemisII_telemetria.csv",
        mime="text/csv",
    )

# Motor matemático interno
st.markdown("---")
with st.expander("Ver Motor Matemático Interno"):
    st.markdown(
        "El sistema resuelve $AM = B$ mediante **Eliminación Gaussiana con Pivoteo Parcial** "
        "garantizando continuidad $C^0$, $C^1$ y $C^2$ con condiciones de frontera naturales ($M_0 = M_n = 0$)."
    )
    col_mat1, col_mat2 = st.columns(2)
    with col_mat1:
        st.write("Matriz Tridiagonal A (intervalos de tiempo):", tray["A"])
        st.write("Momentos M_x (segundas derivadas):", np.round(tray["M_x"], 4))
        st.write("Momentos M_y (segundas derivadas):", np.round(tray["M_y"], 4))
        st.write("Momentos M_z (segundas derivadas):", np.round(tray["M_z"], 4))
    with col_mat2:
        st.write("Vector Resultante B (Eje X):", np.round(tray["B_x"], 4))
        st.write("Vector Resultante B (Eje Y):", np.round(tray["B_y"], 4))
        st.write("Vector Resultante B (Eje Z):", np.round(tray["B_z"], 4))
