# Acta de revisión humana — Contratos y referencias OE1 (`WP-01-T08`)

- **Revisor designado:** `mrcastilla8` (único revisor humano)
- **Estado del acta:** `PENDIENTE` *(no firmada ni aprobada automáticamente)*
- **Fecha de decisión:** `PENDIENTE`

---

## Bloque A — Casos conformes con GT (`case_002`, `case_003`, `case_009`, `case_019`, `case_032`)

- **Contratos:** `docs/task-contracts/case_002.md`, `case_003.md`, `case_009.md`, `case_019.md`, `case_032.md` (v1.0.0)
- **Referencias:** `c0_case_002_v1.0.0` (14 filas), `c0_case_003_v1.0.0` (54 filas), `c0_case_009_v1.0.0` (65 filas), `c0_case_019_v1.0.0` (2 filas), `c0_case_032_v1.0.0` (12 filas).
- **Contraste GT:** Todos obtuvieron `CONFORME_CON_GT` (`equivalent=True`).
- **Propuesta técnica:** `APROBADO`.
- **Decisión del investigador:** `[ ] APROBADO  [ ] RESTRINGIDO  [ ] RECHAZADO`
- **Justificación del investigador:** `PENDIENTE`

---

## Bloque B — Casos con discordancia documentada (`case_001`, `case_014`, `case_022`)

### 1. `case_001` (`c0_case_001_v1.0.0`)
- **Ejemplo / frontera:** Meses de 1 dígito (`01/02/2019`) y suma por `(Date, Dealership)` (48 filas).
- **Discrepancia observada:** `C0` ordena por `Date` ascendente (`01/01/2018` en fila 0) siguiendo literalmente `query_full.md`; `GT` conserva el orden original (`01/10/2018` en fila 0). Contenido de las 48 filas es idéntico.
- **Propuesta técnica:** `RESTRINGIDO` — aceptar `case_001` fijando `order_sensitive=False` para contraste contra `GT` o manteniendo `order_sensitive=True` únicamente contra `C0` según `query_full.md`.
- **Decisión del investigador:** `[ ] APROBADO  [ ] RESTRINGIDO  [ ] RECHAZADO`
- **Justificación del investigador:** `PENDIENTE`

### 2. `case_014` (`c0_case_014_v1.0.0`)
- **Ejemplo / frontera:** Imputación `Price=1.5`, `MemberID=0` y exceso redondeado a 2 decimales (20,278 filas).
- **Discrepancia observada:** En `TicketID=100188`, `C0` obtiene `Total Excess=13.57` (round-half-to-even) frente a `13.58` en `GT`.
- **Propuesta técnica:** `RESTRINGIDO` — fijar tolerancia de redondeo `atol=0.01` en `Total Excess` y `Ticket Price Variance to Meal Deal Earnings` o especificar `ROUND_HALF_UP`.
- **Decisión del investigador:** `[ ] APROBADO  [ ] RESTRINGIDO  [ ] RECHAZADO`
- **Justificación del investigador:** `PENDIENTE`

### 3. `case_022` (`c0_case_022_v1.0.0`)
- **Ejemplo / frontera:** Ventana móvil de 7 días con las 6 primeras filas nulas (365 filas).
- **Discrepancia observada:** `C0` ordena cronológicamente (`01/01/2019` en fila 0); `GT` presenta `04/01/2019` en fila 0 (mismo cálculo de ventana cronológica, pero distinta ordenación de salida).
- **Propuesta técnica:** `RESTRINGIDO` — validar contenido por `(Date, Sales, Moving Avg Sales)` y verificar por separado la condición de orden cronológico.
- **Decisión del investigador:** `[ ] APROBADO  [ ] RESTRINGIDO  [ ] RECHAZADO`
- **Justificación del investigador:** `PENDIENTE`
