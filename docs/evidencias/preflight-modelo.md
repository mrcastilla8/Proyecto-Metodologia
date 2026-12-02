# Preflight de proveedor y modelo Gemini (`PRE-04`)

- **Estado:** `VALIDADO_TECNICAMENTE` (revisión metodológica humana `PENDIENTE`)
- **Fecha de verificación (UTC):** 2026-12-02
- **Procedencia:** Reporte técnico de operaciones controladas ejecutadas el 2026-12-02 en entorno Windows local mediante Google Cloud CLI y `curl.exe` (sin volcados de credenciales ni identificadores privados de facturación).

## 1. Objetivo de PRE-04

Verificar de forma controlada el acceso real a un modelo Gemini candidato para la generación de código Python/pandas (C2), registrando su identificador exacto, endpoint, parámetros de invocación, protecciones de gasto y errores o limitaciones observadas, sin modificar el repositorio ni ejecutar generación experimental C2 o piloto P1.

## 2. Configuración del proyecto y plataforma

- **Proveedor:** Google Cloud
- **Plataforma utilizada:** Gemini Enterprise Agent Platform (Vertex AI)
- **Proyecto Google Cloud:** `gen-lang-client-0412898182` (`name: "Gemini Project"`, `lifecycleState: ACTIVE`)
- **Facturación:** Habilitada (`billingEnabled: true`) y vinculada a una cuenta de facturación activa.
- **Herramienta de administración:** Google Cloud CLI en Windows con PowerShell.
- **Servicios habilitados verificados:**
  - `aiplatform.googleapis.com` (`ENABLED`): utilizado para Gemini Enterprise Agent Platform.
  - `generativelanguage.googleapis.com` (`ENABLED` previamente): no utilizado en la prueba exitosa.
  - `billingbudgets.googleapis.com` (`ENABLED`): habilitado para administrar el presupuesto de gasto.

*(No se afirma que existan otras APIs habilitadas sin evidencia directa.)*

## 3. Elección de plataforma, modelo y endpoint

Se optó por **Gemini Enterprise Agent Platform** (`aiplatform.googleapis.com`) con autenticación OAuth local en lugar de Google AI Studio Prepay, evitando así depender de una API key estática o de recarga prepaga en AI Studio.

- **Modelo solicitado:** `gemini-3.8-flash`
- **Modelo devuelto (`modelVersion`):** `gemini-3.8-flash`
- **Ubicación:** `global`
- **Operación:** `generateContent`
- **Endpoint técnico reproducible:**
  `https://aiplatform.googleapis.com/v1/projects/gen-lang-client-0412898182/locations/global/publishers/google/models/gemini-3.8-flash:generateContent`

> [!NOTE]
> Este endpoint es un identificador técnico reproducible y no constituye una credencial ni una autorización de acceso por sí mismo. La disponibilidad del modelo, sus tarifas y sus cuotas pueden cambiar y deberán comprobarse nuevamente antes de generar el corpus experimental C2.

## 4. Autenticación (sin credenciales)

- Se utilizó autenticación **OAuth** mediante credenciales locales de Google Cloud CLI.
- No fue necesario utilizar una API key de Google AI Studio para la inferencia exitosa.
- El token de acceso se suministró en memoria por entrada estándar (`stdin`) al cliente HTTP sin almacenarse en archivos, variables persistentes del repositorio ni argumentos visibles del proceso.

## 5. Preflight de facturación y protección de gasto

### Créditos promocionales

- Se identificó el beneficio promocional `Google Developer Program premium benefit - CREDIT_TYPE_MONTHLY`.
- Corresponde a un crédito de Google Cloud, distinto del saldo prepago de Google AI Studio.
- Se verificó su elegibilidad general documentada para consumos cubiertos de Google Cloud.
- **No está demostrada todavía** la aplicación efectiva del crédito sobre un cargo concreto de la prueba realizada (requiere conciliación posterior en Cloud Billing).
- Por política de privacidad, no se registran identificadores privados de crédito, identificadores de cuenta de facturación ni saldos personales variables.

### Protección de gasto (Spend Cap)

Se creó y verificó un presupuesto con **Spend Cap** (`Cloud Billing Budget API v1`) con las siguientes características:

- **Nombre:** `tesis-gemini-agent-platform-usd1`
- **Proyecto cubierto:** exclusivamente `gen-lang-client-0412898182`
- **Servicio cubierto:** exclusivamente `aiplatform.googleapis.com` (Gemini Enterprise Agent Platform)
- **Importe:** `USD 1`
- **Período:** mensual (`MONTH`)
- **Cálculo:** `EXCLUDE_ALL_CREDITS` (consumo bruto antes de créditos)
- **Estado confirmado al 2026-12-02:** `CONFIGURED`
- **Notificaciones:** destinatarios a nivel de proyecto habilitados (`enableProjectLevelRecipients = true`)
- **Umbrales:** `50 %`, `80 %` y `100 %` (`CURRENT_SPEND`)

*(Existe otro presupuesto anterior de alertas a nivel de cuenta; es un presupuesto de solo alertas y no debe confundirse con el Spend Cap.)*

## 6. Intentos históricos y resultado HTTP 200

Se realizaron **dos solicitudes HTTP** bajo dos autorizaciones separadas:

### Primer intento — Error de transporte (`HTTP 417`)

- **Fecha y hora UTC:** `2026-12-02T07:47:10Z`
- **Cliente:** Windows PowerShell 5.1 / `Invoke-WebRequest`
- **Resultado:** `HTTP 417 Expectation Failed` (cuerpo vacío; sin respuesta generada ni métricas de tokens)
- **Hipótesis técnica plausible (no demostrada definitivamente):** la implementación HTTP de .NET Framework en Windows PowerShell 5.1 envía por defecto la cabecera `Expect: 100-continue` en peticiones `POST`, la cual habría sido rechazada por el frontend de `aiplatform.googleapis.com`.
- **Precisiones:** este error no constituye un rechazo del modelo ni insuficiencia de créditos; tampoco se afirma consumo cero en Billing únicamente por ausencia de métricas en la respuesta.

### Segundo intento — Exitoso (`HTTP 200`)

*(Durante la preparación local previa al envío ocurrió un fallo de codificación UTF-8 con BOM en la entrada estándar de `curl.exe -K -`, corregido antes de abrir conexión; no constituye una tercera llamada de inferencia.)*

- **Fecha y hora de envío UTC:** `2026-12-02T07:49:33Z`
- **Fecha y hora de respuesta UTC:** `2026-12-02T07:49:35.000408Z`
- **Cliente y transporte:** `curl.exe 8.22.0` con cabecera `Expect` suprimida (`-H "Expect:"`), OAuth vía `stdin` (`-K -`), UTF-8 sin BOM, sin redirecciones y sin reintentos (`--retry 0`).
- **Prompt enviado:** `Responde únicamente con la palabra OK.`
- **Parámetros:** `thinkingLevel: "LOW"`, `maxOutputTokens: 256`, sin herramientas, sin archivos y sin generación de código.
- **Resultado HTTP:** `200`
- **Texto generado:** `OK` (`finishReason: "STOP"`)
- **Modelo devuelto (`modelVersion`):** `gemini-3.8-flash`

## 7. Consumo y costo estimado

- `promptTokenCount`: `8` (`TEXT: 8`)
- `candidatesTokenCount`: `1` (`TEXT: 1`)
- `totalTokenCount`: `9`
- `thoughtsTokenCount`: no reportado
- `trafficType`: `ON_DEMAND`

**Estimación a tarifas introductorias documentadas (diciembre de 2026):**
- Entrada: `USD 0.75` / millón de tokens
- Salida: `USD 3.75` / millón de tokens
- Cálculo: `(8 × 0.75 + 1 × 3.75) / 1 000 000` = **`USD 0.00000975`**

> [!IMPORTANT]
> Este importe es una estimación basada en tarifas públicas documentadas y **no** representa un cargo conciliado con Google Cloud Billing.

## 8. Limitaciones y advertencias

1. **Base de cálculo del Spend Cap:** se evalúa sobre consumo bruto antes de créditos (`EXCLUDE_ALL_CREDITS`).
2. **Latencia de corte:** el mecanismo de Spend Cap puede presentar latencia de telemetría/propagación y **no** garantiza cero sobregasto ante ráfagas concurrentes.
3. **Alcance estricto:** el Spend Cap solo cubre `aiplatform.googleapis.com` en `gen-lang-client-0412898182`; no cubre automáticamente Gemini Developer API (`generativelanguage.googleapis.com`) ni otros servicios o proyectos.
4. **Vigencia temporal:** tanto el Spend Cap como las cuotas, tarifas, disponibilidad de `gemini-3.8-flash` y saldos de créditos deberán verificarse nuevamente antes de futuras campañas de inferencia (WP-07-T03 / C2).
5. **Alcance científico:** estas pruebas de conectividad no constituyen generación de programas C2 ni ejecución experimental P1.

## 9. Decisiones metodológicas pendientes

- Revisión humana obligatoria (`human_gate: true` en `PRE-04`) para aprobar formalmente el uso de `gemini-3.8-flash` vía Gemini Enterprise Agent Platform (`DEC-01` en `planning/decision-register.json`).
- Conciliación posterior en Cloud Billing si se requiere confirmar la absorción efectiva del cargo por `CREDIT_TYPE_MONTHLY`.
- Referencia operativa permanente: [contexto-google-cloud-gemini.md](../contexto-google-cloud-gemini.md).
