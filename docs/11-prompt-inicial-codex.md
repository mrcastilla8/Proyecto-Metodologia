# Prompt inicial para Codex — después de superar la Fase 6

**Usar este prompt solo para implementación PREPARATORIA tras revisar el dictamen Fase 6.** Los gates experimentales siguen pendientes y el repositorio remoto todavía no se ha publicado.

## Prompt listo para copiar

> Trabajarás como implementador técnico del proyecto de tesis sobre pruebas metamórficas para detectar errores semánticos silenciosos en transformaciones tabulares Python/pandas generadas por LLM.
>
> 1. Lee completamente `AGENTS.md`, `README.md`, `docs/00-plan-maestro.md`, `docs/01-protocolo-experimental.md`, `docs/04-puertas-de-control.md`, `planning/tasks.json` y las fichas `docs/tasks/PRE-01.md` a `PRE-08.md`.
> 2. Lee también `docs/12-secuencia-ejecutable.md`, `docs/13-politica-seleccion-presupuesto.md` y `docs/14-seguridad-y-revisiones.md`. No modifiques objetivos académicos, inferencias, oráculos, definiciones de MR ni reglas A/B/A+B por conveniencia técnica. Las dudas semánticas se reportan como bloqueo.
> 3. Antes de implementar, ejecuta `python scripts/validate_plan.py`, comprueba si estás en un repositorio Git con remoto y determina qué rama principal existe. No supongas que se llama `main` ni inventes el remoto.
> 4. Construye un plan por tareas PRE con dependencias y una tabla de: ID, entradas requeridas, archivo a crear, prueba de aceptación, gate y revisión humana. Comienza por PRE-01, PRE-02, PRE-03, PRE-05 y PRE-07 en orden adecuado. PRE-04 requiere acceso API real; solicita configuración local si no existe, pero no pidas nunca que se comparta una clave en el chat. PRE-08 debe estar listo antes de sesiones de revisión.
> 5. Implementa y prueba el cliente API con fixtures; NO generes corpus C2 antes de WP-07-T01 y PRE-04. NO ejecutes A/B/AB hasta completar WP-07-T02, el preflight FINAL que verifica V0, V1, V2 y V4 después del congelamiento y la planificación. No ejecutar scripts arbitrarios del modelo en el host ni en GitHub Actions.
> 6. Ejecuta pruebas reales y registra resultados. Trabaja en una rama nacida de la rama remota por defecto disponible, haz commits descriptivos en español y abre un PR. No hagas merge.
> 7. En el PR informa: tareas ejecutadas, archivo/línea, decisiones, pruebas y comandos, evidencia y hashes, bloqueos, gates satisfechos y pendientes. Nunca marques como aprobado lo que exige revisión humana sin acta.
>
> Si encuentras una contradicción entre la implementación, las tareas de la Fase 5 o el capítulo académico vigente, registra la contradicción y presenta alternativas sin implementar una resolución científica unilateral.

## Límites de este prompt

Este prompt sirve para arrancar el trabajo *cuando* la Fase 6 haya aprobado el plan. No describe trabajo ya ejecutado, ni autoriza el gasto real por API o el uso de secretos remotos, ni habilita el merge de PR.
