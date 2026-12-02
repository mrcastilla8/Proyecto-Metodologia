"""Configuración, validación de fronteras y ejecución secuencial en sandbox Docker (PRE-07)."""
from __future__ import annotations

from pathlib import Path
import os
import subprocess
import time
from typing import Literal
import uuid

from filelock import FileLock
from pydantic import Field, field_validator

from tesis_exp.contracts.models import StrictRecord

FORBIDDEN_MOUNT_SEGMENTS = frozenset(
    {
        "gt",
        "reference",
        "adjudication",
        "adjudicacion",
        "referencia",
        "secrets",
        ".git",
    }
)
FORBIDDEN_MOUNT_NAMES = frozenset({"amb_kb.json", ".env", "docker.sock"})
FORBIDDEN_ENV_KEYS = frozenset({"GEMINI_API_KEY", "GOOGLE_API_KEY", "GOOGLE_APPLICATION_CREDENTIALS"})


def default_non_root_user() -> str:
    """Devuelve UID:GID no-root del host en POSIX para escribir en output_dir sin permisos amplios; 65532:65532 en Windows/root."""
    getuid = getattr(os, "getuid", None)
    getgid = getattr(os, "getgid", None)
    if callable(getuid) and callable(getgid):
        uid = int(getuid())
        gid = int(getgid())
        if uid != 0 and gid != 0:
            return f"{uid}:{gid}"
    return "65532:65532"


class SandboxSecurityError(ValueError):
    """Violación de frontera de aislamiento o montaje prohibido."""


class SandboxConfig(StrictRecord):
    image: str = Field(default="python:3.12-alpine", min_length=1)
    memory_limit: str = Field(default="128m", min_length=2)
    cpus: float = Field(default=0.5, gt=0, le=2.0)
    pids_limit: int = Field(default=32, ge=8, le=256)
    timeout_seconds: float = Field(default=15.0, gt=0, le=120.0)
    tmpfs_size: str = Field(default="16m", min_length=2)
    user: str = Field(default_factory=default_non_root_user, min_length=3)
    network: Literal["none"] = "none"
    read_only_root: Literal[True] = True
    drop_all_caps: Literal[True] = True
    no_new_privileges: Literal[True] = True
    sequential_only: Literal[True] = True

    @field_validator("user")
    @classmethod
    def non_root_user(cls, value: str) -> str:
        parts = value.split(":")
        if value == "0" or value.startswith("root") or any(p in ("0", "root") for p in parts):
            raise SandboxSecurityError("el sandbox prohíbe ejecutar como root o gid 0")
        return value


class SandboxRunResult(StrictRecord):
    container_name: str
    exit_code: int | None
    timed_out: bool
    duration_ms: float
    stdout: str
    stderr: str
    command: list[str]


def _assert_safe_host_dir(path: Path, *, label: str, forbidden_roots: tuple[Path, ...] = ()) -> Path:
    if path.is_symlink():
        raise SandboxSecurityError(f"{label} no puede ser symlink: {path}")
    resolved = path.resolve()
    if not resolved.is_dir():
        raise SandboxSecurityError(f"{label} debe ser un directorio existente: {resolved}")
    lower_parts = {part.lower() for part in resolved.parts}
    if FORBIDDEN_MOUNT_SEGMENTS & lower_parts:
        raise SandboxSecurityError(f"{label} contiene segmento prohibido: {resolved}")
    for root in forbidden_roots:
        r_root = root.resolve()
        if resolved == r_root or resolved.is_relative_to(r_root) or r_root.is_relative_to(resolved):
            raise SandboxSecurityError(f"{label} se solapa con frontera protegida {r_root}")
    for item in resolved.rglob("*"):
        if item.is_symlink():
            raise SandboxSecurityError(f"se prohíbe symlink dentro de {label}: {item}")
        if item.name.lower() in FORBIDDEN_MOUNT_NAMES:
            raise SandboxSecurityError(f"archivo prohibido en {label}: {item.name}")
    return resolved


def _assert_safe_sut_file(path: Path) -> Path:
    if path.is_symlink():
        raise SandboxSecurityError(f"sut_script no puede ser symlink: {path}")
    resolved = path.resolve()
    if not resolved.is_file():
        raise SandboxSecurityError(f"sut_script no existe: {resolved}")
    return resolved


def build_docker_command(
    *,
    config: SandboxConfig,
    inputs_dir: Path,
    output_dir: Path,
    sut_script: Path,
    container_name: str,
    protected_dirs: tuple[Path, ...] = (),
    extra_env: dict[str, str] | None = None,
) -> list[str]:
    """Construye comando Docker restringido validando fronteras, symlinks y entorno."""
    safe_inputs = _assert_safe_host_dir(inputs_dir, label="inputs_dir", forbidden_roots=protected_dirs)
    safe_output = _assert_safe_host_dir(
        output_dir,
        label="output_dir",
        forbidden_roots=(*protected_dirs, safe_inputs),
    )
    safe_sut = _assert_safe_sut_file(sut_script)
    for root in protected_dirs:
        if safe_sut.is_relative_to(root.resolve()):
            raise SandboxSecurityError("sut_script no puede residir dentro de frontera protegida")

    env_flags: list[str] = [
        "-e",
        "PYTHONDONTWRITEBYTECODE=1",
        "-e",
        "HOME=/tmp",
    ]
    if extra_env:
        for key, val in extra_env.items():
            upper = key.upper()
            if upper in FORBIDDEN_ENV_KEYS or any(tok in upper for tok in ("SECRET", "TOKEN", "PASSWORD", "KEY")):
                raise SandboxSecurityError(f"variable de entorno prohibida en sandbox: {key}")
            env_flags.extend(["-e", f"{key}={val}"])

    return [
        "docker",
        "run",
        "--rm",
        "--init",
        "--name",
        container_name,
        "--network",
        config.network,
        "--read-only",
        "--cap-drop",
        "ALL",
        "--security-opt",
        "no-new-privileges",
        "--pids-limit",
        str(config.pids_limit),
        "--memory",
        config.memory_limit,
        "--memory-swap",
        config.memory_limit,
        "--cpus",
        str(config.cpus),
        "--tmpfs",
        f"/tmp:rw,noexec,nosuid,size={config.tmpfs_size}",
        "--user",
        config.user,
        "-v",
        f"{safe_inputs}:/work/inputs:ro",
        "-v",
        f"{safe_sut}:/work/sut.py:ro",
        "-v",
        f"{safe_output}:/work/result:rw",
        "-w",
        "/work",
        *env_flags,
        config.image,
        "python",
        "/work/sut.py",
    ]


def run_in_sandbox(
    *,
    config: SandboxConfig,
    inputs_dir: Path,
    output_dir: Path,
    sut_script: Path,
    lock_path: Path,
    protected_dirs: tuple[Path, ...] = (),
    extra_env: dict[str, str] | None = None,
) -> SandboxRunResult:
    """Ejecuta un SUT de forma estrictamente secuencial bajo límites y timeout externo."""
    container_name = f"tesis-sandbox-{uuid.uuid4().hex[:12]}"
    cmd = build_docker_command(
        config=config,
        inputs_dir=inputs_dir,
        output_dir=output_dir,
        sut_script=sut_script,
        container_name=container_name,
        protected_dirs=protected_dirs,
        extra_env=extra_env,
    )
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    with FileLock(str(lock_path), timeout=max(30.0, config.timeout_seconds + 10.0)):
        started = time.perf_counter()
        try:
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=config.timeout_seconds,
                check=False,
            )
            elapsed_ms = (time.perf_counter() - started) * 1000.0
            return SandboxRunResult(
                container_name=container_name,
                exit_code=proc.returncode,
                timed_out=False,
                duration_ms=round(elapsed_ms, 2),
                stdout=proc.stdout,
                stderr=proc.stderr,
                command=cmd,
            )
        except subprocess.TimeoutExpired as exc:
            elapsed_ms = (time.perf_counter() - started) * 1000.0
            subprocess.run(["docker", "rm", "-f", container_name], capture_output=True, text=True, check=False)
            out = exc.stdout.decode("utf-8", errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
            err = exc.stderr.decode("utf-8", errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
            return SandboxRunResult(
                container_name=container_name,
                exit_code=None,
                timed_out=True,
                duration_ms=round(elapsed_ms, 2),
                stdout=out,
                stderr=err,
                command=cmd,
            )
