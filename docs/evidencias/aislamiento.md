# Diseño de fronteras y verificación de aislamiento (`PRE-07`)

- **Estado:** `COMPLETADO` (`human_gate: false`; criterios técnicos demostrados con controles reales en Docker local)
- **Fecha de verificación (UTC):** 2026-12-02
- **Módulo de configuración:** [sandbox.py](../../src/tesis_exp/execution/sandbox.py)

## 1. Diagrama de fronteras (4 espacios separados)

```mermaid
flowchart LR
  subgraph G["1. Generación (Host / API)"]
    Q["query.md (clarified)"]
    INP_G["inputs/*.csv regularizados"]
    API["Vertex AI / Agent Platform (OAuth local)"]
  end

  subgraph S["2. Sandbox SUT (Docker local secuencial)"]
    CNT["Contenedor python:3.12-alpine (--network none, --read-only, usuario no-root)"]
    M_IN["/work/inputs (:ro)"]
    M_SUT["/work/sut.py (:ro)"]
    M_RES["/work/result (:rw)"]
    TMP["/tmp (tmpfs noexec,nosuid)"]
  end

  subgraph R["3. Referencia independiente (Host protegido)"]
    C0["Referencia C0"]
    SOL["reference/solutions/"]
  end

  subgraph A["4. Adjudicación (Host protegido)"]
    GT["src/evaluate/gt/"]
    AMB["amb_kb.json"]
    WIT["Testigos y actas"]
  end

  Q --> API
  INP_G --> API
  API -->|"Código SUT congelado"| M_SUT
  INP_G -->|"Copia sin symlinks"| M_IN
  M_RES -->|"Salida tabular"| A
  R -->|"Comparación independiente"| A
```

## 2. Perfil mínimo de aislamiento reutilizable

Implementado en `SandboxConfig` y `build_docker_command` ([sandbox.py](../../src/tesis_exp/execution/sandbox.py)):

- **Red:** `--network none` (inmutable).
- **Usuario:** `--user <uid:gid>` no-root (`default_non_root_user()` usa `UID:GID` no-root del host en POSIX cuando corresponde para escribir en `/work/result` sin permisos `777`, y `65532:65532` en Windows/fallback; rechaza UID `0`, GID `0` o `root`).
- **Sistema de archivos:** `--read-only` en raíz; `/work/inputs` y `/work/sut.py` montados `:ro`; `/work/result` montado `:rw`; `/tmp` en `tmpfs` (`noexec,nosuid,size=16m`).
- **Capacidades y privilegios:** `--cap-drop ALL`, `--security-opt no-new-privileges`, `--init`, `--rm`.
- **Límites de recursos:** `--memory`, `--memory-swap`, `--cpus`, `--pids-limit 32` y **timeout externo** en `subprocess.run(..., timeout=...)` con limpieza forzada `docker rm -f <container_name>`.
- **Ejecución secuencial:** bloqueo exclusivo `FileLock` en `run_in_sandbox` (máximo 1 contenedor SUT concurrente para respetar los ~7.63 GiB de RAM del host Windows).
- **Guardas previas al montaje:** rechazo automático de symlinks, segmentos prohibidos (`gt`, `reference`, `adjudication`, `secrets`, `.git`), archivos prohibidos (`amb_kb.json`, `.env`, `docker.sock`), solapamientos con `protected_dirs` y variables sensibles (`GEMINI_API_KEY`, `*SECRET*`, `*TOKEN*`, `*KEY*`).

## 3. Pruebas automatizadas y resultados observados

Comando ejecutado: `py -3.13 -m pytest -v tests/execution` (`10 passed in 12.76s`).

| Prueba | Tipo | Qué verifica | Resultado observado |
|---|---|---|---|
| `test_sandbox_config_rejects_root_and_relaxed_flags` | Política (unit) | Rechazo de `user="0:0"`, `network="bridge"`, `read_only_root=False` | **PASS** |
| `test_build_docker_command_enforces_hardened_flags` | Política (unit) | Presencia obligatoria de flags endurecidos y montajes `:ro`/`:rw` | **PASS** |
| `test_build_docker_command_rejects_forbidden_segments_and_files` | Política (unit) | Rechazo de rutas `gt/` y archivo `amb_kb.json` | **PASS** |
| `test_build_docker_command_rejects_protected_overlap_and_forbidden_env` | Política (unit) | Rechazo de solapamiento con `protected_dirs` y `GEMINI_API_KEY` | **PASS** |
| `test_build_docker_command_rejects_symlink_in_inputs` | Política (unit) | Rechazo de symlink en `inputs/` hacia archivo externo | **PASS** |
| `test_docker_positive_control_non_root_reads_ro_and_writes_result` | Docker real | Usuario no-root (`UID:GID` del host en POSIX, `65532:65532` en Windows/fallback), lectura `/work/inputs/input.csv` y escritura `/work/result/out.csv` | **PASS** |
| `test_docker_negative_blocks_network_socket_and_readonly_fs` | Docker real | Bloqueo de `socket.connect(('1.1.1.1', 80))`, escritura en `/` y en `/work/inputs` | **PASS** |
| `test_docker_negative_blocks_host_secret_reference_creds_and_socket` | Docker real | Invisibilidad de `PRE07_SYNTHETIC_CRED`, `GEMINI_API_KEY`, `/var/run/docker.sock`, secreto sintético, referencia sintética, traversal `../` y symlink interno en `/work/result` | **PASS** |
| `test_docker_negative_rejects_pre_mount_symlink_escape` | Docker real | Bloqueo previo al montaje de symlink en `inputs/` hacia secreto sintético | **PASS** |
| `test_docker_negative_enforces_external_timeout_and_memory_limit` | Docker real | Corte por timeout externo (`2.0s`, `timed_out=True`) y fallo controlado por exceso de memoria (`180 MiB` bajo límite `64m`) | **PASS** |

## 4. Alcance y límites

- Estas pruebas utilizan exclusivamente **programas de control sintéticos** escritos para verificar aislamiento (ningún código generado por Gemini ni datos de PrepBench).
- En CI público sin daemon Docker, `tests/execution/test_sandbox_docker.py` se omite explícitamente mediante `skipif(not _docker_ready())` sin convertir omisiones en `PASS`; la verificación real queda registrada aquí sobre Docker Desktop `29.9.3`.
- No implementa todavía el motor experimental completo de `WP-05`.
