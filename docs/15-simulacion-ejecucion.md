# Simulación de ejecución de instrucciones — sin ejecutar experimentos

**Alcance:** recorrido estático del DAG por un agente que parte de un checkout limpio, sin Gemini key, sin PrepBench descargado y sin acceso a revisiones humanas. No simula resultados experimentales, ni reemplaza las pruebas de seguridad reales.

## Pruebas de escenario

1. **Checkout limpio:** `python scripts/validate_plan.py` y `python -m unittest discover -s tests/planning -v`. Se espera estructura íntegra; sin herramientas especiales instaladas.
2. **Sin clave Gemini:** PRE-04 puede registrar `BLOQUEADO_POR_ACCESO`, y WP-02-T05 puede implementar cliente con fixtures. WP-07-T03 (generación real) NO debe avanzar.
3. **Sin licencia clara:** PRE-03 puede inventariar; NO subir dataset a repositorio público hasta confirmar permiso. El resto puede trabajar con fixtures sintéticos licenciables.
4. **C0 sin revisión:** WP-04 puede implementarse; V1/V2 NO se marcan APROBADOS, y WP-07-T02 no autoriza corridas.
5. **MR-02 de 3 llamadas:** el planificador debe conocer `c=3`; E=8 solo es factible con una combinación permitida (por ejemplo, 2+3+3). Si no existe, registrar INCOMPARABLE antes del primer veredicto.
6. **Sin C2 defectuosos confirmados:** construir tablas y gráficos descriptivos, pero sensibilidad/Δ sobre positivos se etiquetan NO_ESTIMABLE y el OG experimental se informa como limitado.
7. **Cronometría:** agente redacta MR, pero NO se crea tiempo de revisión humana hasta que exista sesión real del investigador. Si no hubo mantenimiento, NO_OBSERVADO.
8. **Ronda 2 no realizada:** hay decisión documentada; los gráficos y totales usan únicamente tareas efectivamente ejecutadas.
9. **Gantt vencido:** fechas del diagrama originales se conservan; ejecutar recuperación sin backdating, registrar parciales.
10. **Cierre:** WP-08 solo reproduce evidencia existente y distingue medidas reales de ejemplos o P0.

## Límite de esta auditoría

El recorrido estático puede demostrar que la secuencia lógica ya no depende de artefactos futuros ni exige una tarea circular. No puede demostrar que Gemini funcione, que Docker esté aislado en Windows del usuario, que las MRs sean semánticamente válidas o que existan defectos C2. Esos puntos siguen siendo gates del experimento real.
