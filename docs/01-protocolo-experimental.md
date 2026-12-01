# Protocolo experimental operativo

**Fuente:** Capítulo 1 integrado 28/11 y protocolo Etapa 4 (26/11), con corrección de prioridad del OE3. Este documento gobierna implementación, no afirma resultados.

## Población y elegibilidad

Marco muestral inicial: PrepBench `clarified`, identificado por commit. Unidad de muestreo: tarea. Unidad primaria de evaluación: tarea–SUT generado y congelado; múltiples entradas, MRs y SUT de una tarea son observaciones dependientes.

Primer filtro: especificación suficiente, entradas públicas reproducibles, código reejecutable ante sustitución de tablas sin editar algoritmo, referencia independiente admisible, ausencia de efectos no controlables, condiciones de uso compatibles. Segundo filtro: al menos una MR aplicable en dominio validado. Reportar todos los denominadores (examinadas, filtro1, filtro2, exclusiones).

## Generación C2

Generador accede solo a query y tablas autorizadas; nunca GT, variantes metamórficas ni mutantes. Registrar prompt exacto, respuesta íntegra, id del modelo devuelto por API, fecha UTC, parámetros, tokens, errores e intentos planeados. Preferir workspace con rutas de archivo; cualquier adaptación guarda original/diff y prueba de equivalencia. Congelar SHA-256 antes de seleccionar entradas experimentales.

## Verdad independiente y estados

C0: implementación conforme en dominio comprobado; C1: mutantes no equivalentes con testigo; C2: código generado por LLM, correcto/defectuoso/indeterminado según adjudicación. Un defecto silencioso requiere ejecución sin excepción, salida admisible y discrepancia funcional independently justified (especificación/referencia/testigo). Errores sintaxis, ejecución, esquema, anomalía de orden permitida y NA se registran aparte.

La etiqueta de verdad no se decide por fallo de MR. Presentar al revisor evidencia sin decir qué brazo originó alerta cuando sea factible. Solo un revisor humano: declarar limitación.

## Relaciones metamórficas

Por cada tarea-MR, validar P(x) y P(T(x)), adecuación de T al contrato y R sobre salidas de C0. Revisión de nulos, tipos, orden, duplicados, joins, floats. Validar casos positivos, fronteras y contraejemplos. `NO_APLICABLE` y `ERROR_TECNICO` no cuentan como violación ni TN. MRs aceptadas solo dentro de dominio y versión.

MR-01 orden; MR-02 partición aditiva; MR-03 filas ajenas a filtro; MR-04 escalado; MR-05 categorías; MR-06 multiplicidad; MR-07 columnas irrelevantes.

## A, B, A+B

A usa entradas con oráculos exactos; B usa MRs validadas; A+B mezcla ambos. Mismo SUT congelado, entorno, límite, presupuesto real E y proceso de selección anterior a observar veredictos. E es el número de invocaciones SUT **realizadas o intentadas**, con semántica de reintentos/caché predefinida. No todas las MRs cuestan dos invocaciones: MR-02 puede requerir 3; el planificador declara el costo efectivo. Para comparabilidad principal no reutilizar caché entre brazos. Si no hay suficientes ensayos válidos, marcar INCOMPARABLE y reportar cobertura, no imputar.

A+B bajo E fijo sustituye parte de A; no confundir con A+B incremental con más costo. Reportar cómputo, sesiones humanas y cuota API por separado.

## Medidas

- D_s(tarea–SUT) = 1 si el brazo revela una discrepancia semántica confirmada de ese SUT; si no, 0 en unidades elegibles completas.
- Sensibilidad_s = detectados_s / positivos confirmados evaluables, solo C2 para objeto principal.
- Diferencia pareada descriptiva principal: media(D_AB-D_A) en mismas unidades positivas confirmadas; B-A secundaria.
- FPR en SUT conformes dentro del dominio y con ensayos completos; denominadores indicados. No equiparar NO_APLICABLE a TN.
- Aplicabilidad y cobertura por tarea, MR y tipo de operación; esfuerzo P/T/R y tiempo de oráculos exactos registrados separadamente.
- C1 es validación instrumental, nunca se mezcla con C2 como eficacia sobre LLM.

## P1 y P2

P0 sintético/controles sirve para pruebas del arnés. P1 sobre tareas PrepBench y C2 reales comprueba factibilidad; inicialmente dos tareas, objetivo máximo cuatro si gates superados; E ilustrativo 8, ajustable con justificación anterior a ejecución. No declarar potencia/efecto poblacional con P1.

P2 posterior a P1: congelar muestra estratificada, criterio de precisión, mínimo efecto relevante, tamaño n, E, selección, tolerancias, MRs, semillas y análisis por conglomerados tarea. Separar totalmente los datos confirmatorios del desarrollo y piloto; si n insuficiente, admitir no estimabilidad.

## Reglas operativas auditadas

La secuencia para seleccionar casos, generar SUT y autorizar comparación se especifica en `docs/12-secuencia-ejecutable.md`. El presupuesto por brazo y el banco común de entradas están en `docs/13-politica-seleccion-presupuesto.md`. `WP-07-T02` verifica V0/V1/V2/V4 **después** de congelar programas y preasignar pruebas, no antes. El piloto con cero C2 defectuosos confirmados produce sensibilidad NO_ESTIMABLE, no 0 %.
