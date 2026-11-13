"""Corrige en mlflow.db las rutas que quedaron apuntando a la carpeta anterior del proyecto.

Hace una copia de seguridad (mlflow.db.bak) y reemplaza el prefijo viejo por el nuevo
en todas las columnas de texto de todas las tablas.
"""
import shutil
import sqlite3

DB = "mlflow.db"

VIEJO = "C:/Users/andre/Downloads/Lab-MLOps A/Lab-MLOps-main"
NUEVO = "C:/Users/andre/OneDrive/Documentos/GitHub/Practica MLflow"

# Variantes con las que puede estar guardada la ruta
REEMPLAZOS = [
    ("file:///" + VIEJO, "file:///" + NUEVO),
    ("file:///" + VIEJO.replace(" ", "%20"), "file:///" + NUEVO.replace(" ", "%20")),
    (VIEJO, NUEVO),
    (VIEJO.replace("/", "\\"), NUEVO.replace("/", "\\")),
]

shutil.copy(DB, DB + ".bak")
print(f"Copia de seguridad creada: {DB}.bak\n")

con = sqlite3.connect(DB)
cur = con.cursor()

tablas = [t[0] for t in cur.execute(
    "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
)]

total = 0
for tabla in tablas:
    columnas = [c[1] for c in cur.execute(f'PRAGMA table_info("{tabla}")')]
    for col in columnas:
        for viejo, nuevo in REEMPLAZOS:
            cur.execute(
                f'UPDATE "{tabla}" SET "{col}" = replace("{col}", ?, ?) '
                f'WHERE typeof("{col}") = \'text\' AND "{col}" LIKE ?',
                (viejo, nuevo, f"%{viejo}%"),
            )
            if cur.rowcount > 0:
                print(f"{tabla}.{col}: {cur.rowcount} fila(s) corregida(s)")
                total += cur.rowcount

con.commit()
con.close()
print(f"\nTotal de filas corregidas: {total}")