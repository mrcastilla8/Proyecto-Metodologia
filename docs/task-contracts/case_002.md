# Contrato funcional — `case_002`

- **Identificador PrepBench:** `case_002`
- **Versión y commit fuente:** PrepBench `v0.1.0` (`993a3139da932e144d588f7b775d092827fc89c8`), modo `clarified`
- **Hash de `query_full.md`:** `e1e875b11ffd5eb0fb54f9a7568794dc728ed10b9175bb5cd5ec3dd720882053`
- **Enlace fuente (2019):** `https://preppindata.blogspot.com/2019/02/2019-week-2.html` (inferido por secuencia `case_links.txt`)
- **Estado de revisión humana:** `APROBADO` (`mrcastilla8`, `2026-12-08`, dentro de su dominio y límites documentados)

## Entradas y esquemas

- `input_01.csv` (`sha256: a250c17c09744c5d7ff05de5afff325b7979a9bcf2e01ce2b70c17757047421f`, `1870` bytes): `City`, `Metric`, `Measure`, `Value`, `Date`.
- `input_02.csv` (`sha256: f751e676020573a6bd211ac191dbb2496f9608a953887349382800f738cd82e7`, `2943` bytes): `City`, `Metric`, `Measure`, `Value`, `Date`.

## Semántica de transformación

1. Unir (append) todas las filas de `input_01.csv` e `input_02.csv` en orden de archivo; crear en blanco cualquier columna faltante entre las 5 requeridas.
2. Filtrar filas utilizables: excluir filas totalmente en blanco; conservar solo filas donde `City`, `Metric`, `Measure` no estén en blanco y `Date` y `Value` sean parseables a fecha y número válidos respectivamente.
3. Conservar únicamente filas con `City` exactamente `"London"` o `"Edinburgh"`.
4. Construir `Metric_clean = Metric + " - " + Measure` y filtrar a los 4 valores válidos: `"Wind Speed - mph"`, `"Max Temperature - Celsius"`, `"Min Temperature - Celsius"`, `"Precipitation - mm"`.
5. Deduplicar por `(City, Date, Metric_clean)` conservando el **primer** registro disponible tras la unión.
6. Pivotar a formato ancho con clave `(City, Date)` y las 4 columnas de métricas (rellenando con nulo si alguna falta).
7. Filtrar la ventana de fechas inclusiva `2019-02-16` a `2019-02-22`.
8. Formatear `Date` como `dd/mm/YYYY` y asegurar tipo entero (admitiendo nulos si existieran) en las 4 columnas de métricas.

## Política de columnas, tipos, nulos, duplicados y orden

- **Columnas exactas (6):** `City`, `Date`, `Wind Speed - mph`, `Max Temperature - Celsius`, `Min Temperature - Celsius`, `Precipitation - mm`.
- **Nulos:** Filas de entrada con campos inválidos se filtran; tras el pivot pueden existir nulos si falta una métrica para un `(City, Date)`.
- **Duplicados:** Se resuelven determinísticamente tomando el primer registro tras unir `input_01.csv` y luego `input_02.csv`.
- **Orden:** No especificado explícitamente en `query_full.md` (comparación **independiente del orden** de filas por defecto).

## Invariantes funcionales

- Solo aparecen `"London"` y `"Edinburgh"` en `City`.
- Toda fecha está dentro de `[2019-02-16, 2019-02-22]`.
- Unicidad de `(City, Date)` en la salida.

## Casos frontera y ambigüedades detectadas

- Si `Value` tiene decimales o nulos tras pivotar, convertir a entero requiere definir redondeo/truncamiento o entero anulable (`Int64`).
- Orden de filas no especificado; debe validarse como multiconjunto/clave única independiente del orden.

## Evidencia de interpretación

Derivado exclusivamente de `data/case_002/query_full.md` y encabezados de `inputs/*.csv`.
