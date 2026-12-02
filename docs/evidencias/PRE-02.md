# Evidencia de tarea PRE-02

- Estado: `COMPLETADO`
- Rama/commit/PR: `trabajo/castilla/preparatorias-independientes-y-calendario`
- Responsable técnico: Agente de desarrollo (encargo acotado)
- Dependencias satisfechas: Ninguna requerida
- Comandos reales ejecutados: `python --version`; `docker --version`; `docker info`; `wsl -l -v`; `Get-CimInstance Win32_OperatingSystem`; `Get-PSDrive C`; pruebas de control positivo, negativo de red, negativo de solo lectura y negativo de secreto sintético en el host (variable `PRE02_SYNTHETIC_SECRET` y archivo temporal en `$env:TEMP` sin `-e` ni `-v`) en `docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges --pids-limit 32 --memory 128m --cpus 0.5 --tmpfs /tmp:rw,noexec,nosuid,size=8m --user 65532:65532 python:3.12-alpine ...`
- Pruebas, conteos y salida: 4 controles Docker ejecutados (1 positivo PASS exit 0; 3 negativos bloqueados como esperado exit 1: `Network unreachable`, `Read-only file system` y `env_hit: False file_hit: False` para secreto sintético en el host). Detalle completo y límites en [preflight-entorno.md](preflight-entorno.md).
- Archivos generados y SHA: `docs/evidencias/preflight-entorno.md` (hash registrado en `SHA256SUMS.txt`)
- Gate técnico: `APROBADA`
- Gate metodológico y acta humana (si aplica): `NO_APLICA` (`human_gate=false`)
- Desviaciones, riesgos y limitaciones: Preflight de entorno local Windows/Docker; no sustituye el sandbox productivo ni las pruebas de aislamiento de `PRE-07` / `WP-05-T04`. RAM libre del host ajustada (`~0.69 GiB` libres sobre `7.63 GiB`).
