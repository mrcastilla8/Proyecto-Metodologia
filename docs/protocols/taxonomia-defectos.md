# Taxonomía multietiqueta de defectos semánticos silenciosos (`WP-02-T01`)

- **Versión:** `1.0.0`
- **Gate metodológico asociado:** `V1` / `V3` / `V5`
- **Estado de revisión humana:** `APROBADO` (`mrcastilla8`, `2026-12-08` — taxonomía multietiqueta de 10 códigos `DEF-*` aprobada; unidad primaria `(tarea, SUT_congelado)`)

## 1. Principios de etiquetado

1. **Unidad primaria invariante:** la unidad primaria de evaluación es el par `(tarea, SUT_congelado)`. Un SUT defectuoso puede recibir **múltiples etiquetas** de esta taxonomía sin duplicar el denominador de programas ni de tareas en los reportes.
2. **Condición previa obligatoria:** solo se asignan etiquetas de defecto semántico cuando el programa **ejecuta sin excepción ni timeout** y produce una **salida estructuralmente válida** conforme al contrato (`SALIDA_ESTRUCTURALMENTE_INVALIDA`, `ERROR_SINTAXIS`, `EXCEPCION` y `TIMEOUT` quedan fuera de esta taxonomía).
3. **Testigo independiente:** toda etiqueta requiere un testigo reproducible `(entrada, salida_SUT, salida_referencia)` que evidencie la discrepancia.

## 2. Catálogo de códigos (`v1.0.0`)

| Código | Categoría | Criterio observable | Ejemplo positivo (SÍ aplica) | Contraejemplo (NO aplica) |
|---|---|---|---|---|
| `DEF-FILT` | Filtrado | Conserva filas fuera de condición o descarta filas que satisfacen el predicado del contrato. | Usa `>` en lugar de `>=` en `Number of Riders >= 7` (`case_019`). | El programa lanza `KeyError` al filtrar una columna inexistente (`EXCEPCION`). |
| `DEF-GRP` | Agrupaciones | Clave de `groupby` incompleta, errónea o con `dropna=True` que elimina grupos válidos. | Agrupa solo por `TicketID` omitiendo `MemberID` (`case_014`). | Falta la columna `TicketID` en la salida (`SALIDA_INVALIDA`). |
| `DEF-AGG` | Agregaciones | Función de agregación incorrecta (`mean` vs `sum`, `round` vs `floor`, denominador erróneo). | Usa `round()` en lugar de `math.floor()` en promedio de tiempo (`case_019`). | Diferencia de `1e-9` dentro de tolerancia `1e-6` aprobada (`CONFORME_EN_DOMINIO`). |
| `DEF-JOIN` | Joins y combinaciones | Tipo de join incorrecto (`inner` vs `left`), clave mal emparejada o producto cartesiano indebido. | Hace `inner join` y descarta contratos sin match o invierte filtro `<=` (`case_003`). | Error de memoria por tamaño de join (`EXCEPCION`). |
| `DEF-DUP` | Duplicados | Elimina duplicados legítimos, conserva duplicados prohibidos o toma `last` en vez de `first`. | Deduplica `(City, Date, Metric)` tomando el último registro en vez del primero (`case_002`). | Permuta el orden de filas en una tarea orden-independiente (`CONFORME_EN_DOMINIO`). |
| `DEF-NULL` | Nulos | Omite imputación obligatoria, propaga `NaN` silenciosamente o confunde `0` con `NULL`. | Omite imputar `Price = 1.5` o `MemberID = 0` (`case_014`) o rellena las 6 primeras filas de `case_022`. | Representación `NaN` vs `None` bajo política `NA_EQUIVALENT` (`CONFORME_EN_DOMINIO`). |
| `DEF-CONV` | Conversiones | Parseo o formateo erróneo de fechas, tipos numéricos o unidades (`MM/DD` vs `DD/MM`, segundos vs minutos). | Formatea `Date` como `YYYY-MM-DD` en vez de `DD/MM/YYYY` (`case_001`). | Falla `strptime` con `ValueError` no capturado (`EXCEPCION`). |
| `DEF-DERIV` | Columnas derivadas | Fórmula de columna calculada errónea, regex/split mal indexado o limpieza de texto incompleta. | Omite `Blue Cars` en `Total Cars Sold` (`case_001`) o no reemplaza `"-"` en `Product` (`case_032`). | Columna derivada ausente en esquema de salida (`SALIDA_INVALIDA`). |
| `DEF-ORD` | Orden | Ordenamiento incorrecto (lexicográfico en vez de cronológico, `desc` en vez de `asc`, desempate invertido) cuando el contrato exige orden. | Ordena por `Name` ascendente en vez de orden inverso en `case_003`. | Orden distinto cuando el contrato declara `order_sensitive=False` (`CONFORME_EN_DOMINIO`). |
| `DEF-RESHAPE` | Reestructuración / Pivot | Pérdida de columnas/categorías en `pivot`, `melt` o `append/union` de tablas. | Apila solo `Product 1` omitiendo `Product 2` (`case_032`) o pierde una de las 4 métricas en `case_002`. | Columnas de salida en orden distinto cuando `check_column_order=True` (`SALIDA_INVALIDA`). |

## 3. Reglas de multietiqueta

- Se permite asignar $k \ge 1$ códigos por `(tarea, SUT)` defectuoso (p.ej. `["DEF-FILT", "DEF-AGG"]`), ordenados alfabéticamente y sin duplicados en la lista de etiquetas del SUT.
- Los conteos por categoría se reportan sobre el total de programas evaluados o defectuosos **aclarando explícitamente que la suma por categorías puede superar el total de programas defectuosos**.
