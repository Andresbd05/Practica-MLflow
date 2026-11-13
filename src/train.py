"""Entrena un clasificador de zona (urbana o rural) y lo registra en MLflow."""

import argparse
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mlflow
import mlflow.data
import mlflow.sklearn
from mlflow.models import infer_signature
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import ConfusionMatrixDisplay, accuracy_score, f1_score, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from config import COLUMNAS_CAT, COLUMNAS_NUM, EXPERIMENTO, SEMILLA, usar_almacen
from data import cargar_datos

RUTA_DATASET = "data/HOMICIDIO_20261106.csv"


def construir_modelo(n_estimators: int, max_depth: int,
                     baseline: bool = False, balanced: bool = False) -> Pipeline:
    pre = ColumnTransformer([
        ("num", SimpleImputer(strategy="median"), COLUMNAS_NUM),
        ("cat", Pipeline([
            ("imp", SimpleImputer(strategy="most_frequent")),
            ("oh", OneHotEncoder(
                handle_unknown="infrequent_if_exist",
                min_frequency=200,
                sparse_output=False,
            )),
        ]), COLUMNAS_CAT),
    ])

    if baseline:
        # Modelo base: siempre predice la clase más común. Sirve para comparar.
        clf = DummyClassifier(strategy="most_frequent")
    else:
        clf = RandomForestClassifier(
            n_estimators=n_estimators,
            max_depth=max_depth,
            random_state=SEMILLA,
            n_jobs=-1,
            class_weight="balanced" if balanced else None,
        )
    return Pipeline([("pre", pre), ("clf", clf)])


def main():
    parser = argparse.ArgumentParser(description="Zona del hecho con seguimiento en MLflow")
    parser.add_argument("--n-estimators", type=int, default=100)
    parser.add_argument("--max-depth", type=int, default=6)
    parser.add_argument("--run-name", default=None)
    parser.add_argument("--baseline", action="store_true",
                        help="usa un modelo base que siempre predice la clase más común")
    parser.add_argument("--balanced", action="store_true",
                        help="class_weight='balanced' en el random forest")
    args = parser.parse_args()

    usar_almacen()
    if not os.environ.get("MLFLOW_RUN_ID"):
        mlflow.set_experiment(EXPERIMENTO)

    X_train, X_test, y_train, y_test = cargar_datos()
    with mlflow.start_run(run_name=args.run_name):
        mlflow.log_params({
            "n_estimators": args.n_estimators,
            "max_depth": args.max_depth,
            "balanced": args.balanced,
            "seed": SEMILLA,
        })
        mlflow.set_tags({
            "dataset": "homicidios",
            "modelo": "DummyClassifier" if args.baseline else "RandomForest",
            "baseline": str(args.baseline).lower(),
        })

        # Dejar constancia de los datos de entrenamiento (aparece en la columna Dataset)
        df_train = X_train.assign(zona=y_train)
        mlflow.log_input(
            mlflow.data.from_pandas(
                df_train, source=RUTA_DATASET, name="homicidios_train", targets="zona"
            ),
            context="training",
        )

        modelo = construir_modelo(
            args.n_estimators, args.max_depth, args.baseline, args.balanced
        ).fit(X_train, y_train)
        pred = modelo.predict(X_test)
        proba = modelo.predict_proba(X_test)[:, 1]
        accuracy = accuracy_score(y_test, pred)
        metricas = {
            "accuracy": accuracy,
            "f1": f1_score(y_test, pred, zero_division=0),
            "roc_auc_test": roc_auc_score(y_test, proba),
        }
        mlflow.log_metrics(metricas)

        fig, ax = plt.subplots(figsize=(4.5, 4))
        ConfusionMatrixDisplay.from_predictions(
            y_test, pred, display_labels=["Urbana", "Rural"], values_format="d", ax=ax
        )  # values_format="d": números completos, sin notación 3e+04
        mlflow.log_figure(fig, "matriz_confusion.png")
        plt.close(fig)

        muestra = X_train.head(1000)
        info = mlflow.sklearn.log_model(
            modelo,
            name="modelo",
            signature=infer_signature(muestra, modelo.predict(muestra)),
            input_example=X_train.head(3),
            skops_trusted_types=["numpy.dtype", "sklearn.tree._tree.Tree"],
        )
        mlflow.set_tag("model_uri", info.model_uri)
        print(f"accuracy={accuracy:.3f} auc={metricas['roc_auc_test']:.3f} model_uri={info.model_uri}")


if __name__ == "__main__":
    main()