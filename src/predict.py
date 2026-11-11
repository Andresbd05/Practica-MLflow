"""Carga el modelo del registro y predice mora sobre un CSV con las mismas columnas."""

import argparse

import mlflow
import pandas as pd

from config import COLUMNAS_CAT, COLUMNAS_NUM, MODELO_REGISTRADO, usar_almacen

parser = argparse.ArgumentParser(description="Predicción de mora con un modelo del registro")
parser.add_argument("csv", help="archivo con las columnas de crédito usadas al entrenar")
parser.add_argument("--alias", default="challenger")
args = parser.parse_args()

usar_almacen()
modelo = mlflow.pyfunc.load_model(f"models:/{MODELO_REGISTRADO}@{args.alias}")
datos = pd.read_csv(args.csv)
entrada = datos[COLUMNAS_NUM + COLUMNAS_CAT]
datos["prediccion_mora"] = modelo.predict(entrada)
print(datos["prediccion_mora"].value_counts().sort_index().to_string())
datos.to_csv("predicciones.csv", index=False)
print("Guardado en predicciones.csv")
