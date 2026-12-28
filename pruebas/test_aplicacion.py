"""Pruebas funcionales que usan los pipelines exportados y la interfaz real de Streamlit."""

from pathlib import Path
import sys
import unittest

import numpy as np
import pandas as pd
from streamlit.testing.v1 import AppTest

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from inferencia import cargar_artefactos, evaluar_pedido

PEDIDO = dict(
    origen="SP",
    destino="RJ",
    dia="Lunes",
    plazo_dias=35,
    horas_aprobacion=1.5,
    precio_brl=159.0,
    flete_brl=24.0,
    articulos=1,
    vendedores=1,
)


class PruebaSimulador(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.modelos, cls.informe = cargar_artefactos(RAIZ / "artefactos")

    def test_paridad_con_pipelines_del_notebook(self):
        for plazo in [1, 14, 35, 60]:
            pedido = dict(PEDIDO, plazo_dias=plazo)
            resultados = evaluar_pedido(pedido, self.modelos, self.informe)
            self.assertEqual(len(resultados), 3)
            x = pd.DataFrame(
                [dict(pedido, interestatal=1)], columns=self.informe["campos"]
            )
            for fila in resultados:
                modelo = self.modelos[fila["Modelo"]]
                # Los cálculos en paralelo pueden variar en el último decimal.
                esperado = float(modelo.predict_proba(x)[0, 1])
                self.assertAlmostEqual(fila["Puntaje"], esperado, delta=1e-12)
                self.assertEqual(fila["Alerta"], fila["Puntaje"] >= fila["Umbral"])

    def test_entradas_incoherentes(self):
        for cambio in [
            dict(vendedores=2),
            dict(plazo_dias=-1),
            dict(origen="??"),
            dict(flete_brl=np.nan),
            dict(articulos=1.5),
            dict(dia="Early"),
        ]:
            with self.subTest(cambio=cambio), self.assertRaises(ValueError):
                evaluar_pedido(dict(PEDIDO, **cambio), self.modelos, self.informe)

    def test_interaccion_con_streamlit(self):
        app = AppTest.from_file(str(RAIZ / "app.py"), default_timeout=30).run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.session_state["simulacion"]["filas"]), 3)
        plazo = next(w for w in app.number_input if "Plazo prometido" in w.label)
        enviar = next(b for b in app.button if b.label == "Calcular riesgo")
        plazo.set_value(14)
        enviar.click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.session_state["simulacion"]["pedido"]["plazo_dias"], 14)
        self.assertEqual(app.session_state["anterior"]["pedido"]["plazo_dias"], 35)
        vendedor = next(
            w for w in app.number_input if w.label == "Número de vendedores"
        )
        vendedor.set_value(2)
        next(b for b in app.button if b.label == "Calcular riesgo").click().run()
        self.assertTrue(app.error)
        self.assertEqual(app.session_state["simulacion"]["pedido"]["vendedores"], 1)
        self.assertFalse(app.exception)


if __name__ == "__main__":
    unittest.main()
