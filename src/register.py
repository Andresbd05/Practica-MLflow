"""Registra el mejor run del experimento como 'challenger'."""

import mlflow
from mlflow import MlflowClient

from config import EXPERIMENTO, MODELO_REGISTRADO, usar_almacen

usar_almacen()
mejores = mlflow.search_runs(
    experiment_names=[EXPERIMENTO],
    filter_string="attributes.status = 'FINISHED' AND tags.model_uri LIKE 'models:/%'",
    order_by=["metrics.roc_auc_test DESC"],
    max_results=1,
)
if mejores.empty:
    raise SystemExit(
        f"No hay runs terminados con modelo en el experimento '{EXPERIMENTO}'. "
        "Ejecuta antes src/train.py"
    )

mejor = mejores.iloc[0]
version = mlflow.register_model(mejor["tags.model_uri"], MODELO_REGISTRADO)
MlflowClient().set_registered_model_alias(MODELO_REGISTRADO, "challenger", version.version)
print(
    f"Registrada la versión {version.version} "
    f"(auc={mejor['metrics.roc_auc_test']:.3f}) como 'challenger'"
)