# Evidencia de tarea PRE-08

- Estado: `VALIDADO_TECNICAMENTE`
- Rama/commit/PR: `trabajo/castilla/pre08-cronometraje-real` (extiende `src/tesis_exp/effort/timer.py` de PR #10 `cf986757ca5921c9c61eee633bd0a208ed381b9e`)
- Responsable técnico: Agente de desarrollo (encargo acotado)
- Dependencias satisfechas: Ninguna requerida
- Comandos reales ejecutados: `py -3.13 -m pytest -q tests/effort`; `py -3.13 -m ruff check src tests`; `py -3.13 scripts/validate_plan.py`
- Pruebas, conteos y salida: Pruebas unitarias PASS verificando `INICIO`, `PAUSA`, `REANUDACION`, `FIN`, `ESTADO`, persistencia JSONL append-only con `FileLock`, metadata de sesión (`.meta.json` con `artifact_id`, `artifact_sha256` y `assistance_mode`), cálculo de `active_seconds` sin inventar hora de fin, rechazo de secuencias inválidas/terminales, rechazo de hashes discordantes y rechazo de eventos sintéticos.
- Archivos generados y SHA: `src/tesis_exp/effort/timer.py`, `src/tesis_exp/effort/cli.py`, `src/tesis_exp/effort/__main__.py`, `scripts/effort_timer.py`, `tests/effort/test_timer.py`, `tests/effort/test_cli.py`, `docs/evidencias/PRE-08.md` (hashes registrados en `SHA256SUMS.txt`).
- Gate técnico: `APROBADA`
- Gate metodológico y acta humana (si aplica): `NO_APLICA` (`human_gate=false`)
- Desviaciones, riesgos y limitaciones: **Bloqueo de cierre a `COMPLETADO`:** el criterio de aceptación exige el primer evento real rastreable de una sesión humana. Los fixtures y ejecuciones de pruebas unitarias en `tests/effort/` son exclusivamente sintéticos (no constituyen evidencia de sesiones humanas reales); no se ha registrado ni se debe inventar ni reconstruir retrospectivamente una sesión humana real. Por ello permanece en `VALIDADO_TECNICAMENTE`.

## Interfaz CLI para el investigador (`scripts/effort_timer.py` / `python -m tesis_exp.effort`)

Subcomandos disponibles sobre `EffortTimer`:

- `inicio`: inicia sesión real (`INICIO`), registra metadata (`session_id`, `actor`, `artifact_id`, `artifact_sha256`, `assistance_mode`) y calcula SHA-256 automáticamente si se pasa `--artifact`.
- `pausa`: registra evento `PAUSA` y reporta segundos en intervalos cerrados.
- `reanudacion`: registra evento `REANUDACION`.
- `fin`: registra evento `FIN` y calcula `active_seconds` neto.
- `estado`: consulta estado (`ACTIVA`, `PAUSADA`, `FINALIZADA`), número de eventos y duración acumulada en intervalos cerrados (`active_seconds` es `null` hasta `FIN`).

Modalidades de asistencia admitidas (`--assistance-mode`): `HUMANO_SOLO`, `ASISTIDO_IA`, `REVISION_HUMANA_PROPUESTA_IA`.

## Instrucciones PowerShell para la primera sesión humana real (p. ej. revisión de PRE-04 o PRE-03)

Ejecutar personalmente en PowerShell desde la raíz del repositorio (ejemplo para revisión de `PRE-04`):

```powershell
# 1. Definir ruta de sesión (fuera de fixtures sintéticos)
$sessionFile = "artifacts/effort/PRE-04-revision-humana-01.jsonl"

# 2. INICIO (al comenzar la revisión real)
py -3.13 scripts/effort_timer.py inicio `
  --session-file $sessionFile `
  --session-id "hum-pre04-01" `
  --actor HUMANO `
  --artifact "docs/evidencias/preflight-modelo.md" `
  --artifact-id "PRE-04" `
  --assistance-mode REVISION_HUMANA_PROPUESTA_IA

# 3. PAUSA (si se interrumpe la revisión)
py -3.13 scripts/effort_timer.py pausa --session-file $sessionFile

# 4. REANUDACION (al retomar la revisión)
py -3.13 scripts/effort_timer.py reanudacion --session-file $sessionFile

# 5. ESTADO (consulta en cualquier momento sin alterar el historial)
py -3.13 scripts/effort_timer.py estado --session-file $sessionFile

# 6. FIN (al concluir la revisión real)
py -3.13 scripts/effort_timer.py fin --session-file $sessionFile
```
