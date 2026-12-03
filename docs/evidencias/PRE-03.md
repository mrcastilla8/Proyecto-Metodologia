# Evidencia de tarea PRE-03

- Estado: `COMPLETADO`
- Rama/commit/PR: `trabajo/castilla/pre03-fuente-prepbench`
- Responsable técnico: Agente de desarrollo (encargo acotado)
- Dependencias satisfechas: Ninguna requerida
- Comandos reales ejecutados: `git clone --depth 1 --branch main https://github.com/TsinghuaDatabaseGroup/prepbench.git $env:TEMP\prepbench-inspect`; `git -C $pb rev-parse HEAD`; `py -3.13 scripts/validate_dataset.py` (en checkout PrepBench); construcción de `datasets/manifests/prepbench.json` mediante `build_prepbench_manifest`; `py -3.13 scripts/validate_plan.py`; `py -3.13 -m pytest -q`; `py -3.13 -m ruff check src tests`; `py -3.13 -m unittest discover -s tests/planning -v`; `git diff --check`.
- Pruebas, conteos y salida: `validate_dataset.py` de PrepBench reportó `cases=306 input_tables=829 gt_cases=306 solution_cases=306 errors=0` sobre el commit `993a3139da932e144d588f7b775d092827fc89c8` (`main`, `2026-07-14T11:06:59+08:00`, release `v0.1.0`). Manifiesto generado con 306 casos `INSPECCIONADO_OK`, 829 hashes de tablas CSV, 306 hashes de `query_full.md`, política `allow_public_csv_or_gt_redistribution: false`, separación en 4 espacios y cola preliminar determinista de 306 candidatos sin selección piloto. Pruebas unitarias positivas y negativas de manifiesto y workspace materializado PASS.
- Archivos generados y SHA: `datasets/manifests/prepbench.json`, `src/tesis_exp/benchmark/__init__.py`, `src/tesis_exp/benchmark/prepbench.py`, `tests/benchmark/test_prepbench_manifest.py`, `docs/evidencias/prepbench-procedencia-y-licencias.md`, `docs/evidencias/PRE-03.md`, `planning/tasks.json` (hashes registrados en `SHA256SUMS.txt`).
- Gate técnico: `APROBADA`
- Gate metodológico y acta humana (si aplica): `APROBADA` — decisión explícita del investigador responsable (`mrcastilla8`) registrada en [aprobaciones-pre03-pre04.md](aprobaciones-pre03-pre04.md) (`2026-12-03T01:09:17Z`).
- Desviaciones, riesgos y limitaciones: No se redistribuyen CSV, GT ni soluciones de referencia en el repositorio público por restricción de `NOTICE.md` / términos upstream de Preppin' Data. No se declara elegibilidad científica definitiva ni se seleccionan tareas piloto (`WP-07-T01` posterior).
