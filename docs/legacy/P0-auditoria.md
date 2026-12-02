# Auditoría de implementación P0 (`PRE-01`)

- **Estado de artefactos históricos P0:** `NO_DISPONIBLE`
- **Clasificación metodológica:** P0 es un prototipo/control **instrumental**, NO constituye corpus C2 ni piloto P1.
- **Fuente de evidencia reutilizada:** [preparacion-inicial.md](../evidencias/preparacion-inicial.md) (PR #10 fusionado en `main` en `cf986757ca5921c9c61eee633bd0a208ed381b9e`).

## Disponibilidad y procedencia

El paquete ZIP histórico de P0 no se distribuye en el checkout limpio del repositorio ni se encuentra disponible con procedencia verificable en el workspace local. De acuerdo con la política de `PRE-01`:

- Se registra `NO_DISPONIBLE` para el código ejecutable histórico de P0.
- No se ha reconstruido P0, no se ha reejecutado ni se han inventado resultados.
- La ausencia del ZIP histórico de P0 no bloquea el desarrollo ni la validación de módulos autónomos del nuevo arnés con fixtures confiables.

## Inventario de módulos reutilizables en el repositorio actual

| Módulo / artefacto | Estado | Alcance reutilizable | Relación con P0 |
|---|---|---|---|
| `src/tesis_exp/contracts/models.py` | Disponible | Contratos Pydantic v2 (`TaskSpec`, `MRSpec`, `SUTManifest`, `GenerationRecord`, `ExecutionResult`, `AdjudicationRecord`, `EffortEvent`, `ExperimentRun`, `EvidenceManifest`) | Reemplaza estructuras ad-hoc con validación estricta |
| `src/tesis_exp/effort/timer.py` | Disponible | Cronómetro JSONL append-only con bloqueo de archivo y cálculo neto | Nuevo componente prospectivo (`PRE-08`), independiente de P0 |
| `scripts/validate_plan.py` | Disponible | Validador estructural del DAG de 83 tareas y manifiesto `SHA256SUMS.txt` | Verificación documental del plan |
| Artefacto histórico P0 (ZIP) | `NO_DISPONIBLE` | Ninguno verificable en checkout limpio | No reutilizable sin procedencia |

## Tabla de incompatibilidades y restricciones

| Aspecto | Incompatibilidad / restricción | Acción requerida |
|---|---|---|
| Procedencia del legado P0 | Archivo histórico ausente en el repositorio (`NO_DISPONIBLE`) | Mantener `NO_DISPONIBLE`; no simular resultados |
| Validez científica | P0 es solo control instrumental; no representa programas C2 generados por LLM ni estudio P1 | Prohibido mezclar cualquier referencia P0 con resultados C2/P1 |
| Aislamiento y seguridad | P0 no cuenta con certificación de sandbox ni separación de GT/secretos de Fase 6 | Usar exclusivamente la arquitectura nueva (`PRE-07` / `WP-05`) cuando corresponda |
