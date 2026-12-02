# PRE-04 — Verificar Gemini API y modelo

- **Paquete:** PRE — Preparación transversal
- **Objetivo del Gantt:** PRE
- **Ventana original:** Preparatorias; sin fecha académica propia
- **Estado inicial:** `PENDIENTE` (no iniciar sin dependencias)
- **Dependencias:** Ninguna
- **Ruta objetivo de código/documentación:** `docs/evidencias/preflight-modelo.md` (puede no existir aún)

## Qué implementar

Realizar una sola llamada mínima mediante variable de entorno GEMINI_API_KEY: listar o consultar modelo disponible, registrar ID exacto, cuota, parámetros y errores sin guardar secretos. No facturar ni cambiar modelo sin autorización.

> **Nota de ejecución técnica (2026-12-02):** El acceso real de `PRE-04` se verificó mediante autenticación OAuth local de Google Cloud CLI sobre Gemini Enterprise Agent Platform (`aiplatform.googleapis.com`), sin utilizar la API key originalmente prevista para Google AI Studio. Los criterios de aceptación originales se conservan íntegros y la revisión humana sigue `PENDIENTE` (ver [contexto-google-cloud-gemini.md](../contexto-google-cloud-gemini.md) y [preflight-modelo.md](../evidencias/preflight-modelo.md)).

## Cómo proceder

1. Leer el contrato y protocolo en `docs/01-protocolo-experimental.md`, la arquitectura en `docs/02-arquitectura.md` y las puertas en `docs/04-puertas-de-control.md`.
2. Revisar la fuente pertinente y la evidencia disponible; distinguir hechos del benchmark y los controles sintéticos de hipótesis.
3. Implementar **solo** el alcance descrito, con interfaz y esquema versionados y sin quebrar dependencias del resto del sistema. Cuando el archivo de destino aún no existe, crearlo de manera coherente con la arquitectura.
4. Construir pruebas automáticas positivas y negativas para el comportamiento descrito; verificar fallos, nulos y casos frontera relevantes. No confundir tests del arnés con resultados científicos.
5. Registrar los comandos ejecutados, su salida real, hashes/identificadores y limitaciones en una ficha de evidencia basada en `docs/templates/evidencia-tarea.md`.
6. Crear commit en español y PR enlazando PRE-04. No hacer merge automático ni marcar completa una decisión humana pendiente.

## Entregable verificable

Informe de preflight del proveedor, costo proyectado y versión fijable.

## Criterio de aceptación específico

La API responde o registra bloqueo; no se declara acceso validado sin llamada exitosa.

## Revisión humana

Obligatoria: el investigador debe revisar la evidencia y registrar aprobación/restricción/rechazo real; Codex no puede autocertificarla.

## Riesgos / reglas de bloqueo

Detenerse si faltan entrada oficial, referencias independientemente verificables, seguridad, presupuesto, precondiciones o aprobación semántica aplicable. Reportar `BLOQUEADO` con causa y recomendación, **sin inventar resultados ni sustituirlos por datos sintéticos**.

## Estado de evidencias (inicial)

- Implementación: NO_REALIZADA
- Pruebas: NO_EJECUTADAS
- Evidencia técnica: NO_DISPONIBLE
- Revisión metodológica: PENDIENTE

## Contrato de verificación — auditoría Fase 6

- **Entradas requeridas:** Referencias maestras y especificación del paquete. Las referencias obligatorias deben existir y estar verificadas antes de la ejecución real.
- **Salida prevista:** `docs/evidencias/preflight-modelo.md`; entregar además evidencia con identidad de tarea y ejecución real.
- **Aceptación comprobable:** La API responde o registra bloqueo; no se declara acceso validado sin llamada exitosa.
- **Prueba positiva:** construir un control conforme que satisfaga el criterio de aceptación y guardar la salida y su veredicto.
- **Prueba negativa:** construir un control que incumpla el criterio y comprobar que el proceso lo rechaza o lo marca correctamente. Si la tarea es una revisión humana, reemplazar el control automático por revisión real y no presentar una simulación como aprobación.
- **Evidencia:** ID de PR/commit si existe, comando, resultado, archivos y hashes, limitaciones, estado y enlace interno a acta humana si corresponde.
- **Regla del bloqueador:** si una dependencia o gate científico no está satisfecho, entregar informe de BLOQUEADO; no forzar un resultado positivo ni sustituir datos C2 por C1.
