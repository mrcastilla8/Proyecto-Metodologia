# Evidencia de tarea PRE-08

- Estado: `VALIDADO_TECNICAMENTE`
- Rama/commit/PR: `trabajo/castilla/preparatorias-independientes-y-calendario` (reutiliza `src/tesis_exp/effort/timer.py` de PR #10 `cf986757ca5921c9c61eee633bd0a208ed381b9e`)
- Responsable técnico: Agente de desarrollo (encargo acotado)
- Dependencias satisfechas: Ninguna requerida
- Comandos reales ejecutados: `python -m pytest -q tests/effort/test_timer.py`; `python -m ruff check src tests`
- Pruebas, conteos y salida: Pruebas unitarias PASS verificando `INICIO`, `PAUSA`, `REANUDACION`, `FIN`, persistencia JSONL append-only con `FileLock`, cálculo de `active_seconds`, rechazo de secuencias inválidas/terminales y rechazo de eventos sintéticos en `active_seconds`.
- Archivos generados y SHA: `src/tesis_exp/effort/timer.py`, `tests/effort/test_timer.py` (hashes registrados en `SHA256SUMS.txt`)
- Gate técnico: `APROBADA`
- Gate metodológico y acta humana (si aplica): `NO_APLICA` (`human_gate=false`)
- Desviaciones, riesgos y limitaciones: **Bloqueo de cierre a `COMPLETADO`:** el criterio de aceptación exige el primer evento real rastreable de una sesión humana. Todas las ejecuciones actuales son pruebas unitarias sintéticas; no se ha registrado ni se debe inventar ni reconstruir retrospectivamente una sesión humana real. Por ello permanece en `VALIDADO_TECNICAMENTE`.
