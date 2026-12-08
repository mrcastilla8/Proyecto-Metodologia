# Contrato funcional — `case_001`

- **Identificador PrepBench:** `case_001`
- **Versión y commit fuente:** PrepBench `v0.1.0` (`993a3139da932e144d588f7b775d092827fc89c8`), modo `clarified`
- **Hash de `query_full.md`:** `98cdffb8a06f3149589e63608395b8e28995c7024e2546a41f0f7067d0fb79d0`
- **Enlace fuente (2019):** `https://preppindata.blogspot.com/2019/02/2019-week-1.html`
- **Estado de revisión humana:** `RESTRINGIDO` (`mrcastilla8`, `2026-12-08`: contenido y sumas de 48 filas aprobados; orden evaluado por separado sin confirmar `DEF-ORD` sobre orden cronológico vs lexicográfico)

## Entradas y esquemas

- `input_01.csv` (`sha256: a0fac2b11f1249c9654055d98047d806d27d6261b3fd4dd771f2c4992d98dade`, `1345` bytes):
  - `When Sold Year`: entero (año calendario, p.ej. `2018`).
  - `When Sold Month`: entero (`1..12`).
  - `Dealership`: cadena no vacía (p.ej. `"A"`).
  - `Red Cars`, `Silver Cars`, `Black Cars`, `Blue Cars`: enteros no negativos.

## Query (`clarified`) — resumen fiel

Construir un campo `Date` mensual (`DD/MM/YYYY` con día `01`), calcular `Total Cars Sold` como suma de los cuatro colores, agregar por (`Date`, `Dealership`) sumando `Total Cars Sold` y cada color, y ordenar por `Date` ascendente y luego `Dealership` ascendente.

## Semántica de transformación

1. Construir `Date = f"01/{int(When Sold Month):02d}/{int(When Sold Year):04d}"`.
2. Calcular por fila: `Total Cars Sold = Red Cars + Silver Cars + Black Cars + Blue Cars`.
3. Agrupar por `(Date, Dealership)` sumando `Total Cars Sold`, `Red Cars`, `Silver Cars`, `Black Cars`, `Blue Cars`.
4. Proyectar exactamente 7 columnas en el orden: `Total Cars Sold`, `Date`, `Dealership`, `Red Cars`, `Silver Cars`, `Black Cars`, `Blue Cars`.
5. Ordenar ascendentemente por `Date` y luego `Dealership`.

## Política de columnas, tipos, nulos, duplicados y orden

- **Columnas obligatorias y exactas:** 7 columnas en orden exacto. No se admiten columnas extra.
- **Tipos esperados:** `Date` y `Dealership` como texto; las 5 columnas de conteo como enteros.
- **Nulos:** No se esperan nulos en entradas válidas; filas con año/mes/concesionario nulo quedan fuera de dominio o deben fallar validación según precondición.
- **Duplicados:** Múltiples filas de entrada para un mismo `(Date, Dealership)` se colapsan por suma en el `groupby`; la salida tiene clave única `(Date, Dealership)`.
- **Orden:** **Obligatorio** (`Date` ascendente, `Dealership` ascendente).

## Salida esperada (`output_01.csv`)

7 columnas: `Total Cars Sold`, `Date`, `Dealership`, `Red Cars`, `Silver Cars`, `Black Cars`, `Blue Cars`.

## Invariantes funcionales

- `Total Cars Sold == Red Cars + Silver Cars + Black Cars + Blue Cars` en cada fila de salida.
- La suma global de cada color en la salida es igual a la suma global en la entrada (conservación de totales).
- Unicidad de `(Date, Dealership)` en la salida.

## Casos frontera y ambigüedades detectadas

- **Ambigüedad 1 (ordenamiento de `Date`):** La especificación indica *"Format the resulting date as a string in `DD/MM/YYYY`... Write the output rows ordered by `Date` ascending, then `Dealership` ascending"*. Con múltiples meses o años, el orden lexicográfico sobre la cadena `"DD/MM/YYYY"` (`"01/01/2019" < "01/10/2018"`) difiere del orden cronológico (`"01/10/2018" < "01/01/2019"`). Además, el contraste contra GT mostró que GT conserva el orden original de entrada (`01/10/2018` en fila 0). Alternativas abiertas para decisión humana (`WP-01-T08`):
  - **Alternativa A:** ordenar cronológicamente por `(Year, Month, Dealership)`.
  - **Alternativa B:** mantener orden lexicográfico literal por cadena `"DD/MM/YYYY"` (actual `C0 v1.0.0`).
  - **Alternativa C:** comparar contenido como multiconjunto (`order_sensitive=False`) frente a GT sin exigir orden de filas.
- **Frontera:** Meses de 1 dígito (`1..9`) requieren relleno con cero (`01`..`09`).

## Evidencia de interpretación

Derivado exclusivamente de `data/case_001/query_full.md` y encabezado de `data/case_001/inputs/input_01.csv`. Sin inspección previa de `gt` ni `solutions`.
