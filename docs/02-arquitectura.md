# Arquitectura y contratos técnicos (diseño, no implementación)

## Decisión arquitectónica

Computadora Windows 8 GB RAM, i5-12500H, Docker Desktop/WSL2; API externa exclusivamente para generar código; ejecución local secuencial de SUT aislados. Sin GPU obligatoria, backend web, DB externa, Kubernetes ni herramientas infra desproporcionadas. PowerShell es el shell del usuario.

## Dominios de módulos previstos

```text
src/tesis_exp/
  cli.py
  contracts/       # modelos tipados, validaciones y esquemas
  benchmark/       # PrepBench, censo, hashes, licencias
  generation/      # cliente API, preflight, token-cost policy
  sut/             # original, adapter, freeze, manifiestos
  execution/       # sandbox Docker, límites, eventos y errores
  oracle/          # referencias, equivalencia y clasificación
  adjudication/    # etiqueta independiente y testigos
  controls/        # C0 y C1
  metamorphic/     # registry P/T/R, precondiciones, variantes y motor
  experiment/      # partición, planner, presupuesto y runners A/B/AB
  effort/          # cronómetro y clasificación humano/agente/CPU
  analysis/        # métricas, pareo, cluster por tarea
  reporting/       # reportes, figuras e integridad
```

## Contratos

| Contrato | Campos mínimos obligatorios |
|---|---|
| TaskSpec | schema_version, task_id, benchmark_sha, query_source_hash, inputs, output_policy, domain, human_review |
| GenerationRecord | id, task_id, model_requested, model_resolved, prompt_sha, response_sha, timestamp_utc, generation_parameters, attempt_index, status, usage |
| SUTManifest | sut_id, task_id, source=C2/C1/C0, original_sha, adapter_sha_optional, frozen_at, environment_sha, adaptation_test |
| MRSpec | mr_id, version, domains, P, T, R, comparator, tolerance, counterexamples, estimated_calls, review_status |
| ExecutionResult | run_id, call_id, sut_sha, input_sha, output_sha_optional, status, duration_ms, limits, env_sha |
| AdjudicationRecord | sut_id, task_id, status, witness_ids, independent_reference_sha, review_author, reviewed_at |
| ExperimentRun | run_id, task_id, sut_id, arm, budget_E, plan_sha, actual_calls, verdict, env_sha |
| EffortEvent | actor_type, human_id_if_applicable, activity_id, task_id, mr_id_optional, event_type, timestamp_utc, active_seconds |
| EvidenceManifest | run_id, files_with_sha256, producer, versions, limitations |

No inventar nombres definitivos de API sin validar esquema y compatibilidad. Los módulos no deben importar GT hacia generation ni sandbox.

## Runtime seguro

- Solo un SUT concurrente (laptop 8GB).
- Contenedor nuevo por ejecución, no-root, red deshabilitada, cap-drop, root filesystem de solo lectura, tmpfs/salida limitada, pids y cpu/mem limitados; sin montaje de Docker socket, carpetas host amplias, GT ni secretos.
- Límites iniciales a ensayar: ~768 MiB RAM, 1 CPU, 30s, pids limit; calibrar pre-P1 sin privilegiar brazos. No confiar en contenedor como aislamiento perfecto.
- Registrar stdout/stderr saneados, salida tabular, tiempo, exit_status y logs de errores. Los datos del modelo son siempre no confiables.

## Almacenamiento y reproducibilidad

JSON por manifiesto, JSONL append-only por evento, CSV para matrices y tablas, archivos tabulares separados, gráficos estáticos e informes MD/PDF. Nunca sobrescribir runs; vincular a SHA-256, seed, lockfile, commit y time UTC. Para Git público publicar solo material permitido y desprovisto de secretos. Los scripts de reporte deberán reconstruirse desde datos crudos.

## Calidad / CI

Python + pandas + Pydantic + pytest + Ruff, dependencias fijadas mediante lock tras preflight. CI sobre PR: validación de documentación y arnés de confianza. No invocar APIs pagadas ni ejecutar programas LLM en runners públicos.
