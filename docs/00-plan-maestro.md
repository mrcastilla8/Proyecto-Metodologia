# Plan maestro y trazabilidad con Gantt

**Versión de planificación:** Fase 6, 30/11/2026. **Estado:** APTO_CON_RESERVAS para implementación preparatoria; la experimentación aún no se ha ejecutado.

La estructura sigue literalmente las ocho filas del Gantt: OE1.1, OE1.2, OE2.1, OE2.2, OE3.1, OE3.2, OG y Cierre. Las fechas originales permanecen en `docs/gantt/*`, incluso si transcurrieron; el proyecto registrará fechas reales por separado.

## Objetivos académicos (resumen operativo, no sustitución del texto)

- **OE1:** establecer/validar criterios de fidelidad funcional y caracterizar errores silenciosos, diferenciándolos de fallos de ejecución y discrepancias no funcionales.
- **OE2:** diseñar y validar relaciones derivadas de invariantes, con precondiciones explícitas y transformaciones controladas.
- **OE3:** definir/comprobar mecanismo relacional reutilizable y medir especificación, revisión y mantenimiento de sus relaciones.
- **OG:** desarrollar y validar estrategia complementaria para detectar defectos que persisten tras pruebas por ejemplos en código generado por LLM.

Los literales completos están en el Capítulo 1 integrado del 28/11. No reformules los objetivos para ajustar métricas.

## Paquetes y cantidades

| WP | Gantt | Fechas originales | Tareas | Control de cierre |
|---|---|---|---:|---|
| PRE | Preparatorias transversales | Antes de P1 | 8 | Fuente, API, sandbox y registro |
| WP-01 | OE1.1 | 23–24/11 | 8 | Contrato funcional revisado |
| WP-02 | OE1.2 | 25–27/11 | 8 | Taxonomía + testigos independientes |
| WP-03 | OE2.1 | 27–30/11 | 9 | Siete fichas P/T/R |
| WP-04 | OE2.2 | 01–03/12 | 9 | MRs validadas por tarea/dominio |
| WP-05 | OE3.1 | 30/11–02/12 | 10 | Motor reusable y sandbox verificado |
| WP-06 | OE3.2 | 03–04/12 | 10 | Esfuerzo humano real y calidad |
| WP-07 | OG | 03–05/12 | 12 | Piloto A/B/AB reproducible o bloqueo explícito |
| WP-08 | Cierre | 05–06/12 | 9 | Informe, integridad y sustentación |
| **Total** | | | **83** | |

## Dos tipos de cierre

1. **Técnico:** tests, integración, logs, manifestaciones de seguridad, límites, errores esperados.
2. **Metodológico:** semántica de contratos, validez de MR, clasificación de defectos, presupuestos, muestra, decisiones interpretativas. Requiere trazabilidad y algunas aprobaciones humanas reales.

## Secuencia lógica

PRE → WP-01/03/05 y construcción temprana de temporizador WP-06. WP-02 necesita contratos y generación C2. WP-04 requiere MR candidatas, referencia C0 y sandbox mínimo. WP-07 integra los caminos y requiere gates V0–V4. WP-08 consolida evidencia.

La selección final WP-07-T01 sucede tras la validación MR en C0 y antes de C2; el preflight final WP-07-T02 sucede después del congelamiento y del plan A/B/AB. Ver `docs/12-secuencia-ejecutable.md`. El DAG exacto por tarea está en `planning/tasks.json`; los gates científicos de `docs/04-puertas-de-control.md` tienen prioridad sobre una dependencia de software marcada como completada.

## Calendario de recuperación, no retroactividad

- **30/11:** preflights, auditar P0, contratos, fichas MR, inicio ejecutor/cronómetro.
- **01/12:** censo, C0/C1, primer C2, precondiciones y sandbox.
- **02/12:** congelar C2, validar MRs, integración técnica.
- **03/12:** revisión humana y primera ronda P1, medir esfuerzo.
- **04/12:** segunda ronda P1 si gates permiten; esfuerzo.
- **05/12:** métricas, evidencia, informes.
- **06/12:** reproducción, auditoría y sustentación.

Fechas objetivo, no compromisos de resultados ni autorizaciones para relajar validaciones. Cada paquete que no cumpla se informa como parcial o bloqueado.

## Restricciones del piloto

Objetivo inicial dos tareas, ampliable a cuatro por reglas predefinidas; una generación inicial por tarea y un único modelo confirmado. E=8 por brazo fue ilustrativo: presupuesto definitivo P1 sujeto a factibilidad, costo exacto de MRs y comparabilidad. Cualquier MR que requiere 3 llamadas se cuenta como 3. P1 es descriptivo y no es la muestra confirmatoria.
