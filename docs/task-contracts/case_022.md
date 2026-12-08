# Contrato funcional — `case_022`

- **Identificador PrepBench:** `case_022`
- **Versión y commit fuente:** PrepBench `v0.1.0` (`993a3139da932e144d588f7b775d092827fc89c8`), modo `clarified`
- **Hash de `query_full.md`:** `ba756d805912820fe9c82dc217ebc402323207e6cdccbca4b4f371481e2f09e6`
- **Estado de revisión humana:** `RESTRINGIDO` (`mrcastilla8`, `2026-12-08`: cálculo exige orden cronológico real con primeras 6 filas nulas; contenido y orden contrastados por separado contra `GT`)

## Entradas y esquemas

- `input_01.csv` (`sha256: aef0b781945e6548832d813abab88d9634e71e7ee9b9bd3ecefae284ceeb5158`, `6801` bytes): `Date` (`DD/MM/YYYY`), `Sales` (numérico).

## Semántica de transformación

1. Parsear `Date` como fecha calendario `DD/MM/YYYY` y ordenar cronológicamente en forma ascendente.
2. Calcular `Moving Avg Sales` como media móvil de `Sales` sobre una ventana de 7 filas (fila actual + 6 precedentes).
3. Para las primeras 6 filas (ventana incompleta `< 7`), `Moving Avg Sales` debe quedar **nulo/vacío**.
4. Redondear `Moving Avg Sales` a 2 decimales.
5. Eliminar columnas auxiliares de ordenamiento y emitir `Date` como texto `DD/MM/YYYY`.

## Política de columnas, tipos, nulos, duplicados y orden

- **Columnas exactas (3):** `Date`, `Sales`, `Moving Avg Sales`.
- **Nulos:** Exactamente las primeras 6 filas (si hay `>= 6` filas) tienen `Moving Avg Sales` nulo.
- **Orden:** **Obligatorio** (cronológico ascendente por `Date` parseada).
- **Tolerancia numérica:** `1e-6` en `Sales` y `Moving Avg Sales` (cuando no es nulo).

## Invariantes funcionales

- Cardinalidad de salida igual a cardinalidad de entrada.
- Si `Sales` es constante $c$, entonces `Moving Avg Sales == round(c, 2)` a partir de la fila 7.

## Casos frontera y ambigüedades detectadas

- Fechas faltantes en el calendario vs ventana estricta de 7 filas: el texto especifica *"7-row window aligned to the current row (i.e., current day plus the 6 immediately prior days in the sorted order)"*.
- Tipo de `Sales` en salida (entero vs flotante con decimales como `20.25`).

## Evidencia de interpretación

Derivado exclusivamente de `data/case_022/query_full.md` y encabezados de `input_01.csv`.
