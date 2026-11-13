# Práctica MLflow: zona del homicidio (urbana o rural)

Flujo con MLflow sobre el conjunto de homicidios (`data/HOMICIDIO_20261106.csv`): limpiar los datos, entrenar varios clasificadores, comparar los runs, registrar el mejor con el alias `challenger` y servirlo como API REST.

- Objetivo: `ZONA`. La clase `1` es **rural** y la clase `0` es **urbana**.
- Variables numéricas: `CANTIDAD`, `ANIO`, `MES`, `DIA_SEMANA` (las tres últimas salen de `FECHA_HECHO`).
- Variables categóricas: `DEPARTAMENTO`, `MUNICIPIO`, `SEXO`, `ARMA_MEDIO`, `MODALIDAD_PRESUNTA`, `SPOA_CARACTERIZACION`.
- El modelo guardado es un `Pipeline` de scikit-learn (imputación, one-hot y el clasificador), así que la API recibe las columnas originales, sin codificar.

| Elemento | Nombre |
| --- | --- |
| Experimento | `homicidios-zona` |
| Modelo registrado | `clasificador-zona` |
| Alias | `challenger` |
| Métrica para elegir el mejor run | `roc_auc_test` |

## Estructura

```
├── README.md                 # este documento
├── requirements.txt          # librerías del proyecto
├── .env.example              # variables de ejemplo, sin secretos
├── .gitignore                # mlflow.db, mlruns/, .venv/ y .env
├── MLproject                 # mlflow run . --env-manager local
├── setup.ps1                 # crea el entorno en Windows
├── notebooks/                # exploración
├── src/
│   ├── config.py             # experimento, modelo, semilla, columnas y almacén
│   ├── data.py               # limpiar, extraer año/mes/día y partir en train/test
│   ├── train.py              # entrenar y registrar el run en MLflow
│   ├── register.py           # mejor run (roc_auc_test) → alias challenger
│   ├── predict.py            # predecir con el modelo del registro
│   └── ejemplo_api.py        # documento de petición y respuesta de la API
├── ejemplos-api/             # generado: un Markdown por modelo y alias
├── data/                     # HOMICIDIO_20261106.csv
├── mlflow.db                 # generado: parámetros, métricas, versiones
└── mlruns/                   # generado: modelos y artefactos
```

`src/config.py` fija el almacén en `mlflow.db` de la raíz del proyecto con una ruta absoluta, así que los scripts escriben siempre en la misma base aunque se ejecuten desde otra carpeta. Si `MLFLOW_TRACKING_URI` está definida, se usa esa.

## Instalar (Windows PowerShell)

Requisitos: Python 3.10 o superior.

```powershell
.\setup.ps1
```

O paso a paso:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

`.env` es local. No lo subas a Git.

## Interfaz

Desde la raíz del proyecto, con el entorno activado. Esta terminal se queda ocupada:

```powershell
mlflow ui --backend-store-uri sqlite:///mlflow.db --port 5000
```

La interfaz queda en http://127.0.0.1:5000. El entrenamiento y el servicio van en otra terminal.

## Entrenar

`src/train.py` registra en cada run los parámetros, la semilla, el dataset de entrenamiento, `accuracy`, `f1` y `roc_auc_test`, la matriz de confusión y el modelo con su firma y un ejemplo de entrada.

```powershell
.\.venv\Scripts\Activate.ps1
python src/train.py --baseline --run-name baseline
python src/train.py --run-name rf_n100_d6
python src/train.py --balanced --run-name rf_n100_d6_balanced
```

| Opción | Qué hace |
| --- | --- |
| `--baseline` | Modelo base que siempre predice la clase más común. Sirve de referencia. |
| `--balanced` | Random forest con `class_weight="balanced"`, porque hay muchas menos filas rurales que urbanas. |
| `--n-estimators`, `--max-depth` | Hiperparámetros del random forest (por defecto 100 y 6). |
| `--run-name` | Nombre legible del run en la interfaz. |

Con `MLproject` también se puede entrenar así (usa el entorno activo):

```powershell
mlflow run . --env-manager local --experiment-name homicidios-zona -P n_estimators=200 -P max_depth=10
```

## Registrar el challenger

`src/register.py` elige el run terminado con mayor `roc_auc_test`, lo registra como versión nueva de `clasificador-zona` y le pone el alias `challenger`.

```powershell
python src/register.py
```

La predicción y el servicio usan `models:/clasificador-zona@challenger`, no un número de versión fijo.

## Predecir desde un CSV

```powershell
python src/predict.py data/HOMICIDIO_20261106.csv --alias challenger
```

Guarda `predicciones.csv` con la columna `prediccion_zona` (`0` urbana, `1` rural).

## Servir el modelo

```powershell
$env:MLFLOW_TRACKING_URI = "sqlite:///mlflow.db"
mlflow models serve -m "models:/clasificador-zona@challenger" --port 5001 --env-manager local
```

El servicio escucha en http://127.0.0.1:5001. En otra terminal, este comando envía una fila de prueba y escribe la petición y la respuesta real en `ejemplos-api/clasificador-zona__challenger.md`:

```powershell
python src/ejemplo_api.py --modelo clasificador-zona --alias challenger --puerto 5001
```

La petición de una fila, con PowerShell:

```powershell
$body = '{"dataframe_split": {"columns": ["CANTIDAD", "ANIO", "MES", "DIA_SEMANA", "DEPARTAMENTO", "MUNICIPIO", "SEXO", "ARMA_MEDIO", "MODALIDAD_PRESUNTA", "SPOA_CARACTERIZACION"], "data": [[1.0, 2006.0, 9.0, 3.0, "VALLE DEL CAUCA", "CALI", "MASCULINO", "ARMA DE FUEGO", "AGRESION", "HOMICIDIO INTENCIONAL O CON DOLO"]]}}'
Invoke-RestMethod -Uri http://127.0.0.1:5001/invocations -Method Post -ContentType "application/json" -Body $body
```

La respuesta tiene esta forma:

```json
{"predictions": [0]}
```

## Imagen Docker

`mlflow models build-docker` empaqueta el modelo del alias `challenger`. Dentro del contenedor el proceso escucha en el puerto 8080.

```powershell
$env:MLFLOW_TRACKING_URI = "sqlite:///mlflow.db"
mlflow models build-docker -m "models:/clasificador-zona@challenger" -n "clasificador-zona:challenger" --env-manager local
docker run --rm -p 5002:8080 clasificador-zona:challenger
```

## Qué no se versiona

| Ruta | Motivo |
| --- | --- |
| `.env` | valores locales; puede llegar a tener secretos |
| `.venv/` | entorno de Python |
| `mlflow.db` | metadatos generados: parámetros, métricas, versiones |
| `mlruns/` | archivos generados: modelos y artefactos |
| `predicciones.csv` | salida de `predict.py` |

La base de datos guarda rutas absolutas a `mlruns/`. Si mueves la carpeta del proyecto, los modelos dejan de cargar hasta que corrijas esas rutas (`arreglar_rutas.py` lo hace para el cambio de carpeta que ya se hizo).
