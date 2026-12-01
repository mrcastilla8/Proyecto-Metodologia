# Revisión humana — guía operativa

El investigador es el **único revisor humano confirmado**. Codex puede preparar los materiales, no atribuirse su identidad ni fabricar revisiones.

## Revisión de TaskSpec

Leer query original, tablas, output esperado, caso frontera, supuestos, política de orden/nulos y discrepancias oficiales. Registrar APROBADO, RESTRINGIDO o RECHAZADO con motivo, fecha, versión y evidencia vista.

## Revisión de MR

Leer el contrato de tarea y ficha P/T/R, dos casos positivos, al menos un contraejemplo plausible, validación en C0, y decidir si aplica a esa tarea y dominio. Congelar versión antes de P1; cambios posteriores necesitan reevaluación.

## Revisión de defecto

Usar especificación, input, output del SUT, referencia independiente y diferencia. Preferir no mostrar el brazo que alertó. Etiquetar CONFIRMADO, INDETERMINADO o DESCARTADO, manteniendo testigo trazable.

## Cronometraje

Arrancar sesión antes de trabajo real, pausar cuando no hay revisión activa, registrar asistencia de agente y resultado de calidad. Tiempo del agente o CPU no es tiempo humano. Si mantenimiento no ocurre, `NO_OBSERVADO`.

## Aprobaciones y merges

Codex solo abre PR; el investigador revisa y hace merge. Aprobar un PR técnico no equivale a aceptar un defecto o MR metodológicamente sin acta explícita.
