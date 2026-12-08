# Paquete compacto de revisión humana — OE1 (WP-01 y WP-02)

- **Revisor designado:** `mrcastilla8` (único revisor humano; prohibido afirmar acuerdo interevaluador)
- **Estado global:** `COMPLETADO_CON_RESTRICCIONES` *(decisiones humanas explícitas de `mrcastilla8`, `2026-12-08`, transcritas el `2026-12-08` sin simular firma criptográfica ni segundo revisor)*

Este documento consolida las 8 tareas con `human_gate=true` de OE1 (`WP-01-T01`, `T04`, `T07`, `T08` y `WP-02-T01`, `T03`, `T06`, `T07`).

| Bloque | Tareas cubiertas | Archivo principal | Decisión humana (`2026-12-08`) | Condiciones / restricciones vigentes |
|---|---|---|---|---|
| 1. Contratos e interpretación | `WP-01-T01`, `WP-01-T08` | [acta-revision-oe1.md](contratos/acta-revision-oe1.md) | `RESTRINGIDO` | `case_002/003/009/019/032` aprobados en dominio; `case_001` contenido 48 filas aprobado con orden abierto (sin `DEF-ORD`); `case_014` `C0 v1.1.0` pandas/NumPy preservando `v1.0.0` (sin `atol=0.01`); `case_022` orden cronológico real para media móvil de 7 filas y contraste separado contenido/orden. |
| 2. Referencias C0 y discordancias GT | `WP-01-T04`, `WP-01-T07` | [referencias-discordantes.md](../protocols/referencias-discordantes.md) y [contrastes-oe1.json](../evidencias/contrastes-oe1.json) | `RESTRINGIDO` | Independencia `C0`/`GT`, versionado y hashes, testigos, separación contenido/orden/redondeo e indeterminación de aspectos disputados (`disputed_aspects`); una discrepancia `C0`/`GT` nunca basta para adjudicar defecto al SUT. |
| 3. Taxonomía multietiqueta | `WP-02-T01` | [taxonomia-defectos.md](../protocols/taxonomia-defectos.md) | `APROBADO` | 10 códigos `DEF-*`; unidad primaria `(tarea, SUT_congelado)`; fallos técnicos fuera de `DEF-*`; defecto semántico exige ejecución válida, salida estructural admisible y testigo independiente. |
| 4. Banco C0 en dominio | `WP-02-T03` | [bank.py](../../src/tesis_exp/controls/c0/bank.py) | `RESTRINGIDO` *(condición 8/8 implementada)* | Ampliado de `3_of_8` a `8_of_8` con positivos, expectativas independientes, fronteras, negativos fuera de dominio, hashes y limitaciones declaradas; `universal_correctness_claimed=False`. |
| 5. Adaptación y congelamiento SUT | `WP-02-T06` | [registry.py](../../src/tesis_exp/sut/registry.py) | `RESTRINGIDO` | Solo política de adaptación mecánica E/S, preservación original/hashes/diff y rechazo sin `EquivalenceEvidence` verificable (booleanos autodeclarados prohibidos). Adaptador completo en `WP-05-T03`; congelamiento `C2` real en `WP-07-T04`. |
| 6. Adjudicación ciega | `WP-02-T07` | [review.py](../../src/tesis_exp/adjudication/review.py) | `RESTRINGIDO` | Vista ciega con `blind_id` neutral sin `arm`, `sut_id`, `corpus` ni metadatos/textos filtradores; mapeo protegido en `BlindAuditMapping`; pruebas de filtraciones directas e indirectas; único revisor humano (`mrcastilla8`). |
