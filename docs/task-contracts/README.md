# Contratos funcionales de desarrollo OE1 (`WP-01-T01`)

## Alcance y separación respecto de P1

Este directorio contiene los contratos funcionales de **desarrollo e instrumentación para OE1** derivados del inventario oficial congelado de PrepBench (`commit: 993a3139da932e144d588f7b775d092827fc89c8`, `v0.1.0`, modo `clarified`, 306 casos y 829 tablas).

- **Este conjunto de 8 casos es exclusivamente instrumental para OE1** (validar `TaskSpec`, comparadores semánticos, referencias independientes `C0`, mutantes `C1`, clasificación y flujo de revisión).
- **No equivale a la muestra piloto definitiva `P1`**, la cual se seleccionará únicamente en `WP-07-T01` tras validar MRs en `C0` y sin observar resultados de `C2`.
- **No redistribuye datos CSV, GT ni soluciones oficiales** de PrepBench (`allow_public_csv_or_gt_redistribution: false`).

## Criterios de selección del conjunto de desarrollo OE1

Los 8 candidatos fueron seleccionados exclusivamente inspeccionando `query_full.md` y los encabezados/esquemas de `inputs/*.csv`, buscando diversidad estructural y operacional:

| Caso | Tablas | Operaciones principales | Desafío de fidelidad funcional |
|---|---:|---|---|
| `case_001` | 1 | Construcción de fecha, columna derivada, `groupby` + `sum`, orden obligatorio | Orden explícito (`Date`, `Dealership`), formato `DD/MM/YYYY`, enteros |
| `case_002` | 2 | Unión/append, filtrado de nulos y categorías, deduplicación, pivot ancho, ventana de fechas | Manejo de nulos post-pivot, deduplicación por primer registro, tipos enteros |
| `case_003` | 2 | Expansión cartesiana filtrada (join-like), aritmética de fechas, orden round-robin | Aumento de cardinalidad, orden determinista no trivial, formato `DD/MM/YYYY` |
| `case_009` | 2 | Limpieza de texto, tokenización, deduplicación por orden de aparición, anti-join | Preservación de puntuación/mayúsculas en `Tweet`, normalización separada para stop-words |
| `case_014` | 1 | Imputación de nulos, `groupby` + pivot por `Type`, mínimos, promedios y redondeo | Gran volumen (230k+ filas), división segura cuando conteo es 0, tolerancia decimal |
| `case_019` | 1 | Parseo de duraciones (`h ' ''` y `-`), agregación con `floor`, doble filtro, orden | Truncamiento hacia abajo (`floor`) vs redondeo, orden obligatorio con desempate |
| `case_022` | 1 | Orden cronológico previo, ventana móvil de 7 días, nulos iniciales, redondeo | Nulos obligatorios en las primeras 6 filas, orden temporal `DD/MM/YYYY` |
| `case_032` | 1 | Reshape ancho a largo (append), filtro de nulos, split de dirección, extracción entera | Eliminación de filas con `Product` nulo, preservación de orden/multiplicidad |

## Estado de revisión humana

Todos los contratos se crean en estado `PENDIENTE` para revisión del investigador responsable (`mrcastilla8`) en el paquete compacto de revisión de `WP-01-T08`.
