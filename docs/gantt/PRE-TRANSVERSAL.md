# PRE — Preparación transversal

**Cronograma:** Preparatorias; sin fecha académica propia. **Estado:** PENDIENTE (esta ficha es planificación, no evidencia de implementación).

**Propósito:** Fijar fuentes, entorno, contratos, seguridad y observabilidad antes de producir evidencia científica.

## Prerrequisitos generales

No hay dependencias técnicas globales para todas las tareas PRE; revisar cada ficha.

## Tareas

| ID | Tarea | Revisión metodológica humana |
|---|---|---|
| [PRE-01](../tasks/PRE-01.md) | Auditar la implementación P0 | No |
| [PRE-02](../tasks/PRE-02.md) | Validar entorno Windows y Docker | No |
| [PRE-03](../tasks/PRE-03.md) | Fijar fuente oficial PrepBench | Sí |
| [PRE-04](../tasks/PRE-04.md) | Verificar Gemini API y modelo | Sí |
| [PRE-05](../tasks/PRE-05.md) | Versionar contratos experimentales | No |
| [PRE-06](../tasks/PRE-06.md) | Establecer CI seguro | No |
| [PRE-07](../tasks/PRE-07.md) | Separar ambientes y datos | No |
| [PRE-08](../tasks/PRE-08.md) | Habilitar cronometraje desde el inicio | No |

## Entrega obligatoria

Toda tarea exige implementación del archivo previsto, pruebas negativas/positivas cuando corresponda, registros de comandos, evidencia en PR y resolución de bloqueos. El éxito del CI no sustituye la revisión semántica cuando el archivo de tarea tiene `human_gate=true`.

Consultar `docs/04-puertas-de-control.md` para los gates V0–V6, `planning/tasks.json` para dependencias exactas y `docs/templates/evidencia-tarea.md` para registro de salida.
