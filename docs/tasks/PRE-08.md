# PRE-08 — Habilitar cronometraje desde el inicio

- **Paquete:** PRE — Preparación transversal
- **Objetivo del Gantt:** PRE
- **Ventana original:** Preparatorias; sin fecha académica propia
- **Estado inicial:** `PENDIENTE` (no iniciar sin dependencias)
- **Dependencias:** Ninguna
- **Ruta objetivo de código/documentación:** `src/tesis_exp/effort/timer.py` (puede no existir aún)

## Qué implementar

Implementar primero un cronómetro mínimo verificable con eventos persistentes inicio/pausa/reanudación/fin. WP-06-T02 amplía pruebas y ergonomía; no dupliques ni reemplaces el historial de PRE-08. Antes de la primera revisión humana, asegurar captura prospectiva.

## Cómo proceder

1. Leer el contrato y protocolo en `docs/01-protocolo-experimental.md`, la arquitectura en `docs/02-arquitectura.md` y las puertas en `docs/04-puertas-de-control.md`.
2. Revisar la fuente pertinente y la evidencia disponible; distinguir hechos del benchmark y los controles sintéticos de hipótesis.
3. Implementar **solo** el alcance descrito, con interfaz y esquema versionados y sin quebrar dependencias del resto del sistema. Cuando el archivo de destino aún no existe, crearlo de manera coherente con la arquitectura.
4. Construir pruebas automáticas positivas y negativas para el comportamiento descrito; verificar fallos, nulos y casos frontera relevantes. No confundir tests del arnés con resultados científicos.
5. Registrar los comandos ejecutados, su salida real, hashes/identificadores y limitaciones en una ficha de evidencia basada en `docs/templates/evidencia-tarea.md`.
6. Crear commit en español y PR enlazando PRE-08. No hacer merge automático ni marcar completa una decisión humana pendiente.

## Entregable verificable

Primer registro de tiempo y prueba de suma neta.

## Criterio de aceptación específico

Primer evento real rastreable; simulaciones de prueba inequívocamente SINTETICAS. Nunca reconstruir retroactivamente tiempos humanos.

## Revisión humana

No requiere aprobación humana específica para cerrar código, pero puede afectar gates científicos posteriores.

## Riesgos / reglas de bloqueo

Detenerse si faltan entrada oficial, referencias independientemente verificables, seguridad, presupuesto, precondiciones o aprobación semántica aplicable. Reportar `BLOQUEADO` con causa y recomendación, **sin inventar resultados ni sustituirlos por datos sintéticos**.

## Estado de evidencias (inicial)

- Implementación: NO_REALIZADA
- Pruebas: NO_EJECUTADAS
- Evidencia técnica: NO_DISPONIBLE
- Revisión metodológica: NO_APLICA_A_LA_TAREA

## Contrato de verificación — auditoría Fase 6

- **Entradas requeridas:** Referencias maestras y especificación del paquete. Las referencias obligatorias deben existir y estar verificadas antes de la ejecución real.
- **Salida prevista:** `src/tesis_exp/effort/timer.py`; entregar además evidencia con identidad de tarea y ejecución real.
- **Aceptación comprobable:** Primer evento real rastreable; simulaciones de prueba inequívocamente SINTETICAS. Nunca reconstruir retroactivamente tiempos humanos.
- **Prueba positiva:** construir un control conforme que satisfaga el criterio de aceptación y guardar la salida y su veredicto.
- **Prueba negativa:** construir un control que incumpla el criterio y comprobar que el proceso lo rechaza o lo marca correctamente. Si la tarea es una revisión humana, reemplazar el control automático por revisión real y no presentar una simulación como aprobación.
- **Evidencia:** ID de PR/commit si existe, comando, resultado, archivos y hashes, limitaciones, estado y enlace interno a acta humana si corresponde.
- **Regla del bloqueador:** si una dependencia o gate científico no está satisfecho, entregar informe de BLOQUEADO; no forzar un resultado positivo ni sustituir datos C2 por C1.
