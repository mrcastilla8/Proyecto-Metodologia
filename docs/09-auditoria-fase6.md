# Informe final — Fase 6: auditoría integral de ejecutabilidad

**Fecha de auditoría:** 30 de noviembre de 2026. **Base:** ZIP Fase 5 conservado sin modificación; revisión producida por separado. **Dictamen:** `APTO_CON_RESERVAS` para implementación preparatoria controlada; **NO APTO para ejecutar todavía P1** sin completar preflights y aprobaciones metodológicas.

## Alcance realmente auditado

- Se extrajo y contrastó ZIP original Fase 5: 126 archivos, 111 Markdown, 83 fichas de tarea (8 PRE y 75 WP), nueve grupos PRE/WP.
- Se leyó la planificación, objetivos vigentes del Capítulo 1, protocolo experimental, código del validador y dependencias estructuradas.
- Se comprobó la secuencia censo → contrato → MR sobre C0 → selección → generación C2 → congelamiento → verdad independiente → plan A/B/A+B → preflight final → ejecución → informe **como simulación lógica**, no ejecución de PrepBench/Gemini/Docker.
- Se editaron dependencias y fichas manteniendo todos los IDs; se agregaron instrucciones operativas, controles de seguridad y tests negativos del validador.
- No se usaron claves API, ni se descargaron datasets, ni se generaron programas C2, ni se aprobaron MRs científicamente, ni se publicó GitHub remoto.

## Hallazgos y acciones correctivas

| ID | Gravedad original | Hallazgo en Fase 5 | Acción aplicada en Fase 6 | Estado |
|---|---|---|---|---|
| F6-01 | Crítica | WP-07-T01 esperaba adaptación/C2 y MR aprobadas antes de poder censar casos | PRE-03 crea inventario inicial; WP-01 y WP-04 validan candidatos; WP-07-T01 selecciona después de referencias y MRs C0 pero antes de C2 | CORREGIDO |
| F6-02 | Crítica | WP-07-T02 exigía V0–V4 antes de generar o congelar C2 y de construir plan | Se trasladó al punto final de autorización después de WP-07-T03/T04/T05/T06 | CORREGIDO |
| F6-03 | Alta | Generador LLM de WP-02-T05 dependía de construir mutantes C1 | Se desacopló cliente API de C1; C2 real ocurre solo tras selección WP-07-T01 | CORREGIDO |
| F6-04 | Alta | Adjudicador WP-02-T07 dependía de C2 real, impidiendo construirlo por adelantado | Se separó herramienta de revisión con fixtures de adjudicación C2 real WP-07-T05 | CORREGIDO |
| F6-05 | Alta | Validación en C0 no dependía de generadores de variantes ni de C0 construido | Se corrigieron dependencias WP-04-T02/T03/T04 y pruebas MR | CORREGIDO |
| F6-06 | Alta | Sensibilidad instrumental C1 no dependía de mutantes ni motor integrado | WP-04-T06 depende de controles C1, validación C0 y motor | CORREGIDO |
| F6-07 | Crítica | MR-02 y comparadores trataban presupuesto sin regla suficiente | Se fijó contabilidad por intentos, costo real c(MR), ausencia de cache compartida, sin rellenos y manejo INCOMPARABLE; véase documento 13 | CORREGIDO EN ESPECIFICACIÓN |
| F6-08 | Crítica | Selección A/B/AB podía sesgarse al usar casos o MRs elegidos mirando el comportamiento C2 | Regla previa basada en contratos/C0, banco común de candidatos y cola de reservas fijada antes de resultados | CORREGIDO EN ESPECIFICACIÓN |
| F6-09 | Alta | Ronda 2 y métricas no compartían dependencia y estado condicional explícito | WP-07-T09 espera decisión/ejecución WP-07-T08; sin ronda se reporta no realizada | CORREGIDO |
| F6-10 | Alta | Cronometría PRE-08 y WP-06-T02 duplicaban responsabilidades y WP-06-T03 no dependía del temporizador | PRE-08 versión mínima, WP-06 expansión, eventos prospectivos y fuentes humano/agente/CPU separadas | CORREGIDO EN ESPECIFICACIÓN |
| F6-11 | Alta | 83 fichas tenían pasos de plantilla genéricos, insuficientes para delegación autónoma | Se añadió contrato individual trazable, entradas, salidas, pruebas y bloqueos, además de documentos operativos 12–15 | MEJORADO; requiere implementación/auditoría por PR |
| F6-12 | Alta | Validador solo contaba tareas y comprobaba DAG; no detectaba enlaces, incoherencia ficha/JSON, orden científico ni alteración de hashes | Nuevo validador y suite de regresión con corrupción deliberada | CORREGIDO |
| F6-13 | Media | El ZIP P0 histórico no está en un checkout limpio | PRE-01 trata el artefacto histórico como opcional; ausencia bloquea solo su reejecución, no el nuevo sistema | CORREGIDO |
| F6-14 | Alta | Existe un único revisor humano; aprobación de agente podría confundirse con validez independiente | Reglas de actas humanas, evidencia de contrato/MR/defecto y separación de PR técnico | CORREGIDO EN POLÍTICA; requiere participación real |
| F6-15 | Alta | C0/C1/C2, errores técnicos y denominadores podían confundirse al interpretar sensibilidad | Reforzada clasificación, faltantes, NO_ESTIMABLE y conclusiones limitadas | CORREGIDO EN ESPECIFICACIÓN |
| F6-16 | Alta | Plan de 26 niveles de dependencias lógicas hasta cierre dentro de pocos días, riesgo alto de calendario | Se preservan fechas Gantt, actividades paralelizables y estado real; no se promete cumplir todo antes del 6/12 | RIESGO RESIDUAL |
| F6-17 | Media | Nombre del modelo propuesto podría tratarse como autorización de cuota o acceso confirmado | Modelo queda condicionado a API real, costo y respuesta `model_resolved`; sin cambios automáticos de modelo ni pago | CONDICIONADO A PREFLIGHT |
| F6-18 | Alta | Publicar repositorio público sin comprobar redistribución y secretos | Reglas PRE-03 y documento 14: no distribuir material restringido ni secretos; el remoto no se creó | CONDICIONADO A LICENCIA |

## Pruebas de auditoría

- Validador estructural y semántico estático: `python scripts/validate_plan.py`.
- Pruebas negativas del validador: `python -m unittest discover -s tests/planning -v`.
- Recorrido topológico: `python scripts/orden_tareas.py` (lista tareas sin ejecutarlas).
- SHA-256 de todos los archivos distribuidos: `SHA256SUMS.txt`, verificado tras el empaquetado.
- Escenarios de escritorio documentados: `docs/15-simulacion-ejecucion.md`.

Estas pruebas certifican **coherencia estática de instrucciones**, no aislamiento Docker en el equipo del usuario, ni modelos accesibles, ni corrección científica de MR, ni resultados de experimentación.

## Puertas científicas no satisfechas por esta auditoría

| Requisito | Situación real | Evidencia necesaria para habilitar siguiente fase |
|---|---|---|
| API generadora | Acceso real aún NO VERIFICADO | PRE-04 con modelo exacto, cuota y consulta real |
| PrepBench | Compromiso de usar clarified, selección aún NO HECHA | PRE-03 commit/ licencias/ censo; WP-07-T01 selección |
| C2 LLM | No generados en este paquete | WP-07-T03/T04, hashes y adaptación |
| C0 y MRs | No validados experimentalmente por tarea | V1/V2, casos testigo y acta humana |
| Seguridad real | Sandbox solo diseñado | PRE-02, PRE-07, WP-05-T04/T10 en Windows |
| Comparación | Ningún piloto P1 ejecutado | V0/V1/V2/V4, plan WP-07-T06 y preflight final WP-07-T02 |
| OE3 | Ninguna medición humana nueva | sesiones reales con PRE-08/WP-06 y aceptaciones trazables |
| Afirmación «cuatro tareas piloto» | Evidencia externa pendiente | cuatro ID con corridas, o propuesta de corrección académica |
| Evaluación confirmatoria | No realizada | diseño P2 congelado después de P1, muestra independiente |

## Dictamen y alcance de autorización

**APTO CON RESERVAS** para entregar a Codex la **implementación preparatoria**, crear módulos confiables con fixtures, configurar Docker, construir censo, implementar CLI/motor y abrir PR con revisión. **No se autoriza** a registrar como completos los gates humanos, a generar C2 sin preflight de API y selección, a ejecutar A/B/A+B sin el preflight final, a pagar servicios sin autorización ni a afirmar resultados empíricos ausentes.

El riesgo crítico restante es el **tiempo**: el Gantt termina el 6/12 y comprende revisiones semánticas reales. Si los gates no se completan a tiempo, los entregables se informarán `PARCIAL` o `BLOQUEADO`, conservando evidencia y sin retroactividad.
