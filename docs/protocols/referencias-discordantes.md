# Protocolo de referencias discordantes (`WP-01-T07`)

- **Versión:** `1.0.0`
- **Gate metodológico asociado:** `V1` (Referencia independiente y resolución de discrepancias)
- **Estado de aprobación humana:** `PENDIENTE`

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
| `case_001` | `DISCORDANCIA_DOCUMENTADA` | `ORDER_MISMATCH` | 48/48 filas coinciden en contenido, pero `GT` fila 0 es `01/10/2018` (orden original) mientras `query_full.md` exige ordenar por `Date` ascendente (`01/01/2018` en `C0`). | Decidir si `order_sensitive=False` para contenido o exigir orden según `query_full.md`. |
| `case_014` | `DISCORDANCIA_DOCUMENTADA` | `VALUE_MISMATCH` (`ROUNDING_DELTA`) | 20278/20278 filas; en `TicketID=100188`, `C0` produce `Total Excess=13.57` (half-to-even) y `GT` produce `13.58` (half-up / redondeo previo). | Decidir tolerancia `0.01` en `Total Excess`/`Variance` o fijar redondeo `ROUND_HALF_UP`. |
| `case_022` | `DISCORDANCIA_DOCUMENTADA` | `ORDER_MISMATCH` | 365/365 filas; `GT` fila 0 es `04/01/2019` (`Moving Avg Sales` vacío) mientras `C0` ordenado cronológicamente inicia en `01/01/2019`. | Decidir si validar ventana en orden cronológico y comparar salida como multiconjunto o restringir orden. |
