"""Carga el CSV de homicidios, lo limpia y lo parte en train/test."""

import pandas as pd
from sklearn.model_selection import train_test_split

from config import COLUMNAS_CAT, COLUMNAS_NUM, CSV_DEFECTO, OBJETIVO, SEMILLA


def leer_datos(path=None) -> pd.DataFrame:
    """Limpia nombres de columnas, extrae año/mes/día de la fecha y rellena nulos."""
    df = pd.read_csv(path or CSV_DEFECTO)
    df.columns = df.columns.str.strip().str.replace(" ", "_")

    fecha = pd.to_datetime(df["FECHA_HECHO"], format="%d/%m/%Y", errors="coerce")
    df = df.loc[fecha.notna()].copy()
    fecha = fecha[fecha.notna()]
    df["ANIO"] = fecha.dt.year
    df["MES"] = fecha.dt.month
    df["DIA_SEMANA"] = fecha.dt.dayofweek

    for col in ["DEPARTAMENTO", "MUNICIPIO", "SEXO", "ARMA_MEDIO",
                "MODALIDAD_PRESUNTA", "SPOA_CARACTERIZACION", OBJETIVO]:
        df[col] = df[col].astype("string").str.strip().str.upper()
    for col in COLUMNAS_CAT:
        df[col] = df[col].fillna("DESCONOCIDO").astype(object)

    df[COLUMNAS_NUM] = df[COLUMNAS_NUM].astype(float)
    return df.reset_index(drop=True)


# Nombre anterior, por si otro archivo del proyecto todavía lo importa.
leer_credito = leer_datos


def cargar_datos(path=None, test_size=0.3):
    """Devuelve X_train, X_test, y_train, y_test. Misma partición en cada ejecución.

    La clase 1 es RURAL y la clase 0 es cualquier otra zona (URBANA).
    """
    df = leer_datos(path)
    X = df[COLUMNAS_NUM + COLUMNAS_CAT]
    y = (df[OBJETIVO] == "RURAL").astype(int)
    return train_test_split(X, y, test_size=test_size, random_state=SEMILLA, stratify=y)