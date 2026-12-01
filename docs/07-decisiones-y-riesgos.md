# Decisiones, cambios controlados y riesgos

## Decisiones estables

- Sistema híbrido: API LLM para generación, Python/pandas en sandbox Docker local Windows/PowerShell.
- GitHub público solo tras revisión de licencias/secrets, Codex con ramas y PR, merges bajo control del investigador.
- PrepBench clarified, un modelo principal por piloto, generación planificada y registro exhaustivo.
- C0/C1/C2 separados, verdad independiente, selección de entradas precongelada.
- P1 descriptivo 2→4 tareas máximo propuesto; P2 aparte tras dimensionamiento.

## Condicionadas a preflight

- Modelo real API (se propuso gemini-3.8-flash, pero **no está verificado para esta cuenta**).
- Python/pandas/SDK exactos y lockfile de implementación.
- Licencia/redistribución de PrepBench y corpus utilizable.
- Límite Docker eficaz en el equipo y costo real de MR-02.
- E P1 y muestra posterior, sujetos a piloto y presupuestos comparables.

## Riesgos abiertos

- Un revisor humano: no anunciar acuerdo interevaluador independiente.
- Reporte de cuatro tareas del Capítulo 1: verificar evidencia o proponer ajuste, sin editar tesis automáticamente.
- Protocolo 26/11 vs OE3 28/11: priorizar objetivo vigente y conservar oráculos exactos como comparador complementario.
- Ambigüedad de orden de GT en case_001: política semántica por tarea antes de usarlo como resultado verdadero.
- GitHub Actions en repo público: no `pull_request_target` ejecutando checkout de PR ni secretos en tests.
- Un piloto reducido no autoriza inferencia estadística general.

Cada modificación metodológica posterior requiere registro en `planning/decision-register.json`, motivo, responsable y artefactos afectados. No retocar umbrales, MRs o muestreo después de observar resultados confirmatorios.

## Hallazgos Fase 6 incorporados

El modelo API, facturación, exactitud de contratos, licencias y validez MR siguen siendo gates empíricos; el orden ya está corregido en `planning/tasks.json`. No confundir validación estructural del plan con ejecución del piloto. Ver `docs/09-auditoria-fase6.md`.
