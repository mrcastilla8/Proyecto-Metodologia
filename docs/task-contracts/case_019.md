# Contrato funcional — `case_019`

- **Identificador PrepBench:** `case_019`
- **Versión y commit fuente:** PrepBench `v0.1.0` (`993a3139da932e144d588f7b775d092827fc89c8`), modo `clarified`
- **Hash de `query_full.md`:** `0cf4700b3ca90a4b0ca1d7608fcb845a1834c2a20a75b62a45c065965cce53b1`
- **Estado de revisión humana:** `APROBADO` (`mrcastilla8`, `2026-12-08`, dentro de su dominio y límites documentados)

## Entradas y esquemas

- `input_01.csv` (`sha256: e437888f26c5a64991801961a4db283bcc6fcbf1359a002777a5911213db852f`, `10301` bytes): `Rank`, `Rider`, `Rider No.`, `Team`, `Times`, `Gap`.

## Semántica de transformación

1. Interpretar `Gap`: `"-"` corresponde a `0` segundos; en otro caso, parsear duración con signo (p.ej. `+ 00h 01' 51''`) a segundos totales y dividir por `60.0` para obtener minutos.
2. Agrupar por `Team`:
   - `Number of Riders = count(rows)`.
   - `Team Avg Gap in Mins = floor(mean(gap_minutes))` (entero truncado hacia abajo).
3. Filtrar `Number of Riders >= 7` y `Team Avg Gap in Mins <= 100`.
4. Ordenar por `Team Avg Gap in Mins` ascendente y luego `Team` ascendente.

## Política de columnas, tipos, nulos, duplicados y orden

- **Columnas exactas (3):** `Team Avg Gap in Mins`, `Team`, `Number of Riders`.
- **Tipos:** `Team Avg Gap in Mins` y `Number of Riders` enteros; `Team` texto.
- **Orden:** **Obligatorio** (`Team Avg Gap in Mins` asc, `Team` asc).

## Invariantes funcionales

- Todo equipo en salida tiene `Number of Riders >= 7` y `0 <= Team Avg Gap in Mins <= 100`.
- Unicidad de `Team` en la salida.

## Casos frontera y ambigüedades detectadas

- Formatos posibles de `Gap` (horas/minutos/segundos parciales o comillas simples/dobles).
- `floor` sobre promedios muy cercanos a un entero exacto (sensibilidad de punto flotante).

## Evidencia de interpretación

Derivado exclusivamente de `data/case_019/query_full.md` y encabezados de `input_01.csv`.
