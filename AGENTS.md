# Instrucciones obligatorias para agentes de desarrollo

## Alcance y orden de lectura

1. Lee este archivo, `README.md`, `docs/00-plan-maestro.md`, `docs/01-protocolo-experimental.md`, `docs/04-puertas-de-control.md`, `docs/12-secuencia-ejecutable.md`, `docs/13-politica-seleccion-presupuesto.md` y la ficha de tarea `docs/tasks/<ID>.md`. Si trabajas en `PRE-04`, generación `C2` o configuración de Gemini, lee primero `docs/contexto-google-cloud-gemini.md`.
2. Antes de editar, comprueba en `planning/tasks.json` las dependencias y el estado real. El estado inicial de todo es PENDIENTE.
3. Trabaja exclusivamente dentro del alcance de la tarea aceptada, en rama nueva desde `origin/main` cuando exista remoto. Si no existe, no simules `origin/main`.
4. Implementa y prueba; realiza commits en español. Abre PR y solicita revisión. **No hagas merge automáticamente**.
5. Registra pruebas reales, archivos, hashes cuando aplique, y evidencias. No marques hitos científicos como aprobados sin decisión humana trazable.

## Invariantes metodológicos (no modificables por conveniencia)

- El sujeto experimental es un programa Python/pandas **realmente generado por LLM**, no un mutante C1 ni un programa escrito por Codex para la tesis.
- Los SUT congelados son inmutables entre A/B/A+B: no reintentar generación hasta hallar defectos favorables, reparar su lógica ni modificarles condiciones por brazo.
- Un adaptador solo puede cambiar E/S mecánica, debe conservar el programa original y pasar prueba de equivalencia inicial; si no, bloquea.
- El GT oficial y la referencia independiente quedan separados del workspace del generador y del sandbox del SUT.
- No presupongas la corrección universal de un programa solo por pasar casos finitos.
- Una MR exige P/T/R, dominio, casos frontera, contraejemplos y validación en referencia conforme antes de C2.
- `NO_APLICABLE`, `ERROR_TECNICO`, `INDETERMINADO`, violación MR y `DEFECTO_CONFIRMADO` no son intercambiables.
- Las alertas no auto-certifican defectos: precisa testigo y adjudicación independiente.
- Contabiliza **cada invocación real** al SUT, incluso en pruebas de partición de 3+ ejecuciones, fallos y reintentos. Igual presupuesto E no significa igual tiempo humano.
- No mezcles C0/C1/C2 ni reutilices datos de P1 como confirmatorios sin un nuevo diseño independiente preespecificado.
- Prioriza versión vigente OE3 (especificar/revisar/mantener MRs) sin eliminar medida complementaria de oráculos exactos.
- Los resultados con denominador cero deben ser NO_ESTIMABLE; nunca falsificar 0 %.
- Un piloto de 2–4 tareas no prueba superioridad estadística.

## Seguridad, publicación y costo

- Nunca publiques ni registres API keys o contenidos sensibles. En `PRE-04` el acceso real se verificó mediante OAuth local de Google Cloud CLI sobre Gemini Enterprise Agent Platform (`aiplatform.googleapis.com`), sin requerir `GEMINI_API_KEY` de AI Studio; ninguna llamada de inferencia queda autorizada por defecto.
- En `PRE-04` se validó técnicamente el modelo `gemini-3.8-flash` (ubicación `global`, HTTP 200 el 2026-12-02), quedando **PENDIENTE** la revisión metodológica humana y una nueva verificación de disponibilidad/cuotas/Spend Cap antes de generar `C2`.
- Límite presupuestario inicial de referencia: 5 USD, **sin activar facturación sin aprobación humana**. Control de tokens local no es bloqueo garantizado por proveedor.
- Los SUT no confiables se ejecutan exclusivamente en sandbox restringido, sin red/privilegios/secrets/GT/socket Docker. No ejecutes SUT LLM en CI de PR.
- Verifica permisos de redistribución de artefactos PrepBench antes de incorporarlos a Git público.
- CI solo valida plan, código del arnés confiable, tests con fixtures controlados y calidad. No llamar API de pago desde PR.

## Evidencia y aprobaciones

Cada PR debe indicar código `WP-XX-TYY`, contexto, cambios/archivos, pruebas (comando + resultado), evidencia, bloqueos y gate requerido. La revisión de validez de contrato, MR o defecto solo puede registrarse con intervención humana real del investigador. El agente puede proponer un acta, no inventar su aprobación.

Estados sugeridos: PENDIENTE, EN_CURSO, IMPLEMENTADO_SIN_VALIDAR, VALIDADO_TECNICAMENTE, BLOQUEADO, COMPLETADO. **COMPLETADO** exige que estén satisfechos los criterios de aceptación y la aprobación humana cuando corresponda.

No edites los capítulos LaTeX ni bibliografía sin una tarea explícita de revisión académica. Si una instrucción contradice el protocolo o los objetivos vigentes, bloquea la tarea y registra la decisión pendiente.

## Reglas de la Fase 6

- El censo y selección piloto WP-07-T01 ocurren después de validar las MRs en C0 **y antes** de generar C2. PRE-03 ya ofrece el inventario preliminar.
- WP-07-T02 es el **preflight final de corrida**: debe ejecutarse después de C2 congelado, revisión y plan WP-07-T06, nunca como prerrequisito de WP-07-T03.
- Los costos metamórficos son por invocaciones realmente intentadas. MR-02 puede consumir tres; no inventar rellenos ni caché encubierta.
- El procedimiento exacto de selección y el protocolo prospectivo de esfuerzo están en `docs/13-politica-seleccion-presupuesto.md` y `docs/14-seguridad-y-revisiones.md`.
- La auditoría Fase 6 autoriza **preparación e implementación controlada**, no generación sin API válida, ni MR aprobadas por Codex, ni resultados confirmatorios inexistentes.
