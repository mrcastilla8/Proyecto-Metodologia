# Cierre técnico OE1 (`WP-01` y `WP-02`) — Con restricciones documentadas

- **Estado de cierre:** `OE1 — COMPLETADO CON RESTRICCIONES METODOLÓGICAS DOCUMENTADAS`
- **Integración en `main`:**
  - **PR #17 (`WP-01`):** `MERGED` — rama `trabajo/castilla/oe1-wp01-criterios-funcionales` (HEAD `2f7f2c64ec64f6ca52ad4a6671dd0533619855a9`), merge `c85bb0d32dae8145b1c1ad6b73cdde6a34bd0403`, CI `main` **SUCCESS** (`https://github.com/mrcastilla8/Proyecto-Metodologia/actions/runs/48174186886`).
  - **PR #18 (`WP-02`):** `MERGED` — rama `trabajo/castilla/oe1-wp02-errores-silenciosos` (HEAD `a1eb3801c2a768032c349bfcf79e8c82760ab202`), merge `3e8869c1211aa8539433c01413344a366b9f43a3`, CI `main` **SUCCESS** (`https://github.com/mrcastilla8/Proyecto-Metodologia/actions/runs/48174271076`).
  - **SHA final de `main` integrado:** `3e8869c1211aa8539433c01413344a366b9f43a3`
- **Benchmark congelado:** PrepBench `v0.1.0` (`993a3139da932e144d588f7b775d092827fc89c8`), modo `clarified`
- **Candidatos de desarrollo (8):** `case_001`, `case_002`, `case_003`, `case_009`, `case_014`, `case_019`, `case_022`, `case_032`
- **Revisor humano:** `mrcastilla8` (único revisor humano; decisiones del `2026-12-08`, transcritas el `2026-12-08`)

## Matriz de criterios y evidencia rastreable

| Criterio | Estado técnico | Evidencia rastreable |
|---|---|---|
| Contratos funcionales (8 candidatos) | `COMPLETADO` (`RESTRINGIDO`) | `docs/task-contracts/case_*.md`, `docs/reviews/contratos/acta-revision-oe1.md`, `src/tesis_exp/contracts/task_spec.py` |
| Referencia `C0 case_014` (`v1.0.0` y `v1.1.0`) | `COMPLETADO` (`RESTRINGIDO`) | `src/tesis_exp/oracle/reference.py` (`v1.0.0`: 98 diffs; `ROUND_HALF_UP`: 444 diffs; `v1.1.0` binary64/pandas-NumPy: 0/20278 diffs), `docs/evidencias/contrastes-oe1.json` |
| Separación contenido/orden (`001` y `022`) | `COMPLETADO` (`RESTRINGIDO`) | `src/tesis_exp/oracle/comparators.py` (`compare_content_and_order`), `src/tesis_exp/oracle/classification.py` (`disputed_aspects`), `tests/unit/test_semantic_comparators.py` |
| Protocolo de referencias discordantes | `COMPLETADO` (`RESTRINGIDO`) | `docs/protocols/referencias-discordantes.md`, `docs/evidencias/WP-01-T07.md` |
| Taxonomía multietiqueta (10 `DEF-*`) | `COMPLETADO` (`APROBADO`) | `docs/protocols/taxonomia-defectos.md`, `src/tesis_exp/adjudication/statuses.py` |
| Banco C0 `8_of_8` (positivos, fronteras, negativos, hashes) | `COMPLETADO` (`RESTRINGIDO`) | `src/tesis_exp/controls/c0/bank.py` (`evaluate_c0_bank()`), `tests/unit/test_wp02_adjudication_and_controls.py` |
| Consistencia C1 (`c1_001_order_desc`) | `COMPLETADO` | `src/tesis_exp/controls/c1/mutants.py` (`INDETERMINADO_ASPECTO_DISPUTADO`, `defect_tags=[]`), `tests/unit/test_wp02_adjudication_and_controls.py` |
| Registro SUT con evidencia verificable | `COMPLETADO` (`RESTRINGIDO`) | `src/tesis_exp/sut/registry.py` (`EquivalenceEvidence`, sin auto-certificación), `tests/unit/test_wp02_gemini_and_sut_registry.py` |
| Adjudicación ciega y detección de filtraciones | `COMPLETADO` (`RESTRINGIDO`) | `src/tesis_exp/adjudication/review.py` (`BlindReviewPromptItem`, `BlindAuditMapping`, `BlindLeakageError`), `tests/unit/test_wp02_adjudication_and_controls.py` |
| Reporte OE1 (`C0`/`C1`/`C2` separados, `NO_ESTIMABLE`) | `COMPLETADO` | `src/tesis_exp/reporting/oe1.py`, `tests/unit/test_wp02_adjudication_and_controls.py` |
| Planificación y validador `RESTRINGIDA` | `COMPLETADO` | `scripts/validate_plan.py`, `planning/tasks.json`, `planning/decision-register.json`, `tests/planning/test_validate_plan.py` |

## Alcance conservado fuera de OE1

- No se generaron ni congelaron SUT `C2` reales (`WP-07-T03`, `WP-07-T04`).
- No se invocó Gemini / Vertex AI ni se consumió cuota.
- No se ejecutaron experimentos `A`/`B`/`A+B`, ni se eligió muestra `P1` (`WP-07-T01`), ni se avanzaron `PRE`, `OE2`, `OE3` o `OG`.
