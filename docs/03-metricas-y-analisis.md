# Métricas, denominadores, sesgos y análisis

## Fuentes y unidades

Un SUT congelado y su tarea constituye la unidad pareada; múltiples casos/MRs no son observaciones independientes. Con múltiples SUT de una tarea, inferencia agrupada por tarea. C0, C1 y C2 no se combinan para inferencia principal.

## Métricas obligatorias

| Métrica | Numerador | Denominador / restricciones |
|---|---|---|
| Elegibilidad técnica | Tareas que pasan filtro 1 | Total tareas inspeccionadas |
| Cobertura metamórfica | Elegibles con >=1 MR aceptada | Elegibles filtro 1 |
| Aplicabilidad MR | Ensayos con P válida | Todos ensayos candidatos MR auditados, por tarea/MR |
| Sensibilidad C2 por brazo | C2 defectuosos confirmados detectados | C2 positivos confirmados con comparación completa |
| Falsas alarmas | Conformes en dominio con alarma adjudicada falsa | Conformes en dominio evaluables y completamente probados |
| Detección adicional | C2 con D_B=1 y D_A=0 | Positivos C2 evaluables; reportar conteo y porcentaje |
| Delta principal | Promedio(D_AB - D_A) | Mismos C2 defectuosos confirmados pareados |
| Costo real | Llamadas SUT / segundos / tokens / RAM | Desagregar por brazo y fuente |
| Esfuerzo MR | Minutos activos por formular/revisar/validar/adaptar/mantener | Personas, tareas, MR aceptadas, modalidad IA |
| Esfuerzo oráculos | Minutos para exactas adicionales por lote k | Oráculos aceptados y tamaño del lote |

### Reglas

- Si el denominador es cero: `NO_ESTIMABLE`, incluir causa. Nunca convertir en `0`.
- `NO_APLICABLE`/`ERROR_TECNICO`/`INDETERMINADO` fuera de confusion matrix salvo regla explícita apropiada.
- Alertas C0 requieren investigar validez MR; no elevar automáticamente FPR sobre referencia dudosa.
- Sensibilidad sobre C2 solo para defectos independientemente confirmados. No sesgar análisis eliminando programas conformes del reporte de flujo.
- Reportar estimación + denominador + categoría + alcance. C1 separado como test de sensibilidad del arnés.
- A+B de igual E mide reasignación, no adición gratuita; costo total humano/computacional por separado.
- P1 descriptivo, sin afirmar superioridad significativa; el confirmatorio preespecificará análisis de delta y remuestreo por conglomerado tarea.

## Indicadores OE3

Para el objetivo vigente priorizar: tiempo activo de autoría, revisión y mantenimiento de relaciones; tasa de aceptación; tiempo de adaptación por nueva tarea; cantidad de variantes verificadas sin GT específico. Medir por separado tiempo incremental de construir/revisar oráculos exactos y calidad final. Etiquetar esfuerzo humano/agent/computación, no estimar persona por logs del agente.
