# Tesis — Evaluación de pruebas metamórficas en transformaciones tabulares generadas por LLM

**ESTADO: FASE 6 AUDITADA — APTO CON RESERVAS PARA IMPLEMENTACIÓN PREPARATORIA. Experimentos científicos aún no ejecutados.**

Repositorio de especificaciones para ejecutar las ocho actividades del Gantt académico. Su propósito es ayudar a Codex a desarrollar un sistema experimental de Python/pandas sobre tareas elegibles de PrepBench, utilizando programas realmente generados por un LLM, referencias independientes y estrategias A, B, A+B.

## Principio de rigor

- El P0 demuestra controles técnicos, no eficacia sobre LLM.
- El piloto P1 es exploratorio; el estudio P2 confirmatorio no está ejecutado.
- C0 (conformes), C1 (mutantes) y C2 (programas generados por LLM) se reportan por separado.
- Una alerta metamórfica es evidencia de una violación relacional, no por sí sola verdad de defecto.
- No se inventan tareas de PrepBench, revisiones humanas, tiempos ni resultados.
- No se afirma que la aprobación metodológica esté concluida por el simple éxito del CI.

## Cómo empezar a usar este paquete

1. Leer `AGENTS.md`, `docs/00-plan-maestro.md` y `docs/01-protocolo-experimental.md`.
2. Ejecutar `python scripts/validate_plan.py` para verificar integridad estructural de las 83 tareas.
3. Consultar `docs/02-arquitectura.md`, `docs/04-puertas-de-control.md` y el paquete correspondiente en `docs/gantt/`.
4. Trabajar por tarea de `docs/tasks/`, registrando en el PR archivos, pruebas y evidencia.
5. Consultar el **dictamen Fase 6** en `docs/09-auditoria-fase6.md`. Iniciar solo actividades cuyos gates y datos estén habilitados.
6. Al comenzar la implementación preparatoria, consultar `docs/11-prompt-inicial-codex.md` para el primer encargo a Codex.

## Mapa

- `docs/`: protocolo, decisiones, diseño, riesgos, revisión humana y validación Fase 6.
- `docs/gantt/`: ocho paquetes de trabajo con fechas y tareas.
- `docs/tasks/`: una ficha individual por cada tarea PRE/WP (83 en total).
- `planning/tasks.json`: manifiesto estructurado, dependencias y estados iniciales.
- `planning/decision-register.json`: decisiones y condiciones que deben satisfacerse.
- `.github/`: plantillas de PR y comprobación de integridad documental.
- `src/tesis_exp/`: contratos preparatorios y cronómetro prospectivo; no incluye el runner experimental ni ejecuta SUT al importarse.
- `scripts/validate_plan.py`: verifica que documentos y DAG estén íntegros; no ejecuta experimentos.

## Límites del paquete

No contiene una API key, código LLM, datasets descargados, resultados experimentales, ni aprobación humana. El repositorio remoto está publicado en `https://github.com/mrcastilla8/Proyecto-Metodologia` (rama principal `main`, con PR #10 fusionado), pero las rutas de código aún no implementadas siguen siendo **objetivos de implementación**, no pruebas de que existan. La incorporación de `Gantt_Calendarizacion_Semanas_14_15_Graphviz_v3.zip` permanece pendiente al no estar disponible en el workspace local.

## Fuentes de planificación

- `Gantt_Tesis_FISI_Diagrama_de_Gantt.dot` (ocho actividades, semanas 14 y 15).
- `Tesis_FISI_Capitulos_1_2_3_Caratula_Corregida_20261128.pdf`, objetivos y alcance vigente.
- `Etapa4_Protocolo_Experimental_20261126.md` y `Etapa5_Auditoria_Integral_Coherencia_Viabilidad_20261126.md`.
- PrepBench: https://github.com/TsinghuaDatabaseGroup/prepbench
- Gemini API: https://ai.google.dev/gemini-api/docs/models

**Importante:** el protocolo de 26/11 enfatizaba inicialmente OE3 como costo de oráculos exactos. El objetivo vigente del Capítulo 1 exige el mecanismo reutilizable y el esfuerzo de especificar, revisar y mantener **relaciones**. Se medirán ambas clases de esfuerzo sin mezclarlas.

## Entorno reproducible de desarrollo

La CI usa Python 3.13 y las dependencias de desarrollo fijadas en `requirements-dev.txt`. El entorno Windows observado fue Python 3.13.7, pandas 2.3.3 y Docker Engine 29.9.3. Python 3.13 es la misma versión principal de CI; el parche local puede diferir del runner hospedado. pandas y Docker se usan en tareas de entorno/SUT, pero no son dependencias del CI de contratos. El CI no descarga PrepBench, no usa secretos de API y no ejecuta SUT generados por LLM.

## Documentación auditada adicional

- [Contexto operativo de Google Cloud y Gemini](docs/contexto-google-cloud-gemini.md): proyecto, plataforma Agent Platform, Spend Cap, transporte HTTP 417/200 y estado de `PRE-04`.
- [Aprobaciones humanas PRE-03 y PRE-04 (DEC-01)](docs/evidencias/aprobaciones-pre03-pre04.md): registro explícito del investigador responsable para el cierre del paquete `PRE`.
- `docs/12-secuencia-ejecutable.md`: orden por etapas y ruptura de dependencias temporales imposibles.
- `docs/13-politica-seleccion-presupuesto.md`: muestreo, criterios, fuentes de entradas y presupuestos reales.
- `docs/14-seguridad-y-revisiones.md`: entorno no confiable, aprobación semántica y esfuerzo prospectivo.
- `docs/15-simulacion-ejecucion.md`: escenarios de escritorio y límites del dictamen.
- `docs/09-auditoria-fase6.md`: hallazgos, correcciones y reservas pendientes.
