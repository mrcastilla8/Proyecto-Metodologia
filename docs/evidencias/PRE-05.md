# Evidencia de tarea PRE-05

- Estado: `COMPLETADO`
- Rama/commit/PR: `trabajo/castilla/preparatorias-independientes-y-calendario` (reutiliza implementación de PR #10 `cf986757ca5921c9c61eee633bd0a208ed381b9e`)
- Responsable técnico: Agente de desarrollo (encargo acotado)
- Dependencias satisfechas: Ninguna requerida
- Comandos reales ejecutados: `python -m pytest -q`; `python -m ruff check src tests`; `python scripts/validate_plan.py`
- Pruebas, conteos y salida: Todos los 9 contratos (`TaskSpec`, `MRSpec`, `SUTManifest`, `GenerationRecord`, `ExecutionResult`, `AdjudicationRecord`, `EffortEvent`, `ExperimentRun`, `EvidenceManifest`) validados con pruebas positivas, negativas (estados inválidos, hashes ausentes, etiquetas sin evidencia) y exportación de JSON Schema en `tests/contracts/`.
- Archivos generados y SHA: `src/tesis_exp/contracts/models.py`, `tests/contracts/test_models.py`, `tests/contracts/test_effort_contract.py` (hashes registrados en `SHA256SUMS.txt`)
- Gate técnico: `APROBADA`
- Gate metodológico y acta humana (si aplica): `NO_APLICA` (`human_gate=false`)
- Desviaciones, riesgos y limitaciones: La validez estructural de los contratos Pydantic no certifica por sí misma gates científicos ni reemplaza la revisión humana de TaskSpec, MRs o adjudicaciones.
