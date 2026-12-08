# Contrato funcional — `case_014`

- **Identificador PrepBench:** `case_014`
- **Versión y commit fuente:** PrepBench `v0.1.0` (`993a3139da932e144d588f7b775d092827fc89c8`), modo `clarified`
- **Hash de `query_full.md`:** `292e148985b341f70aa2961ecb3be711cea092c391680aff302fddb0c50d3ae9`
- **Versión del contrato:** `1.1.0` *(preserva `1.0.0` en historial y referencia `c0_case_014_v1.0.0`)*
- **Estado de revisión humana:** `RESTRINGIDO` (`mrcastilla8`, `2026-12-08`: adoptada semántica de redondeo pandas/NumPy en `C0 v1.1.0`, preservando `v1.0.0`; rechazado `atol=0.01` arbitrario)

## Entradas y esquemas

- `input_01.csv` (`sha256: c89baeb634a9a8c038cacbebfb878a4238ed59769ccc0d60596019e4dd9f6444`, `9737561` bytes): `TicketID`, `Date`, `MemberID`, `Desc`, `Price`, `Type`.

## Semántica de transformación

1. Imputar nulos de entrada: `Price = 1.5` si es nulo; `MemberID = 0` si es nulo y tratar `MemberID` como entero.
2. Agregar por `(TicketID, MemberID)` calculando conteo y suma de `Price` para cada `Type` (`Drink`, `Main`, `Snack`).
3. `Number of Meal Deals = min(count(Drink), count(Main), count(Snack))`.
4. `Total Ticket Price = sum(Drink) + sum(Main) + sum(Snack)`.
5. Filtrar conservando solo tickets con `Number of Meal Deals > 0`.
6. `Total Meal Deal Earnings = Number of Meal Deals * 5`.
7. Para cada tipo, `avg_t = sum_t / count_t` (o `0` si `count_t == 0`); `excess_t = (count_t - Number of Meal Deals) * avg_t`; `Total Excess = round(sum(excess_t), 2)`.
8. `Ticket Price Variance to Meal Deal Earnings = Total Ticket Price - (Total Meal Deal Earnings + Total Excess)`.

## Política de columnas, tipos, nulos, duplicados y orden

- **Columnas exactas (6):** `Total Ticket Price`, `Ticket Price Variance to Meal Deal Earnings`, `Total Meal Deal Earnings`, `Total Excess`, `TicketID`, `MemberID`.
- **Nulos:** Imputados antes de agrupar; no se esperan nulos en la salida.
- **Duplicados:** Grano único `(TicketID, MemberID)`.
- **Orden:** No especificado en `query_full.md` (comparación independiente del orden de filas).
- **Tolerancia numérica:** `1e-6` en columnas monetarias flotantes (`Total Ticket Price`, `Total Excess`, `Ticket Price Variance to Meal Deal Earnings`) debido a aritmética de punto flotante y redondeo.

## Invariantes funcionales

- `Total Meal Deal Earnings >= 5` y múltiplo de `5`.
- `Total Ticket Price == Total Meal Deal Earnings + Total Excess + Ticket Price Variance to Meal Deal Earnings` (dentro de tolerancia `1e-6`).

## Casos frontera y ambigüedades detectadas

- Tickets con `Type` distinto de `Drink`/`Main`/`Snack` (si existieran) no entran en la suma de `Total Ticket Price` según la fórmula literal.
- Redondeo de punto flotante: en `v1.1.0` se fija redondeo IEEE-754 binary64 escalado (`round(excess_sum * 100.0) / 100.0`), equivalente a la semántica de `pandas.Series.round(2)` / `numpy.round(..., 2)` sobre `float64`, en lugar de `round(excess_sum, 2)` decimal exacto de Python (`v1.0.0`) o `ROUND_HALF_UP`.

## Evidencia de interpretación

Derivado exclusivamente de `data/case_014/query_full.md` y encabezados de `input_01.csv`.
