# Evidencias de la práctica de MLflow

Capturas de la interfaz de MLflow 3.18 (`mlflow ui --backend-store-uri sqlite:///mlflow.db --port 5000`) tomadas el 13 de noviembre de 2026, después de entrenar tres runs en el experimento `homicidios-zona` y registrar el mejor como `clasificador-zona@challenger`.

## Resultados

| Run | balanced | accuracy | f1 | roc_auc_test |
| --- | --- | --- | --- | --- |
| `baseline` (siempre predice la clase más común) | False | 0.691 | 0.000 | 0.500 |
| `rf_n100_d6` | False | 0.704 | 0.095 | 0.841 |
| `rf_n100_d6_balanced` | True | 0.713 | 0.647 | 0.842 |

`src/register.py` eligió el run con mayor `roc_auc_test` (`rf_n100_d6_balanced`) y lo registró como versión 3 de `clasificador-zona` con el alias `challenger`. Con `class_weight="balanced"` el modelo pasa de reconocer unos 1 600 casos rurales a 27 256 de 31 956.

## 1. Runs del experimento

Métricas y parámetros de cada run:

![Lista de runs con métricas y parámetros](01_lista_runs_metricas.png)

Dataset registrado en cada run nuevo (`homicidios_train`, contexto Training):

![Lista de runs con dataset](01b_lista_runs_dataset.png)

## 2. Detalle del run `rf_n100_d6_balanced`

Métricas, dataset, etiquetas y modelo registrado (`clasificador-zona` v3):

![Detalle del run: métricas y etiquetas](02a_detalle_run_metricas_tags.png)

Parámetros y modelo guardado en el run:

![Detalle del run: parámetros](02b_detalle_run_parametros.png)

## 3. Artefacto: matriz de confusión

![Matriz de confusión](03_artefacto_matriz_confusion.png)

## 4. Modelo guardado

`MLmodel`: sabores `python_function` y `sklearn`, serialización `skops` y tipos confiables:

![MLmodel](04a_modelo_MLmodel.png)

Firma del modelo: 10 columnas de entrada y la salida:

![Firma del modelo](04b_modelo_firma.png)

## 5. Comparación de runs

![Comparación: gráfico de coordenadas paralelas](05a_comparacion_grafico.png)

![Comparación: parámetros y métricas](05b_comparacion_tabla.png)

## 6. Model Registry

`clasificador-zona` con la versión 3 marcada como `challenger`:

![Modelo registrado con alias challenger](06_registro_modelo_alias_challenger.png)

Versión 3: run de origen, alias y esquema:

![Versión 3 del modelo](07_version_3_challenger_origen.png)

## 7. Servicio REST

`mlflow models serve -m "models:/clasificador-zona@challenger" --port 5001 --env-manager local` responde en `http://127.0.0.1:5001`. La petición y la respuesta reales están en [`ejemplos-api/clasificador-zona__challenger.md`](../ejemplos-api/clasificador-zona__challenger.md).
