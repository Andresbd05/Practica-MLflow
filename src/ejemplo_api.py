"""Genera ejemplos-api/<modelo>__<alias>.md con una petición y la respuesta real del servicio."""

import argparse
import json
import urllib.error
import urllib.request

from config import RAIZ
from data import cargar_datos


def main():
    parser = argparse.ArgumentParser(description="Documento de petición y respuesta de la API")
    parser.add_argument("--modelo", required=True)
    parser.add_argument("--alias", required=True)
    parser.add_argument("--puerto", type=int, default=5001)
    args = parser.parse_args()

    _, X_test, _, y_test = cargar_datos()
    fila = X_test.head(1)
    real = int(y_test.iloc[0])
    cuerpo = {"dataframe_split": json.loads(fila.to_json(orient="split", index=False))}
    cuerpo_json = json.dumps(cuerpo, ensure_ascii=False)

    url = f"http://127.0.0.1:{args.puerto}/invocations"
    peticion = urllib.request.Request(
        url,
        data=cuerpo_json.encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(peticion, timeout=60) as r:
            respuesta = json.loads(r.read().decode("utf-8"))
    except urllib.error.URLError as e:
        raise SystemExit(
            f"No se pudo llamar a {url}: {e}\n"
            "Revisa que 'mlflow models serve' esté corriendo en ese puerto."
        )

    cerca = "`" * 3
    texto = f"""# API de {args.modelo}@{args.alias}

Servicio: `{url}` (método POST).

La petición lleva una fila con las columnas originales, sin codificar.
La respuesta trae una clase: `0` es zona urbana y `1` es zona rural.

## Petición (PowerShell)

{cerca}powershell
$body = @'
{cuerpo_json}
'@

Invoke-RestMethod -Uri {url} -Method Post -ContentType "application/json" -Body $body
{cerca}

## Cuerpo de la petición

{cerca}json
{json.dumps(cuerpo, indent=2, ensure_ascii=False)}
{cerca}

## Respuesta

{cerca}json
{json.dumps(respuesta, indent=2)}
{cerca}

El valor real de esa fila en los datos de prueba es `{real}`.
"""

    carpeta = RAIZ / "ejemplos-api"
    carpeta.mkdir(exist_ok=True)
    destino = carpeta / f"{args.modelo}__{args.alias}.md"
    destino.write_text(texto, encoding="utf-8")
    print(f"Escrito {destino}")
    print(f"Respuesta: {respuesta}")


if __name__ == "__main__":
    main()