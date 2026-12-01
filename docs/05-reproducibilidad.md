# Integridad, reproducibilidad y publicación

## Identidades y hashes

Cada TaskSpec, SUTManifest, MRSpec, ExecutionResult y EvidenceManifest tendrá identificador, versión, enlace a fuente y SHA-256 relevante. Cada run_id deberá ser único. Los eventos son append-only; no sobrescribir archivos previos ni modificar códigos congelados.

Registro mínimo por llamada: run_id, arm, task_id, sut_id, sut_sha, input_sha, output_sha (si existe), MR_id si aplica, aplicabilidad, seed, referencia_id, presupuesto, invocaciones, duración, exit_status, env_sha, timestamp_utc.

## Fuente externa

Clonar benchmark solo como fuente; fijar commit antes de censo y verificar licencia. Los archivos de referencia no entran en prompt/generation/workspace/SUT. Respetar diferencias entre salida oficial y el contrato funcional textual.

## Aislamiento

Cifrar/ocultar claves en entorno local. Evitar incluir dataset restringido, respuesta con secretos, directorios locales del usuario o identificadores privados en el repositorio público. Si las políticas impiden publicar un dato, registrar fuente pública y SHA en manifiesto para reproducción autorizada.

## Pruebas

Prueba limpia desde lockfile, tests de contratos, referencia y MR en controles, integración con SUT controlado y verificación de infraestructura. Re-ejecutar P1 sin re-generar LLM salvo protocolo explícito: reproducción utiliza los SUT congelados.

## Archivos generados

Los informes finales son derivados de registros inmutables. Cada tabla o figura debe indicar archivo de origen, comandos, fecha de cálculo y denominadores. Los datos de demostración se identifican como SINTETICOS/ILUSTRATIVOS y no se mezclan con resultados P1.
