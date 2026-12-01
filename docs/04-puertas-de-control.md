# Puertas metodológicas V0–V6 y estados de avance

**Una puerta es validación científica/técnica: no es un valor booleano que Codex pueda establecer por conveniencia.**

| Gate | Condición de entrada/salida | Evidencia necesaria | Si falla |
|---|---|---|---|
| V0 Proveniencia | Benchmark+fuente+modelo+SUT+environment con hashes, particiones y GT aislado | Manifiestos, test de separación | Bloquear corridas científicas |
| V1 Referencia | Contrato y referencia independiente validados; discrepancias resueltas | Testigos y revisión humana | Excluir/restringir tarea |
| V2 Validez MR | P/T/R, dominio, contraejemplos, C0 conforme, aprobación por tarea-MR | Matriz de validación | Rechazar/restringir MR |
| V3 Mutantes | C1 solo no equivalentes, con testigo de error silencioso | Diff de mutación y testigo independiente | Excluir mutante de positivos |
| V4 Comparabilidad | SUT congelado, E real, selection/seed previos, sandbox uniforme, NA/errores controlados | Plan + logs por brazo | Invalidar comparación afectada |
| V5 Análisis | C2 separado, labels independientes, denominadores correctos, unidades tarea–SUT y cluster | Scripts y tablas verificadas | No concluir efectividad |
| V6 Esfuerzo | Cronometraje real, modalidad, autoría/revisión y calidad | Events EffortEvent y actas | No reportar efecto humano |

## Estados de tarea

`PENDIENTE`, `EN_CURSO`, `IMPLEMENTADO_SIN_VALIDAR`, `VALIDADO_TECNICAMENTE`, `BLOQUEADO`, `COMPLETADO`.

- `COMPLETADO` requiere pruebas y, cuando `human_gate=true`, acta humana referenciada.
- `BLOQUEADO` no es un fracaso ficticio; debe registrar motivo, trabajo que sí puede continuar y resolución requerida.
- Cumplir PRE/WP técnico no implica automáticamente V0–V6 completos: requieren evidencia por contexto.

## Respetar ausencia de evidencia

No generar un informe que presente P1 como realizado si solo P0 pasó tests. No acreditar 'cuatro tareas piloto' sin sus cuatro identificadores y corridas. No declarar validación de MRs sobre todo PrepBench tras comprobar un único caso.
