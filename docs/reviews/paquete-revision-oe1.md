# Paquete compacto de revisión humana — OE1 (WP-01 y WP-02)

- **Revisor designado:** `mrcastilla8` (único revisor humano)
- **Estado global:** `PENDIENTE` *(ninguna decisión ha sido firmada ni simulada por el agente)*

Este documento agrupa en una sola vista las 8 tareas con `human_gate=true` de OE1 (`WP-01-T01`, `T04`, `T07`, `T08` y `WP-02-T01`, `T03`, `T06`, `T07`) para evitar revisiones fragmentadas.

| Bloque | Tareas cubiertas | Archivo a abrir | Qué comprobar | Opciones | Si se acepta | Restricciones que permanecen |
|---|---|---|---|---|---|---|
| 1. Contratos e interpretación | `WP-01-T01`, `WP-01-T08` | [acta-revision-oe1.md](contratos/acta-revision-oe1.md) | 8 contratos en `docs/task-contracts/` (esquemas, orden, nulos, ambigüedades) | `APROBADO \| RESTRINGIDO \| RECHAZADO` | Habilita uso de contratos para MRs en `WP-03`/`WP-04` | No equivale a selección de piloto `P1` (`WP-07-T01`) |
| 2. Referencias C0 y discordancias GT | `WP-01-T04`, `WP-01-T07` | [referencias-discordantes.md](../protocols/referencias-discordantes.md) y [contrastes-oe1.json](../evidencias/contrastes-oe1.json) | 5/8 conformes; 3 discordancias (`case_001` orden `DD/MM/YYYY` vs cronológico/GT, `case_014` redondeo `13.57` vs `13.58`, `case_022` orden) | `APROBADO \| RESTRINGIDO \| RECHAZADO` | Fija criterio de evaluación para casos disputados (`V1`) | Discordancias sin decisión se mantienen como `INDETERMINADO` |
| 3. Taxonomía multietiqueta | `WP-02-T01` | [taxonomia-defectos.md](../protocols/taxonomia-defectos.md) | 10 códigos `DEF-*`, criterios observables, ejemplos/contraejemplos | `APROBADO \| RESTRINGIDO \| RECHAZADO` | Habilita etiquetado oficial de defectos silenciosos | Fallos técnicos nunca se etiquetan como `DEF-*` |
| 4. Banco C0 en dominio | `WP-02-T03` | [bank.py](../../src/tesis_exp/controls/c0/bank.py) | Controles positivos y negativos fuera de dominio para 3/8 candidatos (`case_001`..`case_003`) | `APROBADO \| RESTRINGIDO \| RECHAZADO` | Habilita `WP-04` para validar MRs en `C0` | Cobertura declarada es `3_of_8`; no afirma corrección universal |
| 5. Adaptación y congelamiento SUT | `WP-02-T06` | [registry.py](../../src/tesis_exp/sut/registry.py) | Reglas de adaptación solo E/S mecánica, diff y prueba de equivalencia | `APROBADO \| RESTRINGIDO \| RECHAZADO` | Fija política de congelamiento previa a `WP-05-T03` y `WP-07-T04` | Prohibido editar algoritmos de SUT; no congela `C2` aún |
| 6. Adjudicación ciega | `WP-02-T07` | [review.py](../../src/tesis_exp/adjudication/review.py) | Ocultamiento de brazo (`A`/`B`/`A+B`), testigo y vínculo a `AdjudicationRecord` | `APROBADO \| RESTRINGIDO \| RECHAZADO` | Habilita flujo de adjudicación para `WP-07-T05` | Único revisor humano: no declarar acuerdo interevaluador |
