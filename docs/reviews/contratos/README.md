# Revisión humana de contratos y referencias (`WP-01-T08`)

Este directorio contiene las actas preparadas para la revisión del investigador responsable (`mrcastilla8`).

- **Regla de no suplantación:** el agente técnico **no** aprueba ni firma sus propios contratos. Todas las actas permanecen en estado `PENDIENTE` hasta recibir decisión explícita (`APROBADO | RESTRINGIDO | RECHAZADO`).
- **Alcance:** los 8 casos corresponden al conjunto instrumental de desarrollo OE1; no constituyen selección de muestra piloto `P1`.

## Resumen compacto para revisión

| Caso | Contrato | Referencia C0 | Contraste GT | Discrepancia | Decisión propuesta al revisor | Estado actual |
|---|---|---|---|---|---|---|
| `case_001` | [case_001.md](../../task-contracts/case_001.md) | `c0_case_001_v1.0.0` | `DISCORDANCIA_DOCUMENTADA` | Orden de filas en GT (`01/10/2018`) difiere de `query_full.md` (`Date` asc) | `RESTRINGIDO` (comparar contenido como multiconjunto o fijar criterio de orden explícito) | `PENDIENTE` |
| `case_002` | [case_002.md](../../task-contracts/case_002.md) | `c0_case_002_v1.0.0` | `CONFORME_CON_GT` | Ninguna (14/14) | `APROBADO` | `PENDIENTE` |
| `case_003` | [case_003.md](../../task-contracts/case_003.md) | `c0_case_003_v1.0.0` | `CONFORME_CON_GT` | Ninguna (54/54) | `APROBADO` | `PENDIENTE` |
| `case_009` | [case_009.md](../../task-contracts/case_009.md) | `c0_case_009_v1.0.0` | `CONFORME_CON_GT` | Ninguna (65/65) | `APROBADO` | `PENDIENTE` |
| `case_014` | [case_014.md](../../task-contracts/case_014.md) | `c0_case_014_v1.0.0` | `DISCORDANCIA_DOCUMENTADA` | `TicketID=100188`: `Total Excess` `13.57` vs `13.58` en GT | `RESTRINGIDO` (tolerancia `0.01` o regla `ROUND_HALF_UP`) | `PENDIENTE` |
| `case_019` | [case_019.md](../../task-contracts/case_019.md) | `c0_case_019_v1.0.0` | `CONFORME_CON_GT` | Ninguna (2/2) | `APROBADO` | `PENDIENTE` |
| `case_022` | [case_022.md](../../task-contracts/case_022.md) | `c0_case_022_v1.0.0` | `DISCORDANCIA_DOCUMENTADA` | Orden de filas en GT (`04/01/2019` primero) vs orden cronológico | `RESTRINGIDO` (exigir cálculo cronológico pero comparar filas por contenido/fecha) | `PENDIENTE` |
| `case_032` | [case_032.md](../../task-contracts/case_032.md) | `c0_case_032_v1.0.0` | `CONFORME_CON_GT` | Ninguna (12/12) | `APROBADO` | `PENDIENTE` |

Ver ficha consolidada de actas en [acta-revision-oe1.md](acta-revision-oe1.md).
