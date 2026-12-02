# Evidencia de tarea PRE-06

- Estado: `COMPLETADO`
- Rama/commit/PR: `trabajo/castilla/preparatorias-independientes-y-calendario` (reutiliza workflow `.github/workflows/validar-plan.yml` de PR #10 `cf986757ca5921c9c61eee633bd0a208ed381b9e`)
- Responsable técnico: Agente de desarrollo (encargo acotado)
- Dependencias satisfechas: Ninguna requerida
- Comandos reales ejecutados: `python scripts/validate_plan.py`; `python -m pytest -q`; `python -m ruff check src tests`; `python -m unittest discover -s tests/planning -v`; `git diff --check`
- Pruebas, conteos y salida: Workflow `.github/workflows/validar-plan.yml` verificado con permisos mínimos (`contents: read`), validación de manifiesto/DAG/SHA-256, `pytest`, `ruff`, pruebas negativas del validador y `git diff --check`. Sin secretos ni ejecución de SUT LLM ni llamadas a API de pago. Discrepancia documental con `.github/workflows/ci.yml` resuelta en `planning/tasks.json` y `docs/tasks/PRE-06.md` conservando el workflow funcional existente.
- Archivos generados y SHA: `.github/workflows/validar-plan.yml`, `docs/tasks/PRE-06.md`, `planning/tasks.json` (hashes registrados en `SHA256SUMS.txt`)
- Gate técnico: `APROBADA`
- Gate metodológico y acta humana (si aplica): `NO_APLICA` (`human_gate=false`)
- Desviaciones, riesgos y limitaciones: El CI público valida únicamente el arnés confiable, contratos, estilo y manifiesto; no ejecuta experimentos científicos ni SUT LLM.
