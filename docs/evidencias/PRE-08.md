# Evidencia de tarea PRE-08

- Estado: `COMPLETADO`
- Rama/commit/PR: `trabajo/castilla/pre08-cronometraje-real` (extiende `src/tesis_exp/effort/timer.py` de PR #10 `cf986757ca5921c9c61eee633bd0a208ed381b9e`)
- Responsable técnico: Agente de desarrollo (encargo acotado)
- Dependencias satisfechas: Ninguna requerida
- Comandos reales ejecutados: `py -3.13 -m pytest -q tests/effort`; `py -3.13 -m ruff check src tests`; `py -3.13 scripts/validate_plan.py`
- Pruebas, conteos y salida: Pruebas unitarias PASS verificando `INICIO`, `PAUSA`, `REANUDACION`, `FIN`, `ESTADO`, persistencia JSONL append-only con `FileLock`, metadata de sesión (`.meta.json` con `artifact_id`, `artifact_sha256` y `assistance_mode`), cálculo de `active_seconds` sin inventar hora de fin, rechazo de secuencias inválidas/terminales, rechazo de hashes discordantes y rechazo de eventos sintéticos.
- Archivos generados y SHA: `src/tesis_exp/effort/timer.py`, `src/tesis_exp/effort/cli.py`, `src/tesis_exp/effort/__main__.py`, `scripts/effort_timer.py`, `tests/effort/test_timer.py`, `tests/effort/test_cli.py`, `docs/evidencias/PRE-08.md` (hashes registrados en `SHA256SUMS.txt`).
- Gate técnico: `APROBADA`
- Gate metodológico y acta humana (si aplica): `NO_APLICA` (`human_gate=false`)
- Desviaciones, riesgos y limitaciones: Los fixtures y ejecuciones de pruebas unitarias en `tests/effort/` son exclusivamente sintéticos; el cierre a `COMPLETADO` se respalda en la primera sesión humana real verificada abajo. El archivo JSONL privado permanece fuera de Git (`artifacts/effort/` en `.gitignore`) y este tiempo de revisión administrativa no se mezcla con las métricas futuras de esfuerzo OE3 (especificación y mantenimiento de relaciones metamórficas).

## Primer registro humano real verificado (resumen sanitizado)

- **Sesión (`session_id`):** `hum-pre-cierre-01`
- **Actor y naturaleza:** `actor: "HUMANO"`, `synthetic: false`
- **Modalidad (`assistance_mode`):** `REVISION_HUMANA_PROPUESTA_IA`
- **Artefacto revisado:** `PRE-03_PRE-04_CIERRE` ([aprobaciones-pre03-pre04.md](aprobaciones-pre03-pre04.md))
- **SHA-256 del artefacto:** `8611b60995333663cbf0fe1861de760e827eddb4603b68e8334c2cd0e7cc5eaa`
- **Eventos observados:**
  - `INICIO` (`event_id`: `142c2522-338f-4177-bbad-c9ea3a7468fc`) — `2026-12-03T01:23:23.792683+00:00`
  - `FIN` (`event_id`: `eef1fcde-5902-4b4d-8927-ade542ef0202`) — `2026-12-03T01:25:07.316132+00:00`
- **Estado y duración activa neta:** `FINALIZADA`, `event_count: 2`, `active_seconds: 103.523449`
- **Integridad verificada en local (`effort_timer.py estado`):**
  - `artifacts/effort/PRE-08-revision-pre03-pre04-01.jsonl` (excluido de Git) — SHA-256 local: `02bb916c0082c386524966cbc8b2ea5ed440cba3081d6e542941938f492188b7`
  - `artifacts/effort/PRE-08-revision-pre03-pre04-01.jsonl.meta.json` (excluido de Git) — SHA-256 local: `b9bd9f16f17425f97543d7ff832e3184314b4c1856eee79ce7eb8852b6770474`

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
