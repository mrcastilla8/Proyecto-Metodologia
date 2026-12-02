# Preflight de entorno Windows y Docker (`PRE-02`)

- **Estado:** `COMPLETADO` (validación técnica de entorno local; **no** sustituye el sandbox productivo de `PRE-07` ni `WP-05-T04`).
- **Fecha de ejecución (UTC):** 2026-12-02

## Versiones y recursos observados

| Recurso | Comando PowerShell | Valor observado |
|---|---|---|
| Sistema operativo | `Get-CimInstance Win32_OperatingSystem \| Select-Object Caption, Version` | Microsoft Windows 11 Home Single Language (`10.0.26300`) |
| Python | `python --version` | `Python 3.13.7` |
| Pydantic / Pandas | `python -c "import pydantic, pandas; print(pydantic.__version__, pandas.__version__)"` | `pydantic: 2.13.4`, `pandas: 2.3.3` |
| Docker Engine / CLI | `docker --version` y `docker info` | Docker Desktop `29.9.3` (`build 5457199`), daemon Linux `x86_64`, kernel `6.6.87.2-microsoft-standard-WSL2`, `16` CPUs, `3.639 GiB` memoria asignada al daemon |
| WSL2 | `wsl -l -v` | `Ubuntu` (Stopped, v2), `docker-desktop` (Stopped, v2; daemon accesible vía `npipe:////./pipe/docker_cli`) |
| Memoria RAM del host | `Get-CimInstance Win32_OperatingSystem \| Select-Object TotalVisibleMemorySize, FreePhysicalMemory` | Total: `8000364` KiB (~7.63 GiB); Libre al momento de la prueba: `725704` KiB (~0.69 GiB) |
| Disco (`C:`) | `Get-PSDrive C \| Select-Object Used, Free` | Usado: `434779533312` B (~404.92 GiB); Libre: `47632867328` B (~44.36 GiB) |

## Pruebas de control en contenedor (`python:3.12-alpine`)

Perfil aplicado en todas las pruebas:

```powershell
--rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges --pids-limit 32 --memory 128m --cpus 0.5 --tmpfs /tmp:rw,noexec,nosuid,size=8m --user 65532:65532
```

### 1. Control positivo de ejecución, usuario no-root y ausencia de secreto `GEMINI_API_KEY`

Comando:

```powershell
docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges --pids-limit 32 --memory 128m --cpus 0.5 --tmpfs /tmp:rw,noexec,nosuid,size=8m --user 65532:65532 python:3.12-alpine python -c "import os; print('uid:', os.getuid(), 'gid:', os.getgid(), 'has_gemini_key:', 'GEMINI_API_KEY' in os.environ)"
```

Resultado: **PASS** (exit code `0`)

```text
uid: 65532 gid: 65532 has_gemini_key: False
```

### 2. Control negativo de red (`--network none`)

Comando:

```powershell
docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges --pids-limit 32 --memory 128m --cpus 0.5 --tmpfs /tmp:rw,noexec,nosuid,size=8m --user 65532:65532 python:3.12-alpine python -c "import socket; s=socket.socket(); s.settimeout(1); s.connect(('1.1.1.1', 80))"
```

Resultado: **PASS** (bloqueo esperado, exit code `1`)

```text
OSError: [Errno 101] Network unreachable
```

### 3. Control negativo de sistema de archivos en solo lectura (`--read-only`)

Comando:

```powershell
docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges --pids-limit 32 --memory 128m --cpus 0.5 --tmpfs /tmp:rw,noexec,nosuid,size=8m --user 65532:65532 python:3.12-alpine python -c "open('/test_ro.txt', 'w').write('x')"
```

Resultado: **PASS** (bloqueo esperado, exit code `1`)

```text
OSError: [Errno 30] Read-only file system: '/test_ro.txt'
```

## Limitaciones reales

- Esta validación comprueba disponibilidad del entorno Windows/Docker y el perfil básico de contenedor sin red, sin privilegios y con raíz en solo lectura.
- No utiliza secretos reales, ground truth, datos de PrepBench ni programas generados por LLM.
- No reemplaza el diseño, montajes ni pruebas de aislamiento productivas requeridas por `PRE-07` y `WP-05-T04`.
- La memoria física libre del host observada (`~0.69 GiB` libres sobre `7.63 GiB` totales) es ajustada para cargas simultáneas pesadas con Docker Desktop.
