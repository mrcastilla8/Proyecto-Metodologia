"""Interfaz CLI mínima sobre EffortTimer para sesiones humanas reales."""
from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
import sys
from typing import Sequence

from tesis_exp.contracts.models import EffortEvent, SHA256_RE
from tesis_exp.effort.timer import EffortTimer, TimerStateError, active_seconds

ASSISTANCE_MODES = (
    "HUMANO_SOLO",
    "ASISTIDO_IA",
    "REVISION_HUMANA_PROPUESTA_IA",
)


def compute_file_sha256(path: Path) -> str:
    """Calcula SHA-256 de un archivo local para vincular la sesión al artefacto."""
    resolved = Path(path)
    if not resolved.is_file():
        raise ValueError(f"artefacto no encontrado: {resolved}")
    digest = hashlib.sha256()
    with resolved.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _meta_path(session_file: Path) -> Path:
    return session_file.with_name(session_file.name + ".meta.json")


def _resolve_artifact_sha256(artifact: str | None, artifact_sha256: str | None) -> str:
    computed = compute_file_sha256(Path(artifact)) if artifact else None
    if artifact_sha256 and not SHA256_RE.fullmatch(artifact_sha256):
        raise ValueError("artifact_sha256 debe tener 64 caracteres hexadecimales")
    if computed and artifact_sha256 and computed != artifact_sha256:
        raise ValueError("artifact_sha256 no coincide con el hash real del archivo")
    resolved = computed or artifact_sha256
    if not resolved:
        raise ValueError("se requiere --artifact o --artifact-sha256")
    return resolved


def _load_meta(session_file: Path) -> dict[str, object]:
    meta_file = _meta_path(session_file)
    if not meta_file.is_file():
        raise ValueError(f"no existe metadata de sesión en {meta_file}")
    try:
        data = json.loads(meta_file.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ValueError(f"metadata de sesión inválida en {meta_file}: {exc}") from exc
    required = ("session_id", "actor", "artifact_id", "artifact_sha256", "assistance_mode")
    if not isinstance(data, dict) or any(not isinstance(data.get(k), str) or not data.get(k) for k in required):
        raise ValueError("metadata de sesión incompleta o corrupta")
    if data["assistance_mode"] not in ASSISTANCE_MODES:
        raise ValueError(f"assistance_mode inválido en metadata: {data['assistance_mode']}")
    if "synthetic" in data and not isinstance(data["synthetic"], bool):
        raise ValueError("synthetic en metadata debe ser booleano")
    data.setdefault("synthetic", False)
    return data


def _save_meta(session_file: Path, meta: dict[str, object]) -> None:
    meta_file = _meta_path(session_file)
    if meta_file.exists():
        existing = _load_meta(session_file)
        if existing != meta:
            raise TimerStateError("la metadata de sesión ya existe y no coincide con los parámetros recibidos")
        return
    meta_file.parent.mkdir(parents=True, exist_ok=True)
    with meta_file.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(meta, indent=2, ensure_ascii=False) + "\n")


def _completed_intervals_seconds(events: list[EffortEvent]) -> float:
    """Suma únicamente intervalos cerrados (INICIO/REANUDACION -> PAUSA/FIN) sin inventar FIN."""
    total = 0.0
    started: datetime | None = None
    for event in events:
        if event.event_type in ("INICIO", "REANUDACION"):
            started = event.timestamp_utc
        elif event.event_type in ("PAUSA", "FIN") and started is not None:
            total += (event.timestamp_utc - started).total_seconds()
            started = None
    return total


def _session_status(events: list[EffortEvent]) -> str:
    if not events:
        return "SIN_INICIAR"
    last = events[-1].event_type
    if last in ("INICIO", "REANUDACION"):
        return "ACTIVA"
    if last == "PAUSA":
        return "PAUSADA"
    return "FINALIZADA"


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m tesis_exp.effort",
        description="Cronómetro prospectivo JSONL sobre EffortTimer (PRE-08).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_start = sub.add_parser("inicio", aliases=["start"], help="Iniciar una sesión real.")
    p_start.add_argument("--session-file", required=True, type=Path, help="Archivo JSONL de eventos.")
    p_start.add_argument("--session-id", required=True, help="Identificador único de la sesión.")
    p_start.add_argument("--actor", default="HUMANO", choices=("HUMANO", "AGENTE", "CPU"))
    p_start.add_argument("--artifact", help="Ruta al artefacto revisado (calcula SHA-256).")
    p_start.add_argument("--artifact-sha256", help="SHA-256 explícito del artefacto.")
    p_start.add_argument("--artifact-id", help="Identificador legible del artefacto (p. ej. PRE-04).")
    p_start.add_argument(
        "--assistance-mode",
        required=True,
        choices=ASSISTANCE_MODES,
        help="Modalidad de asistencia declarada.",
    )
    p_start.add_argument(
        "--synthetic",
        action="store_true",
        help="Marca la sesión como sintética (solo pruebas; excluida de active_seconds).",
    )

    for name, aliases, help_text in (
        ("pausa", ["pause"], "Pausar sesión activa."),
        ("reanudacion", ["resume"], "Reanudar sesión pausada."),
        ("fin", ["finish"], "Finalizar sesión y calcular duración activa."),
        ("estado", ["status"], "Consultar estado y duración acumulada."),
    ):
        p_cmd = sub.add_parser(name, aliases=aliases, help=help_text)
        p_cmd.add_argument("--session-file", required=True, type=Path, help="Archivo JSONL de eventos.")

    return parser


def run_cli(argv: Sequence[str] | None = None) -> dict[str, object]:
    """Ejecuta un subcomando del cronómetro y devuelve el resumen estructurado."""
    args = _build_parser().parse_args(list(argv) if argv is not None else None)
    session_file: Path = args.session_file

    if args.command in ("inicio", "start"):
        artifact_sha256 = _resolve_artifact_sha256(args.artifact, args.artifact_sha256)
        artifact_id = args.artifact_id or args.artifact or args.session_id
        meta: dict[str, object] = {
            "session_id": args.session_id,
            "actor": args.actor,
            "artifact_id": artifact_id,
            "artifact_sha256": artifact_sha256,
            "assistance_mode": args.assistance_mode,
            "synthetic": bool(args.synthetic),
        }
        timer = EffortTimer(
            session_file,
            session_id=str(meta["session_id"]),
            actor=str(meta["actor"]),
            artifact_sha256=str(meta["artifact_sha256"]),
            synthetic=bool(meta["synthetic"]),
        )
        _save_meta(session_file, meta)
        event = timer.start()
        return {
            "command": "INICIO",
            "session_file": str(session_file),
            "meta_file": str(_meta_path(session_file)),
            **meta,
            "event_id": event.event_id,
            "event_type": event.event_type,
            "timestamp_utc": event.timestamp_utc.isoformat(),
            "synthetic": event.synthetic,
        }

    meta = _load_meta(session_file)
    timer = EffortTimer(
        session_file,
        session_id=str(meta["session_id"]),
        actor=str(meta["actor"]),
        artifact_sha256=str(meta["artifact_sha256"]),
        synthetic=bool(meta.get("synthetic", False)),
    )

    if args.command in ("pausa", "pause"):
        event = timer.pause()
        events = timer._events()
        return {
            "command": "PAUSA",
            "session_file": str(session_file),
            **meta,
            "event_id": event.event_id,
            "event_type": event.event_type,
            "timestamp_utc": event.timestamp_utc.isoformat(),
            "completed_intervals_seconds": _completed_intervals_seconds(events),
        }

    if args.command in ("reanudacion", "resume"):
        event = timer.resume()
        return {
            "command": "REANUDACION",
            "session_file": str(session_file),
            **meta,
            "event_id": event.event_id,
            "event_type": event.event_type,
            "timestamp_utc": event.timestamp_utc.isoformat(),
        }

    if args.command in ("fin", "finish"):
        event = timer.finish()
        events = timer._events()
        is_synthetic = any(e.synthetic for e in events)
        return {
            "command": "FIN",
            "session_file": str(session_file),
            **meta,
            "event_id": event.event_id,
            "event_type": event.event_type,
            "timestamp_utc": event.timestamp_utc.isoformat(),
            "active_seconds": None if is_synthetic else active_seconds(events),
        }

    events = timer._events()
    status = _session_status(events)
    is_synthetic = any(e.synthetic for e in events)
    final_active = active_seconds(events) if (status == "FINALIZADA" and not is_synthetic) else None
    return {
        "command": "ESTADO",
        "session_file": str(session_file),
        **meta,
        "status": status,
        "event_count": len(events),
        "completed_intervals_seconds": _completed_intervals_seconds(events),
        "active_seconds": final_active,
    }


def main(argv: Sequence[str] | None = None) -> int:
    try:
        result = run_cli(argv)
    except (TimerStateError, ValueError, OSError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
