"""Carga los pipelines propios del proyecto y aplica las mismas columnas que en entrenamiento."""

from pathlib import Path
from numbers import Real
import hashlib
import json
import math

import joblib
import pandas as pd


def cargar_artefactos(carpeta):
    carpeta = Path(carpeta)
    with (carpeta / "resultados.json").open(encoding="utf-8") as fuente:
        informe = json.load(fuente)
    # El archivo joblib procede del notebook incluido en este mismo repositorio.
    archivo = carpeta / "modelos.joblib"
    if hashlib.sha256(archivo.read_bytes()).hexdigest() != informe["sha256_modelos"]:
        raise ValueError(
            "Los modelos difieren de la versión documentada en resultados.json."
        )
    modelos = joblib.load(archivo)
    if set(modelos) != set(informe["ajustes"]):
        raise ValueError(
            "Los modelos y los metadatos pertenecen a ejecuciones distintas."
        )
    return modelos, informe


def evaluar_pedido(pedido, modelos, informe):
    """Devuelve un puntaje y una alerta por modelo. No modifica el pedido recibido."""
    campos = informe["campos"]
    entrada = dict(pedido)
    for campo in [
        "plazo_dias",
        "horas_aprobacion",
        "articulos",
        "vendedores",
        "precio_brl",
        "flete_brl",
    ]:
        valor = entrada.get(campo)
        if (
            isinstance(valor, bool)
            or not isinstance(valor, Real)
            or not math.isfinite(valor)
            or valor < 0
        ):
            raise ValueError(
                "Los plazos, cantidades e importes deben ser números finitos y positivos o cero."
            )
    for campo in ["plazo_dias", "articulos", "vendedores"]:
        if not float(entrada[campo]).is_integer():
            raise ValueError(
                "El plazo, los artículos y los vendedores deben ser cantidades enteras."
            )
    if not 1 <= entrada["vendedores"] <= entrada["articulos"]:
        raise ValueError(
            "Debe haber al menos un vendedor y su cantidad no puede superar la cantidad de artículos."
        )
    if entrada["precio_brl"] <= 0:
        raise ValueError("El valor de la mercancía debe ser mayor que cero.")
    if (
        entrada.get("origen") not in informe["estados"]
        or entrada.get("destino") not in informe["estados"]
    ):
        raise ValueError(
            "Selecciona estados brasileños incluidos en los datos de entrenamiento."
        )
    if entrada.get("dia") not in informe["dias"]:
        raise ValueError("Selecciona un día de la semana válido.")
    entrada["interestatal"] = int(entrada["origen"] != entrada["destino"])
    fila = pd.DataFrame([entrada], columns=campos)
    comparacion = []
    for nombre, pipeline in modelos.items():
        puntaje = float(pipeline.predict_proba(fila)[0, 1])
        umbral = informe["ajustes"][nombre]["umbral"]
        comparacion.append(
            {
                "Modelo": nombre,
                "Puntaje": puntaje,
                "Umbral": umbral,
                "Alerta": bool(puntaje >= umbral),
            }
        )
    return comparacion
