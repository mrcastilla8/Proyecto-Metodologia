# Procedencia, licencias, inventario y separación de GT — PrepBench (`PRE-03`)

- **Estado:** `VALIDADO_TECNICAMENTE` (revisión metodológica humana `PENDIENTE`, `human_gate: true`)
- **Fecha de inspección (UTC):** 2026-12-02
- **Fuente oficial:** `https://github.com/TsinghuaDatabaseGroup/prepbench`

## 1. Procedencia exacta

| Campo | Valor verificado |
|---|---|
| Repositorio | `https://github.com/TsinghuaDatabaseGroup/prepbench` |
| Rama Git | `main` |
| Commit SHA (HEAD completo) | `993a3139da932e144d588f7b775d092827fc89c8` |
| Fecha del commit | `2026-07-14T11:06:59+08:00` (`docs: highlight VLDB 2026 paper`) |
| Versión de release | `v0.1.0` (`pyproject.toml`, `CITATION.cff`, `docs/DATASET.md`) |
| Fecha de release (`CITATION.cff`) | `2026-07-03` |
| Validación oficial del benchmark | `cases=306 input_tables=829 gt_cases=306 solution_cases=306 errors=0` |

## 2. Modo experimental `clarified`

- `clarified` es un **modo de workspace** de PrepBench (`MODES = ("clarified", "interactive", "workflow")` en `src/prepbench/workspaces.py`), **no una rama Git**.
- En modo `clarified`, `prepare_case_workspace` mapea `data/case_xxx/query_full.md` hacia `workspace/query.md` y expone únicamente `inputs/` y `result/`, sin simulador interactivo (`clarification_guide.md`) ni instrucciones de workflow (`workflow_prompt.md`).

## 3. Licencias y política de redistribución

- **Código del benchmark (`LICENSE`):** licencia **MIT** (`Copyright (c) 2026 PrepBench Authors`).
- **Materiales de datos (`NOTICE.md` y `data/case_links.txt`):** los 306 casos derivan de retos públicos de *Preppin' Data* (enlaces por caso en `data/case_links.txt`, años 2019 en adelante). `NOTICE.md` exige conservar la atribución de fuente y **verificar los términos de la fuente original (upstream)** antes de redistribuir materiales originales fuera del uso del benchmark.
- **Política aplicada en este repositorio:** la licencia MIT del código **no** autoriza redistribuir indiscriminadamente los CSV de entrada, salidas oficiales, GT ni soluciones de referencia en nuestro repositorio público. Por ello, `datasets/manifests/prepbench.json` registra únicamente metadatos, rutas relativas, tamaños, enlaces fuente y hashes SHA-256 (`allow_public_csv_or_gt_redistribution: false`).

## 4. Inventario y cola preliminar determinista

- Casos inspeccionados: **306** (`case_001` a `case_306`), todos con `inspection_status: "INSPECCIONADO_OK"`, `0` con limitaciones y `0` excluidos.
- Tablas de entrada: **829** archivos `.csv` verificados con tamaño > 0 y hash SHA-256.
- Disponibilidad de `query_full.md` (`clarified`): **306/306**.
- Disponibilidad de directorios GT (`src/evaluate/gt/case_xxx`) y soluciones (`reference/solutions/case_xxx`): **306/306**.
- Cola preliminar determinista (`preliminary_candidate_queue`): ordenada por `(table_count, case_id)`, sin declarar elegibilidad científica definitiva (`scientific_eligibility_declared: false`) ni seleccionar aún las 2–4 tareas piloto (`pilot_tasks_selected: false`).

## 5. Separación del GT y análisis de symlinks

### Hallazgo técnico sobre enlaces simbólicos

En el repositorio oficial de PrepBench (`src/prepbench/workspaces.py`), `prepare_case_workspace` construye `workspace/inputs/` mediante enlaces simbólicos relativos (`os.path.relpath` + `symlink_to`) hacia `data/case_xxx/inputs/*.csv`. Esto introduce dos riesgos en nuestro entorno:
1. En Windows sin privilegios de symlinks puede fallar la creación del enlace.
2. En un contenedor Docker donde solo se monta `workspace/` (para ocultar `data/case_xxx/amb_kb.json`), los symlinks relativos hacia `../../data/case_xxx/inputs/...` quedan rotos o exponen intención de acceso fuera del sandbox.

**Control adoptado:** `materialize_clarified_workspace` en `src/tesis_exp/benchmark/prepbench.py` copia `query_full.md` -> `query.md` y `inputs/*.csv` como **archivos regulares**, rechazando explícitamente cualquier symlink o ruta fuera de `inputs/`.

### Cuatro espacios separados

1. **Generador:** recibe únicamente `workspace/query.md` (desde `query_full.md`) y `workspace/inputs/*.csv` regularizados.
2. **SUT (sandbox):** recibe únicamente `workspace/inputs/` en solo lectura y `workspace/result/` controlado.
3. **Referencia:** `reference/solutions/` y referencia independiente C0 en espacio separado del generador y del SUT.
4. **Adjudicación:** `src/evaluate/gt/`, `data/case_xxx/amb_kb.json` y testigos de verdad en espacio separado.

Quedan prohibidos en el workspace del generador y del SUT: `src/evaluate/gt/`, `reference/solutions/`, `amb_kb.json` y el directorio padre completo `data/case_xxx/`.
