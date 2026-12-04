"""Pruebas unitarias para el motor de splines cúbicos y el modelo Artemis II."""

import unittest
import numpy as np

from splines_math import (
    calcular_spline_natural,
    evaluar_cinematica_spline,
    evaluar_spline,
)
from mision_artemis import (
    RADIO_LUNA_U,
    calcular_telemetria,
    generar_trayectoria_artemis,
)


class TestSplinesNaturales(unittest.TestCase):
    def test_interpolacion_exacta_en_nodos_c0(self):
        ti = np.array([1.0, 2.0, 3.0, 5.0])
        yi = np.array([3.0, 6.0, 19.0, 99.0])
        coef, M, _, _ = calcular_spline_natural(ti, yi)

        self.assertAlmostEqual(M[0], 0.0, places=10)
        self.assertAlmostEqual(M[-1], 0.0, places=10)
        for t_val, y_val in zip(ti, yi):
            self.assertAlmostEqual(evaluar_spline(t_val, ti, coef), y_val, places=10)

    def test_continuidad_c1_y_c2_en_nodos_internos(self):
        ti = np.array([0.0, 2.5, 5.0, 7.5, 10.0])
        yi = np.array([-5.0, 180.0, 394.0, 180.0, -5.0])
        coef, _, _, _ = calcular_spline_natural(ti, yi)

        for i in range(len(ti) - 2):
            h = ti[i + 1] - ti[i]
            a_l, b_l, c_l, d_l = coef[i]
            a_r, b_r, c_r, d_r = coef[i + 1]

            # C0
            self.assertAlmostEqual(a_l * h**3 + b_l * h**2 + c_l * h + d_l, d_r, places=8)
            # C1
            self.assertAlmostEqual(3 * a_l * h**2 + 2 * b_l * h + c_l, c_r, places=8)
            # C2
            self.assertAlmostEqual(6 * a_l * h + 2 * b_l, 2 * b_r, places=8)

    def test_derivadas_analiticas_contra_diferencias_centrales(self):
        ti = np.array([0.0, 1.0, 2.0, 3.0])
        yi = np.array([0.0, 2.0, 1.0, 4.0])
        coef, _, _, _ = calcular_spline_natural(ti, yi)

        t_eval = np.array([1.5])
        _, v, a = evaluar_cinematica_spline(t_eval, ti, coef)
        eps = 1e-5
        v_num = (evaluar_spline(1.5 + eps, ti, coef) - evaluar_spline(1.5 - eps, ti, coef)) / (2 * eps)
        self.assertAlmostEqual(v[0], v_num, places=6)
        self.assertTrue(np.isfinite(a[0]))


class TestMisionArtemis(unittest.TestCase):
    def test_trayectoria_defecto_no_impacta_luna_y_regresa(self):
        tray = generar_trayectoria_artemis(inclinacion=15.0, cruce_x=180.0, resolucion=1001)
        tel_perilunio = calcular_telemetria(tray, 500)  # día 5.0
        tel_final = calcular_telemetria(tray, 1000)     # día 10.0

        self.assertGreater(tel_perilunio["dist_luna_km"] / 1000.0, RADIO_LUNA_U)
        self.assertLess(tel_final["dist_tierra_km"], 10_000.0)
        self.assertGreater(tel_final["odometro_km"], 700_000.0)


if __name__ == "__main__":
    unittest.main()
