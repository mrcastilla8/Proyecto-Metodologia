# Seguridad, evidencia humana y cambios controlados

## Doble frontera de seguridad

1. **Generación:** el proceso API recibe solo query y entradas autorizadas de PrepBench. Credenciales en variable local, nunca en prompt, log, fixture, Git o contenedor SUT. Registrar identificador exacto del modelo devuelto (no confiar en alias solicitado). Los errores de cuota no autorizan cambiar de modelo.
2. **Ejecución:** código SUT generado por LLM es NO CONFIABLE. Se ejecuta exclusivamente en sandbox Docker local sin red, sin secretos, sin GT, sin socket Docker, no-root, sin privilegios, filesystem restringido y límites de CPU/memoria/PID/tiempo. Un contenedor no ofrece aislamiento absoluto; si no puede verificarse, bloquear pruebas SUT.
3. **CI público:** exclusivamente pruebas de arnés confiable, fixtures estáticos y validación documental. Sin credenciales API, sin generación C2 y sin ejecutar archivos arbitrarios bajo `experiments/*/sut`. Evitar `pull_request_target` con checkout de PR no confiable o privilegios.
4. **Publicación:** revisar licencia de cada artefacto benchmark/LLM, secretos, identificadores, rutas personales y datos antes de GitHub público. Distinguir registros reproducibles de distribución de datos ajenos.

## Aprobación humana no delegable

Se exige intervención real del investigador para: interpretación de TaskSpec, aceptación/restricción de MR por tarea, adjudicación de defecto semántico, autorización del plan final de comparación, análisis de evidencia final y decisiones de cambios de protocolo. Codex prepara el acta con evidencia pero **no firma ni simula aprobación**.

En una revisión se debe registrar `artifact_id`, `version/hash`, `reviewer_id`, `reviewed_at`, `decision=APROBADO|RESTRINGIDO|RECHAZADO`, `reason` y testigos revisados. Si solo participa una persona, no se presenta acuerdo interevaluador. La aprobación técnica de un PR no equivale a aprobación semántica.

## Auditoría del esfuerzo OE3

`PRE-08` instrumenta captura desde antes de la primera revisión; `WP-06-T02` extiende pruebas/ergonomía sin crear un segundo cronómetro con historial incompatible. La unidad humana es sesión con inicio/pausa/reanudación/fin reales; la duración activa se deriva de eventos no del tiempo de Codex o del sistema. La modalidad de asistencia se declara siempre. Si mantenimiento no ocurrió, `NO_OBSERVADO`.

## Política de cambio de protocolo

- Antes de la ejecución: las propuestas metodológicas requieren decisión registrada y versión nueva, sin borrar histórica.
- Después del primer veredicto C2: no cambiar selección, presupuesto, P/T/R, tolerancias, modelo o elegibilidad por conveniencia. Un error de diseño hallado después debe producir reporte de desviación y, si se reejecuta bajo protocolo corregido, estudio separado.
- Una corrida técnica fallida no se «repara» borrando logs. Se conserva la causa y se registra cualquier nueva corrida bajo otra identidad.
- El objetivo general puede arrojar resultado negativo, nulo o no estimable; cualquier desenlace se documenta con sus límites.
