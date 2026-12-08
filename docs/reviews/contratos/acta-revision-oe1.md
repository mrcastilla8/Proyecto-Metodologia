# Acta de revisión humana — Contratos y referencias OE1 (`WP-01-T08`)

- **Revisor designado:** `mrcastilla8` (único revisor humano; prohibido afirmar acuerdo interevaluador)
- **Estado del acta:** `RESTRINGIDA` *(decisión humana explícita de `mrcastilla8` comunicada en revisión OE1)*
- **Fecha de las decisiones humanas:** `2026-12-08` *(sin hora ni firma criptográfica atribuida; transcrita en repositorio el 2026-12-08)*

---

## Bloque A — Casos conformes con GT (`case_002`, `case_003`, `case_009`, `case_019`, `case_032`)

- **Contratos:** `docs/task-contracts/case_002.md`, `case_003.md`, `case_009.md`, `case_019.md`, `case_032.md` (v1.0.0)
- **Referencias:** `c0_case_002_v1.0.0` (14 filas), `c0_case_003_v1.0.0` (54 filas), `c0_case_009_v1.0.0` (65 filas), `c0_case_019_v1.0.0` (2 filas), `c0_case_032_v1.0.0` (12 filas).
- **Contraste GT:** Todos obtuvieron `CONFORME_CON_GT` (`equivalent=True`).
- **Decisión del investigador (`2026-12-08`):** `APROBADO` dentro de sus dominios y límites documentados (p.ej. ajuste de fin de mes en `case_003`, ventana y ciudades permitidas en `case_002`, stop-words en `case_009`, mínimo 7 corredores y umbral en `case_019`, formato de dirección de 4 componentes en `case_032`).

---

## Bloque B — Casos con discordancia documentada (`case_001`, `case_014`, `case_022`)

### 1. `case_001` (`c0_case_001_v1.0.0`)
- **Ejemplo / frontera:** Meses de 1 dígito (`01/02/2019`) y suma por `(Date, Dealership)` (48 filas).
- **Discrepancia observada:** `C0` ordena por `Date` ascendente (`01/01/2018` en fila 0) siguiendo literalmente `query_full.md`; `GT` conserva el orden original (`01/10/2018` en fila 0). Contenido de las 48 filas es idéntico (`content_equivalent=True`, `order_equivalent=False`).
- **Decisión del investigador (`2026-12-08`):** `RESTRINGIDO`
  - Aceptar sumas/agrupaciones y coincidencia en contenido de las 48 filas.
  - Evaluar el orden independientemente (`compare_content_and_order`).
  - Conservar abierta la interpretación cronológica vs lexicográfica; **no** modificar `C0` para imitar `GT` ni confirmar `DEF-ORD` sobre ese punto (`disputed_aspects=["order"]` -> `INDETERMINADO`).

### 2. `case_014` (`c0_case_014_v1.0.0` -> `c0_case_014_v1.1.0`)
- **Ejemplo / frontera:** Imputación `Price=1.5`, `MemberID=0` y exceso redondeado a 2 decimales (20,278 filas).
- **Discrepancia observada en `v1.0.0`:** `C0 v1.0.0` (usando `round(x, 2)` decimal exacto de Python) difiere de `GT` en `98` tickets sobre `20,278` (testigo `TicketID=100188`: `13.57` vs `13.58`); `ROUND_HALF_UP` difiere en `444` tickets; la semántica pandas/NumPy (`round(x * 100.0) / 100.0` en IEEE-754 binary64) produce `0` discrepancias en los `20,278` tickets.
- **Decisión del investigador (`2026-12-08`):** `RESTRINGIDO`
  - Adoptar expresamente la semántica de redondeo pandas/NumPy en `C0 v1.1.0` (`c0_case_014_v1.1.0`).
  - Preservar `C0 v1.0.0` (`c0_case_014_v1.0.0`) accesible e identificable con su historial y hashes.
  - Verificar con pruebas unitarias independientes de frontera, regresión y contraste íntegro sobre los `20,278` tickets.
  - **No** autorizar `atol=0.01` arbitrario (se mantiene `atol=1e-6` por aritmética binaria).

### 3. `case_022` (`c0_case_022_v1.0.0`)
- **Ejemplo / frontera:** Ventana móvil de 7 días con las 6 primeras filas nulas (365 filas).
- **Discrepancia observada:** `C0` ordena cronológicamente (`01/01/2019` en fila 0); `GT` presenta `04/01/2019` en fila 0 (`content_equivalent=True`, `order_equivalent=False`).
- **Decisión del investigador (`2026-12-08`):** `RESTRINGIDO`
  - Exigir orden cronológico real al calcular la media móvil de 7 filas (primeras seis nulas).
  - Contrastar contenido y orden por separado con `GT` (`compare_content_and_order`).

---

## Bloque C — Protocolo de referencias discordantes (`WP-01-T07`)

- **Decisión del investigador (`2026-12-08`):** `RESTRINGIDO`
  - Adoptar protocolo de independencia de `C0` respecto de `GT`, versionado y hashes, testigos `C0`/`GT`, separación contenido/orden/formato/redondeo e indeterminación de aspectos disputados (`reference_disputed=True` / `disputed_aspects`).
  - Una discrepancia `C0`/`GT` nunca basta para adjudicar un defecto al SUT.
  - Restricción vigente: la evaluación sobre el aspecto disputado (p.ej. orden en `case_001`) permanece `INDETERMINADO` mientras la ambigüedad contractual siga abierta.
