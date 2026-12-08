# Contrato funcional — `case_003`

- **Identificador PrepBench:** `case_003`
- **Versión y commit fuente:** PrepBench `v0.1.0` (`993a3139da932e144d588f7b775d092827fc89c8`), modo `clarified`
- **Hash de `query_full.md`:** `49aba3043f9e33d951c5be2166854c29993ad9c11d362baf6e7bca96b83d6565`
- **Estado de revisión humana:** `APROBADO` (`mrcastilla8`, `2026-12-08`, dentro de su dominio y límite documentado de fin de mes)

## Entradas y esquemas

- `input_01.csv` (`sha256: 5dedd1a4aa98ee831b62cb186f000d03d3c462e0e7cd04898a18a35ca2a182b1`, `152` bytes): `Name`, `Monthly Cost`, `Contract Length (months)`, `Start Date` (`YYYY-MM-DD`).
- `input_02.csv` (`sha256: aa15ce0f8fc8e75a8dc3cec3e889d862d50f82e292cf24d8e080fb720e48d82b`, `95` bytes): `Length` (enteros `1, 2, 3, ...`).

## Semántica de transformación

1. Interpretar `Monthly Cost` y `Contract Length (months)` como enteros, y `Start Date` como fecha ISO `YYYY-MM-DD`.
2. Expansión cartesiana entre `input_01` e `input_02`, filtrando `Length <= Contract Length (months)`.
3. Definir `idx = Length - 1` y calcular `Payment Date = Start Date + idx meses`.
4. Eliminar columnas auxiliares (`Length`, `idx`, helpers de orden).
5. Ordenar determinísticamente: primero por `idx` ascendente, y dentro de cada `idx` por la posición del contrato en el **orden inverso** de aparición original en `input_01`.
6. Formatear `Payment Date` y `Start Date` como `DD/MM/YYYY`; mantener `Monthly Cost` y `Contract Length (months)` como enteros.

## Política de columnas, tipos, nulos, duplicados y orden

- **Columnas exactas (5):** `Payment Date`, `Name`, `Monthly Cost`, `Contract Length (months)`, `Start Date`.
- **Cardinalidad:** Cada contrato con duración $L$ genera exactamente $L$ filas (suponiendo `1..L` presentes en `input_02`).
- **Orden:** **Obligatorio** (`idx` ascendente, luego orden inverso de aparición en `input_01`).

## Invariantes funcionales

- Suma de `Monthly Cost` por `Name` en la salida equals `Monthly Cost * Contract Length (months)`.
- Para `idx == 0`, `Payment Date == Start Date`.

## Casos frontera y ambigüedades detectadas

- **Ambigüedad:** Aritmética de `+ idx meses` cuando `Start Date` es día 29, 30 o 31 (p.ej. `31/01 + 1 mes` -> fin de febrero vs desbordamiento). Debe verificarse si las fechas de entrada tienen día `<= 28` o cómo resuelve el caso de fin de mes.

## Evidencia de interpretación

Derivado exclusivamente de `data/case_003/query_full.md` y encabezados de `inputs/*.csv`.
