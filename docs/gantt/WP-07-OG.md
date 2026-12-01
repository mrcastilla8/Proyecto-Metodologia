# WP-07 — OG — Comparación piloto A / B / A+B

**Cronograma:** 2026-12-03 a 2026-12-05. **Estado:** PENDIENTE (esta ficha es planificación, no evidencia de implementación).

**Propósito:** Ejecutar P1 real con comparadores justos y producir resultados descriptivos, no inferencias confirmatorias.

## Prerrequisitos generales

**El listado exacto por tarea en `planning/tasks.json` prevalece.** Los paquetes se pueden trabajar por etapas; ver `docs/12-secuencia-ejecutable.md`.

WP-01-T08 | WP-02-T06 | WP-02-T07 | WP-04-T09 | WP-05-T10 | PRE-03 | PRE-04 | PRE-08

## Tareas

| ID | Tarea | Revisión metodológica humana |
|---|---|---|
| [WP-07-T01](../tasks/WP-07-T01.md) | Censo y selección piloto | Sí |
| [WP-07-T02](../tasks/WP-07-T02.md) | Preflight completo de P1 | Sí |
| [WP-07-T03](../tasks/WP-07-T03.md) | Generar corpus C2 previsto | No |
| [WP-07-T04](../tasks/WP-07-T04.md) | Congelar SUT P1 | Sí |
| [WP-07-T05](../tasks/WP-07-T05.md) | Adjudicar verdad independiente | Sí |
| [WP-07-T06](../tasks/WP-07-T06.md) | Planificar brazos pareados | Sí |
| [WP-07-T07](../tasks/WP-07-T07.md) | Ejecutar ronda inicial de dos tareas | No |
| [WP-07-T08](../tasks/WP-07-T08.md) | Completar segunda ronda condicionada | Sí |
| [WP-07-T09](../tasks/WP-07-T09.md) | Calcular métricas con denominadores | No |
| [WP-07-T10](../tasks/WP-07-T10.md) | Diferencias pareadas correctamente | No |
| [WP-07-T11](../tasks/WP-07-T11.md) | Informes descriptivos auditables | No |
| [WP-07-T12](../tasks/WP-07-T12.md) | Plan de congelamiento P2 | Sí |

## Entrega obligatoria

Toda tarea exige implementación del archivo previsto, pruebas negativas/positivas cuando corresponda, registros de comandos, evidencia en PR y resolución de bloqueos. El éxito del CI no sustituye la revisión semántica cuando el archivo de tarea tiene `human_gate=true`.

Consultar `docs/04-puertas-de-control.md` para los gates V0–V6, `planning/tasks.json` para dependencias exactas y `docs/templates/evidencia-tarea.md` para registro de salida.
