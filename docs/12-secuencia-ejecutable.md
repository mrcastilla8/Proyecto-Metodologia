# Secuencia realmente ejecutable — Fase 6

**Propósito.** Este documento prevalece cuando una sección narrativa simplifique el orden. El DAG verificable permanece en `planning/tasks.json`. **Ningún paso de aquí representa ejecución ya realizada.**

## Orden por puertas, no por fecha ficticia

| Tramo | Salidas | Permitido | Prohibido |
|---|---|---|---|
| E0 inventario | PRE-03: commit, lista preliminar de casos y hashes; PRE-02/04: preflight entorno/API | inspección documental, tests con C0 sintético | afirmar elegibilidad o acceso API sin prueba |
| E1 interpretación | WP-01 contratos/ref., WP-02 taxonomía/C0/C1, WP-03 fichas P/T/R | construir referencias sin C2 y validar C0 | elegir el contrato por resultados de C2 |
| E2 cobertura | WP-04 validar MR por dominio en C0, WP-07-T01 censo funcional y selección congelada | definir tareas piloto y reservas por propiedades observables y criterio previo | elegir tareas mirando detección o tasa de fallos |
| E3 generación | WP-02-T05 cliente API, WP-07-T03 generar C2 y persistir cada intento | sólo tareas seleccionadas E2 y modelo preflight | recuperar GT para el prompt, retries oportunistas |
| E4 congelamiento y verdad | WP-07-T04 código/adaptador inmutables, WP-07-T05 adjudicación independiente | preparar testigos sobre set de adjudicación, revisión humana real | leer veredicto del brazo para decidir verdad |
| E5 diseño experimental | WP-07-T06 plan A/B/AB inmutable, WP-07-T02 preflight FINAL V0/V1/V2/V4 | analizar viabilidad y costo de llamados antes de observar brazo | correr A/B/AB antes de aprobar el plan |
| E6 piloto | WP-07-T07 ronda 1, WP-07-T08 decisión documentada y ronda 2 condicional | registrar presupuesto, NA, fallos y tiempo | cambiar candidatos, E, MR o umbrales por detección |
| E7 interpretación | WP-07-T09/T10/T11 resultados descriptivos; WP-06 esfuerzo; WP-07-T12 propuesta P2 | reportar denominadores, limitaciones, incertidumbre del piloto | usar P1 como confirmatorio |
| E8 cierre | WP-08 informes, auditoría de integridad, revisión tesis | declarar COMPLETO/PARCIAL/BLOQUEADO con evidencia | suplir faltantes con simulaciones |

## Resolución de aparentes bloqueos

1. **Inventario de casos y selección final son distintos.** PRE-03 enumera y permite trabajar en candidatos. WP-07-T01 confirma elegibilidad y fija selección solo cuando hay contratos y MRs justificadas, antes de obtener C2. No requiere C2.
2. **Cliente de IA no equivale a generación.** WP-02-T05 se prueba con mocks y PRE-04, sin esperar mutantes C1. Solo WP-07-T03 realiza generación observacional.
3. **Formulario de verdad no equivale a adjudicación.** WP-02-T07 implementa el flujo con fixtures; WP-07-T05 adjudica programas reales congelados.
4. **Ejecutor mínimo precede al motor completo.** WP-05-T04 brinda ejecución segura a WP-04; WP-04 genera/valida T; WP-05-T05 integra el motor MR completo.
5. **Preflight temprano y final son diferentes.** PRE-02/03/04/07 comprueban recursos/proveedor/fuente/seguridad; WP-07-T02 autoriza corridas después de plan y SUT. No debe ser prerrequisito de generación.
6. **Cronometría prospectiva.** PRE-08 habilita registro mínimo, WP-06 lo perfecciona; sesiones de revisión que empiecen antes de WP-06 deben usar cronómetro existente. No atribuir retrospectivamente minutos.

## Estados y entregables condicionales

- `BLOQUEADO`: técnico o científico no ejecutable, con evidencia del obstáculo y siguiente acción.
- `VALIDADO_TECNICAMENTE`: software probado, falta aprobación semántica (si human_gate).
- `COMPLETADO`: tests + evidencia + revisión humana cuando aplique.
- Una ronda 2 puede quedar **no ejecutada justificadamente**, pero esa no ejecución debe registrarse como hecho; no se presenta como cuatro tareas probadas.
- Si no existe al menos un C2 defectuoso confirmado, sensibilidad C2 y Δ quedan `NO_ESTIMABLE`; la implementación de métricas puede estar terminada y el OG empíricamente incompleto.

## Dependencias informativas que no son gates

Los módulos de reporte y CI se pueden construir con fixtures claramente sintéticos. La generación C2, la validez de MR y las conclusiones científicas requieren sus propias evidencias posteriores. Un PR técnico no habilita por sí mismo el paso de una puerta científica.
