# Evidencia de tarea PRE-07

- Estado: `COMPLETADO`
- Rama/commit/PR: `trabajo/castilla/pre07-aislamiento`
- Responsable técnico: Agente de desarrollo (encargo acotado)
- Dependencias satisfechas: Ninguna requerida (`PRE-02` reutilizado como preflight base)
- Comandos reales ejecutados: `py -3.13 -m pytest -v tests/execution`; `py -3.13 scripts/validate_plan.py`; `py -3.13 -m pytest -q`; `py -3.13 -m ruff check src tests`; `py -3.13 -m unittest discover -s tests/planning -v`; `git diff --check`.
- Pruebas, conteos y salida: `tests/execution` obtuvo `10 passed` en Windows Docker Desktop y en Ubuntu CI (5 pruebas de política + 5 pruebas reales en contenedores Docker `python:3.12-alpine` verificando red deshabilitada, usuario no-root —`UID:GID` no-root del host en POSIX cuando corresponde y `65532:65532` en Windows/fallback—, sistema de archivos de solo lectura, ausencia de credenciales del host, ausencia de Docker socket, invisibilidad de secreto y referencia sintéticos, bloqueo de escapes por rutas relativas/symlinks, timeout externo efectivo con verificación de limpieza de contenedor y límite de memoria). Detalle completo en [aislamiento.md](aislamiento.md).
- Archivos generados y SHA: `src/tesis_exp/execution/__init__.py`, `src/tesis_exp/execution/sandbox.py`, `tests/execution/test_sandbox_policy.py`, `tests/execution/test_sandbox_docker.py`, `docs/evidencias/aislamiento.md`, `docs/evidencias/PRE-07.md`, `planning/tasks.json` (hashes registrados en `SHA256SUMS.txt`).
- Gate técnico: `APROBADA`
- Gate metodológico y acta humana (si aplica): `NO_APLICA` (`human_gate=false`)
- Desviaciones, riesgos y limitaciones: Ejecución estrictamente secuencial mediante `FileLock` para respetar los ~7.63 GiB de RAM del host Windows. No se implementa todavía el motor experimental completo de `WP-05`.
