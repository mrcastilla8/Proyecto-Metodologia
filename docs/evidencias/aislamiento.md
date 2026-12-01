# Evidencia PRE-07 — smoke test de perfil Docker

- Estado: `IMPLEMENTADO_SIN_VALIDAR`; validación técnica completa del runner: pendiente.
- Host observado: Docker Desktop 29.9.3, daemon Linux `x86_64`, 16 CPUs y aproximadamente 3.64 GiB reportados.
- Imagen: `python:3.12-alpine`, descargada de Docker Hub para el control, sin incorporarla al repositorio.
- Argumentos: `--network none --read-only --cap-drop ALL --security-opt no-new-privileges --pids-limit 32 --memory 128m --cpus 0.5 --tmpfs /tmp:rw,noexec,nosuid,size=8m --user 65532:65532`.
- Prueba negativa de red a `1.1.1.1:80`: falló con `Network unreachable`, salida 1; esperado.
- Prueba de usuario: el control reportó UID 65532.
- Prueba de rutas: el contenedor no recibió mounts del workspace; `/reference` no existe.
- La prueba no montó ni intentó leer credenciales o datos GT reales. Por tanto no certifica aislamiento de GT/secretos en el diseño final.
- No se ejecutó ningún programa generado por LLM.
