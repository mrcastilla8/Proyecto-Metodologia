# Contexto operativo de Google Cloud y Gemini

**Última verificación:** 2026-12-02  
**Advertencia:** La disponibilidad de modelos, tarifas, cuotas, saldos promocionales y el estado de las protecciones de gasto pueden cambiar con el tiempo; deben verificarse nuevamente antes de ejecutar nuevas campañas de inferencia (en particular antes de generar C2 en `WP-07-T03`).

---

## 1. Propósito del entorno Cloud

Este entorno provee acceso controlado al modelo LLM encargado de generar programas Python/pandas (corpus `C2`) para el protocolo experimental de la tesis, manteniendo separación estricta respecto del ground truth (`GT`), la referencia independiente y los contenedores de ejecución no confiables.

## 2. Proyecto y plataforma

- **Proveedor:** Google Cloud
- **Plataforma elegida:** **Gemini Enterprise Agent Platform** (Vertex AI) en lugar de Google AI Studio Prepay, para operar mediante autenticación OAuth local y contar con control de gasto por *Spend Cap* a nivel de proyecto y servicio sin depender de una recarga prepaga en AI Studio.
- **Proyecto Google Cloud:** `gen-lang-client-0412898182` (`name: "Gemini Project"`, `lifecycleState: ACTIVE`)
- **Facturación:** Habilitada y vinculada a una cuenta de facturación activa.
- **Herramienta de administración:** Google Cloud CLI (`gcloud`) en Windows con PowerShell.

*(El ID del proyecto es un identificador técnico de referencia para recuperar el contexto; no constituye por sí mismo autorización de acceso ni credencial.)*

## 3. Servicios habilitados conocidos

Al 2026-12-02 se encuentran habilitadas en `gen-lang-client-0412898182`:

- `aiplatform.googleapis.com`: habilitada para Gemini Enterprise Agent Platform.
- `generativelanguage.googleapis.com`: habilitada previamente; **no utilizada** en la prueba exitosa de `PRE-04`.
- `billingbudgets.googleapis.com`: habilitada para administrar el presupuesto con Spend Cap.

No debe asumirse que otras APIs estén habilitadas sin verificación previa.

## 4. Método de autenticación

- **Mecanismo confirmado:** OAuth mediante credenciales locales de Google Cloud CLI (`gcloud auth print-access-token` en tiempo de ejecución).
- **Sin API key de AI Studio:** no se requirió `GEMINI_API_KEY` para la inferencia exitosa en Agent Platform.
- **Regla de seguridad:** nunca imprimir tokens en consola, no guardarlos en archivos o en el repositorio, no pasarlos en argumentos visibles del proceso cuando puedan enviarse por entrada estándar (`stdin`), y no activar trazas HTTP que expongan la cabecera `Authorization`.

## 5. Modelo confirmado

- **Modelo solicitado y devuelto (`modelVersion`):** `gemini-3.8-flash`
- **Operación confirmada:** `generateContent`
- **Parámetros mínimos verificados:** `thinkingLevel: "LOW"`, `maxOutputTokens: 256`

## 6. Endpoint global

Endpoint técnico reproducible utilizado en `PRE-04`:

```text
https://aiplatform.googleapis.com/v1/projects/gen-lang-client-0412898182/locations/global/publishers/google/models/gemini-3.8-flash:generateContent
```

## 7. Créditos promocionales y limitaciones de elegibilidad

- Existe el beneficio promocional `Google Developer Program premium benefit - CREDIT_TYPE_MONTHLY`.
- Es un crédito de Google Cloud, distinto del saldo prepago de Google AI Studio.
- Se verificó su elegibilidad general documentada para consumos cubiertos de Google Cloud.
- **Limitación:** aún no se ha verificado en Cloud Billing la aplicación efectiva de ese crédito a un cargo concreto de Vertex AI / Agent Platform.
- Los saldos y fechas de vigencia son privados y variables; deben consultarse directamente en Cloud Billing Console cuando sea necesario y **nunca** publicarse en el repositorio.

## 8. Spend Cap y precauciones económicas

Se configuró el presupuesto con *Spend Cap enforcement* **`tesis-gemini-agent-platform-usd1`**:

- **Proyecto cubierto:** exclusivamente `gen-lang-client-0412898182`
- **Servicio cubierto:** exclusivamente `aiplatform.googleapis.com`
- **Importe:** `USD 1` mensual (`MONTH`)
- **Cálculo:** `EXCLUDE_ALL_CREDITS` (costo bruto antes de créditos)
- **Estado al 2026-12-02:** `CONFIGURED`
- **Umbrales de notificación:** `50 %`, `80 %` y `100 %` (`enableProjectLevelRecipients = true`)

**Precauciones obligatorias:**
- Se calcula sobre consumo bruto antes de créditos.
- No es una garantía absoluta de cero sobregasto (puede existir latencia de telemetría/propagación ante ráfagas).
- Solo cubre `aiplatform.googleapis.com` en `gen-lang-client-0412898182`; no cubre automáticamente `generativelanguage.googleapis.com` ni otros servicios/proyectos.
- Existe un presupuesto anterior de alertas a nivel de cuenta; no debe confundirse con el Spend Cap.
- Debe verificarse nuevamente antes de futuras campañas de inferencia.

## 9. Procedimiento general de consulta segura

1. Ejecutar siempre comprobaciones de lectura previas (`gcloud projects describe`, `gcloud billing projects describe`, `gcloud services list --enabled`) sin modificar configuración permanente ni habilitar servicios sin autorización.
2. Verificar el estado `CONFIGURED` del Spend Cap antes de cualquier corrida.
3. No ejecutar llamadas de inferencia desde CI ni sin autorización explícita y presupuesto acotado.

## 10. Problema HTTP 417 y solución de transporte

- **Incidencia observada:** `Invoke-WebRequest` en Windows PowerShell 5.1 (.NET Framework) devolvió `HTTP 417 Expectation Failed` al enviar `POST` a `aiplatform.googleapis.com` (hipótesis técnica plausible: envío automático de la cabecera `Expect: 100-continue`).
- **Solución verificada:** utilizar `curl.exe` suprimiendo explícitamente la cabecera (`-H "Expect:"`), pasando la configuración sensible (`Authorization: Bearer ...`) por entrada estándar (`-K -`) codificada en **UTF-8 sin BOM**, con `--retry 0` y sin redirecciones.

## 11. Estado actual de PRE-04

- `PRE-04` se encuentra **`VALIDADO_TECNICAMENTE`** (HTTP 200 confirmado el 2026-12-02 con respuesta `"OK"`, 8 tokens de entrada y 1 de salida; estimación `USD 0.00000975` no conciliada con Billing).
- La revisión metodológica humana (`methodological_review`) permanece **`PENDIENTE`** (`human_gate = true`).

## 12. Restricciones para futuras inferencias

- Ningún agente queda autorizado por defecto para ejecutar llamadas de inferencia.
- Toda generación experimental (`C2` en `WP-07-T03`) requiere completar sus prerrequisitos metodológicos (`WP-07-T01`, `PRE-04` aprobado, `WP-02-T05`), verificar nuevamente cuotas/tarifas/Spend Cap y contar con autorización explícita.
- No mezclar pruebas de conectividad (`PRE-04`) con generación `C2` ni ejecución `P1`.

## 13. Enlaces a evidencias

- Informe técnico de preflight: [preflight-modelo.md](evidencias/preflight-modelo.md)
- Ficha de evidencia `PRE-04`: [PRE-04.md](evidencias/PRE-04.md)
- Ficha de tarea `PRE-04`: [PRE-04.md](tasks/PRE-04.md)
- Registro de decisiones (`DEC-01`): [decision-register.json](../planning/decision-register.json)

## 14. Vigencia

Información verificada el **2026-12-02**. Cualquier cambio de versión de modelo, política de créditos, cuotas o límites de presupuesto invalida los valores descriptivos aquí registrados y exige una nueva verificación antes de operar.
