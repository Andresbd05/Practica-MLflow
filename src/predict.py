"""Carga el modelo del registro por alias y predice la zona (urbana o rural) sobre un CSV."""

import argparse

import mlflow

from config import COLUMNAS_CAT, COLUMNAS_NUM, MODELO_REGISTRADO, usar_almacen
from data import leer_datos

parser = argparse.ArgumentParser(description="Predicción de zona con un modelo del registro")
parser.add_argument("csv", help="CSV con el mismo formato que data/HOMICIDIO_20261106.csv")
parser.add_argument("--alias", default="challenger", help="alias del modelo (challenger, champion...)")
args = parser.parse_args()

usar_almacen()
modelo = mlflow.pyfunc.load_model(f"models:/{MODELO_REGISTRADO}@{args.alias}")

# leer_datos aplica la misma limpieza que el entrenamiento (FECHA_HECHO -> ANIO, MES, DIA_SEMANA)
datos = leer_datos(args.csv)
entrada = datos[COLUMNAS_NUM + COLUMNAS_CAT]
datos["prediccion_zona"] = modelo.predict(entrada)  # 0 = urbana, 1 = rural
print(datos["prediccion_zona"].value_counts().sort_index().to_string())
datos.to_csv("predicciones.csv", index=False)
print("Guardado en predicciones.csv")
