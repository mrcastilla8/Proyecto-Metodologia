# Situación de P0 y migración

El prototipo P0 verificado anteriormente usa un caso real de PrepBench (case_001) pero SUT de control C0/C1 construidos deliberadamente, NO generaciones auténticas LLM. En una corrida previa se reportaron 14 pruebas pytest aprobadas y una comparación A/B/AB con E=4 ilustrativo. Esta documentación no afirma que se haya vuelto a ejecutar el ZIP durante Fase 5.

Antes de importar código: verificar hash del ZIP origen, contenido completo, licencias, que la copia de datos coincide byte a byte con repositorio PrepBench congelado y que las MRs que satisfacen C0 no se reutilizan sin revisión semántica. Recuperar comparadores independientes, logging y pruebas; no importar inferencias científicas del ejemplo.

Riesgo conocido: en case_001 la salida GT coincide semánticamente en magnitudes con agregación independiente, pero puede no cumplir la condición textual de orden. Se requiere acta WP-01-T07.
