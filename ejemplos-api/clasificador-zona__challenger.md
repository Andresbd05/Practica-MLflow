# API de clasificador-zona@challenger

Servicio: `http://127.0.0.1:5001/invocations` (método POST).

La petición lleva una fila con las columnas originales, sin codificar.
La respuesta trae una clase: `0` es zona urbana y `1` es zona rural.

## Petición (PowerShell)

```powershell
$body = @'
{"dataframe_split": {"columns": ["CANTIDAD", "ANIO", "MES", "DIA_SEMANA", "DEPARTAMENTO", "MUNICIPIO", "SEXO", "ARMA_MEDIO", "MODALIDAD_PRESUNTA", "SPOA_CARACTERIZACION"], "data": [[1.0, 2006.0, 9.0, 3.0, "VALLE DEL CAUCA", "CALI", "MASCULINO", "ARMA DE FUEGO", "AGRESION", "HOMICIDIO INTENCIONAL O CON DOLO"]]}}
'@

Invoke-RestMethod -Uri http://127.0.0.1:5001/invocations -Method Post -ContentType "application/json" -Body $body
```

## Cuerpo de la petición

```json
{
  "dataframe_split": {
    "columns": [
      "CANTIDAD",
      "ANIO",
      "MES",
      "DIA_SEMANA",
      "DEPARTAMENTO",
      "MUNICIPIO",
      "SEXO",
      "ARMA_MEDIO",
      "MODALIDAD_PRESUNTA",
      "SPOA_CARACTERIZACION"
    ],
    "data": [
      [
        1.0,
        2006.0,
        9.0,
        3.0,
        "VALLE DEL CAUCA",
        "CALI",
        "MASCULINO",
        "ARMA DE FUEGO",
        "AGRESION",
        "HOMICIDIO INTENCIONAL O CON DOLO"
      ]
    ]
  }
}
```

## Respuesta

```json
{
  "predictions": [
    0
  ]
}
```

El valor real de esa fila en los datos de prueba es `0`.
