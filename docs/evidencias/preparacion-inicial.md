# Evidencia de preparación inicial

- Estado: `VALIDADO_TECNICAMENTE` (PR #10 fusionado en `main` en commit `cf986757ca5921c9c61eee633bd0a208ed381b9e`).
- Rama original del PR #10: `trabajo/preparacion/preflight-inicial`.
- Alcance implementado en PR #10: PRE-01 auditoría de disponibilidad; PRE-02 preflight de entorno; PRE-05 contratos; PRE-07 smoke test acotado; PRE-08 temporizador con historial prospectivo.
- Experimentos P1/P2, C2, generación Gemini y gasto API: no ejecutados.
- PRE-03/04/07 (productivo): sus gates y pendientes continúan abiertos.

## Resultados observados

- Plan inicial: `python scripts/validate_plan.py` — PASS tras corregir filtro de `.git` y cachés y regenerar el manifiesto.
- Pruebas: `pytest -q` — 19 passed.
- Estilo: `ruff check src tests` — PASS.
- Regresión documental: `python -m unittest discover -s tests/planning -v` — PASS.
- Higiene: `git diff --check` — PASS.
- Entorno: Windows PowerShell; Python 3.13.7; pandas 2.3.3; Docker Engine 29.9.3 (Linux, 16 CPUs expuestas, 3,907,194,880 bytes de memoria reportada por daemon).
- P0 histórico ejecutable: no incluido en el paquete; no se reejecutó ni se inventaron resultados.
- Entorno reproducible: CI fijado a Python 3.13 y dependencias enumeradas en `requirements-dev.txt`; Windows local observado en Python 3.13.7 (mismo minor 3.13, parche de runner independiente), pandas 2.3.3 y Docker Engine 29.9.3. pandas/Docker no se instalan en CI de contratos.
- CI del PR #10 falló inicialmente por cachés y normalización del SHA del validador; tras incorporar las correcciones, el PR #10 fue fusionado en `main` (`cf986757ca5921c9c61eee633bd0a208ed381b9e`) con CI en `SUCCESS` y 77 pruebas unitarias aprobadas.
- Revisión técnica del PR #10: el historial terminal ahora rechaza eventos después de FIN. La adjudicación separa etiqueta funcional, estado de revisión y hash de acta humana externa; los hashes no autentican revisores. Regresión: `pytest -q` 77 passed; Ruff, validador y `git diff --check` PASS. Persisten las limitaciones metodológicas y la ausencia de revisión humana de contratos/datos reales.

## Comandos de aislamiento ejecutados

Control de red positivo (debe fallar):

```powershell
docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges --pids-limit 32 --memory 128m --cpus 0.5 --tmpfs /tmp:rw,noexec,nosuid,size=8m --user 65532:65532 python:3.12-alpine python -c "import socket; s=socket.socket(); s.settimeout(1); s.connect(('1.1.1.1',80))"
```

Resultado: `OSError: [Errno 101] Network unreachable` (salida 1).

Perfil de control: el proceso reportó UID 65532; raíz visible en modo solo lectura; `--cap-drop ALL`, `no-new-privileges`, 32 PID, 128 MiB, 0.5 CPU y `/tmp` de 8 MiB con `noexec,nosuid`. El comando separado para consultar recursos vio solo el filesystem del contenedor y no encontró `/reference`.

**Límite:** esto es un smoke test del perfil, no demuestra seguridad absoluta ni prueba todavía montajes productivos, aislamiento real de GT/secretos, lectura negativa de una referencia montada o límites ante carga hostil. PRE-07 y WP-05 deben implementar y validar el runner completo antes de ejecutar SUT.

## Revisión humana pendiente

La validación estructural de contratos no aprueba TaskSpec, MRs, etiquetas ni protocolo. Se requiere revisión humana de PRE-03 y decisiones metodológicas correspondientes. El cronómetro no registra sesiones del investigador en estas pruebas; todos los tiempos de tests son sintéticos y no se incorporan como esfuerzo humano.

Las adjudicaciones guardan por separado `label` (conforme/defecto confirmado/indeterminado), `decision` (aprobado/restringido/rechazado), `reviewer_id`, `reviewed_at_utc`, `evidence_sha256` y `review_act_sha256`. El hash es solo una referencia de integridad, no autenticación ni firma. Un revisor humano debe producir y custodiar un acta real con identidad verificable, motivo y testigos; el responsable debe cotejarla antes de registrar el estado. El validador estructural no puede autenticar la identidad ni convertir una etiqueta en verdad científica. `INDETERMINADO` conserva incertidumbre y no admite `APROBADO` como resultado resuelto.
