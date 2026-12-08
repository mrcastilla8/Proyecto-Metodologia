# Contrato funcional — `case_032`

- **Identificador PrepBench:** `case_032`
- **Versión y commit fuente:** PrepBench `v0.1.0` (`993a3139da932e144d588f7b775d092827fc89c8`), modo `clarified`
- **Hash de `query_full.md`:** `4c837826879d3e02c2ef7e45936e5558e8552d50786e77a989b77ac72e68fabb`
- **Estado de revisión humana:** `APROBADO` (`mrcastilla8`, `2026-12-08`, dentro de su dominio y límites documentados)

## Entradas y esquemas

- `input_01.csv` (`sha256: 546257186e0d5fac85cffa18cea04e67af739d9b0fc0b9da9ce04457e395afc0`, `530` bytes): `Customer`, `Address`, `Product 1`, `Sales`, `Product 2`, `Sales.1`.

## Semántica de transformación

1. Transformar de ancho a largo apilando `(Product 1, Sales)` y `(Product 2, Sales.1)` en `(Product, Sales)`.
2. Excluir filas donde `Product` sea nulo o vacío.
3. Reemplazar guiones `"-"` por un espacio `" "` en `Product`.
4. Dividir `Address` por comas en 4 componentes: `Property Info`, `Town`, `Postal Code`, `Country` (aplicando `strip` en espacios circundantes).
5. Extraer la porción numérica de `Property Info` como entero en `Property Number`.
6. Asegurar `Sales` como entero en la salida.

## Política de columnas, tipos, nulos, duplicados y orden

- **Columnas exactas (7):** `Property Number`, `Town`, `Postal Code`, `Country`, `Customer`, `Product`, `Sales`.
- **Tipos:** `Property Number` y `Sales` enteros; el resto texto.
- **Duplicados:** Pueden existir múltiples filas por cliente (una por producto comprado); no deduplicar.
- **Orden:** No especificado en `query_full.md` (comparación independiente del orden de filas como multiconjunto).

## Invariantes funcionales

- La suma total de `Sales` en la salida equivale a la suma de `Sales` (cuando `Product 1` no es nulo) + `Sales.1` (cuando `Product 2` no es nulo).
- Ninguna fila de salida contiene `"-"` en `Product` ni `Product` nulo.

## Casos frontera y ambigüedades detectadas

- Si `Property Info` tuviera múltiples números o ninguno, el parseo fallaría si no hay dígitos; en el dominio esperado tiene un número de propiedad entero.

## Evidencia de interpretación

Derivado exclusivamente de `data/case_032/query_full.md` y encabezados de `input_01.csv`.
