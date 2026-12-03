# Registro de aprobaciones humanas — PRE-03 y PRE-04 (`DEC-01`)

Este documento registra las decisiones metodológicas explícitas emitidas por el investigador responsable para el cierre de `PRE-03` y `PRE-04` (y la formalización de `DEC-01`). No representa una reunión presencial, firma manuscrita ni tiempo humano retrospectivo; su fuente directa es la declaración explícita del investigador en el encargo de cierre definitivo del paquete `PRE`.

## 1. `PRE-03` — Fuente oficial PrepBench

- **Identificador PRE:** `PRE-03`
- **Decisión:** `APROBADO`
- **Revisor:** `mrcastilla8` (investigador responsable)
- **Fecha y hora UTC del registro:** `2026-12-03T01:09:17Z`
- **Fuente de la decisión:** declaración explícita del investigador responsable en el encargo `CIERRE DEFINITIVO DEL PAQUETE PRE — TESIS`.
- **Artefactos aprobados y SHA-256:**
  - `datasets/manifests/prepbench.json` — `e05e347e7091a4390bd3e2c4da2763948fabc4e6d74fe98b8ba9570bbe3675d7`
  - `docs/evidencias/prepbench-procedencia-y-licencias.md` — `6d421097c767021adfc93a006780df894809160b9f02d0a3536f7c41f9d3a92c`
- **Configuración aceptada:**
  - Repositorio oficial: `https://github.com/TsinghuaDatabaseGroup/prepbench`
  - Commit congelado: `993a3139da932e144d588f7b775d092827fc89c8`
  - Versión documentada: `v0.1.0`
  - Modo experimental inicial: `clarified`
  - Inventario técnico verificado: `306` casos y `829` tablas de entrada (`errors=0`)
- **Justificación y restricciones concretas:**
  - Se aprueba utilizar PrepBench como benchmark fuente bajo la versión, commit, modo `clarified` y políticas de aislamiento registradas.
  - No redistribuir públicamente archivos CSV, GT ni soluciones de referencia sin verificar los términos de licencia correspondientes (`allow_public_csv_or_gt_redistribution: false`).
  - Mantener el GT y las referencias fuera del workspace del generador y del sandbox del SUT (separación en 4 espacios).
  - **Alcance estricto:** esta aprobación **no** declara que los 306 casos sean científicamente elegibles ni aprueba todavía la muestra piloto (`WP-07-T01` y los paquetes `WP` correspondientes resolverán la elegibilidad y selección de tareas).
- **Referencias técnicas:**
  - [PRE-03.md](PRE-03.md)
  - [prepbench-procedencia-y-licencias.md](prepbench-procedencia-y-licencias.md)
  - [PRE-03 (ficha de tarea)](../tasks/PRE-03.md)

## 2. `PRE-04` y `DEC-01` — Proveedor Google Cloud y modelo Gemini 3.8 Flash

- **Identificador PRE / Decisión:** `PRE-04` / `DEC-01`
- **Decisión:** `APROBADO`
- **Revisor:** `mrcastilla8` (investigador responsable)
- **Fecha y hora UTC del registro:** `2026-12-03T01:09:17Z`
- **Fuente de la decisión:** declaración explícita del investigador responsable en el encargo `CIERRE DEFINITIVO DEL PAQUETE PRE — TESIS`.
- **Artefactos aprobados y SHA-256:**
  - `docs/evidencias/preflight-modelo.md` — `738fcbd489d6c766f599de00cfb0e96e6a7eda690d4b1c2e6fedf0d73fda1d25`
  - `docs/contexto-google-cloud-gemini.md` — `a18cd00fd243e4a6613896e39ab7bf2c5bad8df4c138a56f5e45f8d8c05c8551`
- **Configuración aceptada:**
  - Proveedor y plataforma: Google Cloud — Gemini Enterprise Agent Platform (`aiplatform.googleapis.com`)
  - Proyecto: `gen-lang-client-0412898182`
  - Modelo: `gemini-3.8-flash`
  - Región: `global`
  - Autenticación: OAuth local mediante Google Cloud CLI
  - Evidencia técnica previa: HTTP 200, respuesta `"OK"`, `modelVersion: "gemini-3.8-flash"` confirmado el `2026-12-02`
  - Spend Cap existente: `USD 1` mensual (`tesis-gemini-agent-platform-usd1`) sobre el proyecto y servicio, calculado sobre consumo bruto antes de créditos (`EXCLUDE_ALL_CREDITS`)
- **Justificación y restricciones concretas:**
  - Se aprueba utilizar `gemini-3.8-flash` mediante Gemini Enterprise Agent Platform como generador candidato de programas Python/pandas para la tesis, formalizando `DEC-01`.
  - No realizar inferencias sin autorización específica.
  - Verificar cuotas, tarifas y estado del Spend Cap antes de generar `C2`.
  - Mantener separación estricta de GT, referencia y generación.
  - No utilizar el modelo para obtener componentes internos ni realizar ingeniería inversa.
  - No afirmar que los créditos promocionales absorbieron cargos sin conciliación en Cloud Billing.
  - No cambiar de modelo sin autorización.
  - **Alcance estricto:** esta aprobación corresponde a la elección del proveedor y configuración técnica; **no** constituye validación empírica de la calidad del modelo ni generación `C2`.
- **Referencias técnicas:**
  - [PRE-04.md](PRE-04.md)
  - [preflight-modelo.md](preflight-modelo.md)
  - [contexto-google-cloud-gemini.md](../contexto-google-cloud-gemini.md)
  - [PRE-04 (ficha de tarea)](../tasks/PRE-04.md)
  - [decision-register.json](../../planning/decision-register.json)
