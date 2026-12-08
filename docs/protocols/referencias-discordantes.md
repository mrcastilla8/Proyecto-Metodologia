# Protocolo de referencias discordantes (`WP-01-T07`)

- **Versión:** `1.1.0`
- **Gate metodológico asociado:** `V1` (Referencia independiente y resolución de discrepancias)
- **Estado de aprobación humana:** `RESTRINGIDO` (`mrcastilla8`, `2026-12-08` — protocolo adoptado con separación contenido/orden/redondeo e indeterminación de aspectos disputados)

## 1. Principio rector

Una discordancia entre la especificación textual (`query_full.md`), la referencia independiente (`C0`), el Ground Truth oficial (`GT`) o la solución oficial de PrepBench **nunca se convierte automáticamente en defecto del SUT** ni se oculta modificando silenciosamente `C0` para forzar coincidencia con `GT`.

## 2. Tipos de discordancia contemplados

1. **Discordancia de ordenamiento (`ORDER_MISMATCH`):** `query_full.md` exige un orden específico, pero `GT` presenta otro orden (p.ej. conserva orden de entrada o usa orden lexicográfico vs cronológico).
2. **Discordancia de redondeo o punto flotante (`ROUNDING_DELTA`):** `C0` y `GT` coinciden en la fórmula pero difieren en el último dígito decimal por convención de redondeo (p.ej. `round` half-to-even de Python vs half-up de Tableau/Excel).
3. **Discordancia de formato o tipado (`FORMAT_DELTA`):** representación textual equivalente (p.ej. `"10"` vs `"10.0"`, `""` vs `NULL`).
4. **Discordancia semántica sustantiva (`SEMANTIC_CONFLICT`):** divergencia en filtrado, agrupación, join o manejo de nulos no atribuible a formato ni redondeo.

## 3. Procedimiento obligatorio ante una discordancia

1. **Detección aislada:** contrastar `C0` (derivado únicamente de `query_full.md`) contra `GT` en el espacio de referencia/adjudicación usando `compare_against_spec`.
2. **Separación de planos:**
   - Registrar la comparación **por contenido** (multiconjunto independiente del orden).
   - Registrar la verificación de la **condición textual** (orden, redondeo, formato) por separado.
3. **Clasificación provisional:** mientras no exista decisión humana, cualquier evaluación de SUT sobre el aspecto disputado debe marcarse como `INDETERMINADO` (`reference_disputed=True` en `ExecutionOutcomeInput`), nunca como `DEFECTO_CONFIRMADO`.
4. **Registro en ficha de revisión (`WP-01-T08`):** presentar al investigador responsable la especificación literal, el testigo exacto de `C0`, el testigo de `GT` y las opciones (`APROBADO` con política fijada, `RESTRINGIDO` excluyendo el aspecto disputado o `RECHAZADO` excluyendo la tarea).
5. **Trazabilidad:** conservar la versión original de `C0` y registrar cualquier ajuste posterior bajo nueva versión semántica.

## 4. Discordancias reales observadas en el contraste inicial OE1 (commit `993a3139`)

Durante el contraste controlado de las 8 referencias independientes `C0` (`v1.0.0`) contra `src/evaluate/gt/<case_id>/`:

| Caso | Resultado contraste | Tipo | Evidencia observada | Decisión humana requerida |
|---|---|---|---|---|
| `case_002` | `CONFORME_CON_GT` | — | 14/14 filas equivalentes (multiconjunto) | Confirmar contrato |
| `case_003` | `CONFORME_CON_GT` | — | 54/54 filas equivalentes con orden exacto | Confirmar contrato |
| `case_009` | `CONFORME_CON_GT` | — | 65/65 filas equivalentes (multiconjunto) | Confirmar contrato |
| `case_019` | `CONFORME_CON_GT` | — | 2/2 filas equivalentes con orden exacto | Confirmar contrato |
| `case_032` | `CONFORME_CON_GT` | — | 12/12 filas equivalentes (multiconjunto) | Confirmar contrato |
| `case_001` | `DISCORDANCIA_DOCUMENTADA` | `ORDER_MISMATCH` | 48/48 filas coinciden en contenido (`content_equivalent=True`), pero `GT` fila 0 es `01/10/2018` (orden original) mientras `query_full.md` exige ordenar por `Date` ascendente (`01/01/2018` en `C0`). | **RESTRINGIDO (`2026-12-08`):** aceptar contenido/sumas de 48 filas, evaluar orden por separado, mantener abierta interpretación cronológica vs lexicográfica y no confirmar `DEF-ORD` sobre ese punto (`disputed_aspects=["order"]`). |
| `case_014` | `v1.0.0`: `DISCORDANCIA_DOCUMENTADA`; `v1.1.0`: `CONFORME_CON_GT` | `VALUE_MISMATCH` (`ROUNDING_DELTA`) en `v1.0.0`; `NONE` en `v1.1.0` | 20278/20278 filas; `C0 v1.0.0` produce `98` discrepancias (testigo `TicketID=100188`: `13.57` vs `13.58`), `ROUND_HALF_UP` produce `444` y `C0 v1.1.0` (redondeo IEEE-754 binary64 escalado pandas/NumPy) produce `0` discrepancias. | **RESTRINGIDO (`2026-12-08`):** adoptar semántica pandas/NumPy en `C0 v1.1.0`, preservar `C0 v1.0.0` accesible/identificable y rechazar `atol=0.01` arbitrario. |
| `case_022` | `DISCORDANCIA_DOCUMENTADA` | `ORDER_MISMATCH` | 365/365 filas coinciden en contenido (`content_equivalent=True`); `GT` fila 0 es `04/01/2019` (`Moving Avg Sales` vacío) mientras `C0` ordenado cronológicamente inicia en `01/01/2019`. | **RESTRINGIDO (`2026-12-08`):** exigir orden cronológico real para calcular ventana de 7 filas (primeras 6 nulas) y contrastar contenido y orden por separado. |
