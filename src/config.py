"""Nombres del experimento de zona del hecho (urbana o rural)."""

import os
from pathlib import Path

import mlflow

RAIZ = Path(__file__).resolve().parents[1]
EXPERIMENTO = "homicidios-zona"
MODELO_REGISTRADO = "clasificador-zona"
SEMILLA = 42
CSV_DEFECTO = RAIZ / "data" / "HOMICIDIO_20261106.csv"

COLUMNAS_NUM = [
    "CANTIDAD",
    "ANIO",
    "MES",
    "DIA_SEMANA",
]
COLUMNAS_CAT = [
    "DEPARTAMENTO",
    "MUNICIPIO",
    "SEXO",
    "ARMA_MEDIO",
    "MODALIDAD_PRESUNTA",
    "SPOA_CARACTERIZACION",
]
OBJETIVO = "ZONA"


def usar_almacen() -> None:
    uri = os.environ.get("MLFLOW_TRACKING_URI")
    if not uri:
        uri = "sqlite:///" + (RAIZ / "mlflow.db").as_posix()
    mlflow.set_tracking_uri(uri)