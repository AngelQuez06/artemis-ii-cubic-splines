"""Modelo cinemático de la trayectoria de retorno libre Artemis II y su telemetría."""

import numpy as np
from splines_math import calcular_spline_natural, evaluar_cinematica_spline

# Escala espacial: 1 unidad = 1,000 km; escala temporal: días
RADIO_TIERRA_U = 6.371        # 6,371 km
RADIO_LUNA_U = 1.737          # 1,737.4 km
DISTANCIA_LUNA_U = 384.4      # 384,400 km (distancia media Tierra-Luna)
POS_LUNA = (DISTANCIA_LUNA_U, 0.0, 0.0)
DURACION_MISION_DIAS = 10.0


def generar_trayectoria_artemis(inclinacion: float, cruce_x: float, resolucion: int = 1001) -> dict:
    """Genera la trayectoria 3D parametrizada y sus derivadas analíticas exactas."""
    t_nodos = np.linspace(0.0, DURACION_MISION_DIAS, 5)
    # Nodos de retorno libre: parte cerca de órbita terrestre (~7,071 km del centro),
    # rodea la cara oculta lunar (~9,600 km del centro lunar) y regresa a reentrada terrestre.
    x_nodos = np.array([-5.0, float(cruce_x), 394.0, float(cruce_x), -5.0])
    y_nodos = np.array([5.0, -55.0, 0.0, 55.0, -5.0])
    z_nodos = np.array([0.0, float(inclinacion), 0.0, -float(inclinacion), 0.0])

    coef_x, M_x, A, B_x = calcular_spline_natural(t_nodos, x_nodos)
    coef_y, M_y, _, B_y = calcular_spline_natural(t_nodos, y_nodos)
    coef_z, M_z, _, B_z = calcular_spline_natural(t_nodos, z_nodos)

    t = np.linspace(0.0, DURACION_MISION_DIAS, resolucion)
    x, vx, ax = evaluar_cinematica_spline(t, t_nodos, coef_x)
    y, vy, ay = evaluar_cinematica_spline(t, t_nodos, coef_y)
    z, vz, az = evaluar_cinematica_spline(t, t_nodos, coef_z)

    return {
        "t_nodos": t_nodos,
        "x_nodos": x_nodos,
        "y_nodos": y_nodos,
        "z_nodos": z_nodos,
        "t": t,
        "x": x, "y": y, "z": z,
        "vx": vx, "vy": vy, "vz": vz,
        "ax": ax, "ay": ay, "az": az,
        "A": A,
        "B_x": B_x, "B_y": B_y, "B_z": B_z,
        "M_x": M_x, "M_y": M_y, "M_z": M_z,
        "coef_x": coef_x, "coef_y": coef_y, "coef_z": coef_z,
    }


def calcular_telemetria(tray: dict, idx: int) -> dict:
    """Calcula la telemetría instantánea y acumulada en el índice idx usando derivadas analíticas."""
    vx, vy, vz = tray["vx"], tray["vy"], tray["vz"]
    ax, ay, az = tray["ax"], tray["ay"], tray["az"]
    x, y, z = tray["x"], tray["y"], tray["z"]

    v_mag_dia = float(np.sqrt(vx[idx]**2 + vy[idx]**2 + vz[idx]**2))
    velocidad_kmh = v_mag_dia * (1000.0 / 24.0)

    if idx > 0:
        v_ant_kmh = float(np.sqrt(vx[idx - 1]**2 + vy[idx - 1]**2 + vz[idx - 1]**2)) * (1000.0 / 24.0)
        delta_v_kmh = velocidad_kmh - v_ant_kmh
    else:
        delta_v_kmh = 0.0

    a_mag_dia2 = float(np.sqrt(ax[idx]**2 + ay[idx]**2 + az[idx]**2))
    aceleracion_kmh2 = a_mag_dia2 * (1000.0 / 576.0)
    fuerzas_g = (a_mag_dia2 * (1_000_000.0 / (86400.0**2))) / 9.81

    if idx > 0:
        seg = np.sqrt(
            np.diff(x[: idx + 1])**2
            + np.diff(y[: idx + 1])**2
            + np.diff(z[: idx + 1])**2
        )
        odometro_km = float(np.sum(seg)) * 1000.0
    else:
        odometro_km = 0.0

    dist_tierra_km = float(np.sqrt(x[idx]**2 + y[idx]**2 + z[idx]**2)) * 1000.0
    dist_luna_km = float(np.sqrt((x[idx] - POS_LUNA[0])**2 + y[idx]**2 + z[idx]**2)) * 1000.0

    return {
        "velocidad_kmh": velocidad_kmh,
        "delta_v_kmh": delta_v_kmh,
        "aceleracion_kmh2": aceleracion_kmh2,
        "fuerzas_g": fuerzas_g,
        "odometro_km": odometro_km,
        "dist_tierra_km": dist_tierra_km,
        "dist_luna_km": dist_luna_km,
    }
