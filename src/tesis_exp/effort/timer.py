"""Registro JSONL append-only con exclusión entre procesos y transiciones estrictas."""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timezone
import os
from pathlib import Path
import uuid

from filelock import FileLock, Timeout

from tesis_exp.contracts.models import EffortEvent


class TimerStateError(ValueError):
    """Historial inválido o transición incompatible con la sesión."""


class EffortTimer:
    def __init__(
        self,
        path: Path,
        *,
        session_id: str,
        actor: str,
        artifact_sha256: str,
        lock_timeout: float = 5.0,
        synthetic: bool = False,
    ):
        if actor not in {"HUMANO", "AGENTE", "CPU"}:
            raise ValueError("actor debe ser HUMANO, AGENTE o CPU")
        self.path = Path(path)
        self.session_id = session_id
        self.actor = actor
        self.artifact_sha256 = artifact_sha256
        self.lock_timeout = lock_timeout
        self.synthetic = bool(synthetic)
        self.lock_path = self.path.with_name(self.path.name + ".lock")

    @contextmanager
    def _locked(self):
        try:
            with FileLock(str(self.lock_path), timeout=self.lock_timeout):
                yield
        except Timeout as exc:
            raise TimerStateError("no se pudo adquirir bloqueo exclusivo del historial") from exc

    def _events_unlocked(self) -> list[EffortEvent]:
        if not self.path.exists():
            return []
        try:
            lines = self.path.read_text(encoding="utf-8").splitlines()
            events = [EffortEvent.model_validate_json(line) for line in lines if line]
        except (OSError, ValueError) as exc:
            raise TimerStateError("historial JSONL inválido o truncado; no se modifica") from exc
        _validate_history(events)
        return events

    def _events(self) -> list[EffortEvent]:
        with self._locked():
            return self._events_unlocked()

    def _append(self, event_type: str) -> EffortEvent:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._locked():
            current = self._events_unlocked()
            if current:
                _assert_same_session(current, self.session_id, self.actor, self.artifact_sha256, self.synthetic)
            last_type = current[-1].event_type if current else None
            allowed = {
                None: {"INICIO"},
                "INICIO": {"PAUSA", "FIN"},
                "PAUSA": {"REANUDACION"},
                "REANUDACION": {"PAUSA", "FIN"},
                "FIN": set(),
            }
            if event_type not in allowed[last_type]:
                raise TimerStateError(f"transición inválida: {last_type!r} -> {event_type!r}")
            now = datetime.now(timezone.utc)
            if current and now <= current[-1].timestamp_utc:
                raise TimerStateError("reloj no avanza; no se registra intervalo negativo o de duración cero")
            event = EffortEvent(
                session_id=self.session_id,
                event_id=str(uuid.uuid4()),
                event_type=event_type,
                timestamp_utc=now,
                actor=self.actor,
                artifact_sha256=self.artifact_sha256,
                synthetic=self.synthetic,
            )
            _validate_history([*current, event])
            payload = (event.model_dump_json() + "\n").encode("utf-8")
            fd = os.open(self.path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
            try:
                written = os.write(fd, payload)
                if written != len(payload):
                    raise OSError("escritura parcial del evento JSONL")
                os.fsync(fd)
            finally:
                os.close(fd)
            return event

    def start(self) -> EffortEvent:
        return self._append("INICIO")

    def pause(self) -> EffortEvent:
        return self._append("PAUSA")

    def resume(self) -> EffortEvent:
        return self._append("REANUDACION")

    def finish(self) -> EffortEvent:
        return self._append("FIN")


def _assert_same_session(
    events: list[EffortEvent],
    session_id: str,
    actor: str,
    artifact_sha256: str,
    synthetic: bool = False,
) -> None:
    if any(event.session_id != session_id for event in events):
        raise TimerStateError("el historial contiene eventos de otra sesión")
    if any(event.actor != actor for event in events):
        raise TimerStateError("la sesión no puede mezclar participantes o fuentes de tiempo")
    if any(event.artifact_sha256 != artifact_sha256 for event in events):
        raise TimerStateError("el artefacto asociado cambió durante la sesión")
    if any(event.synthetic != synthetic for event in events):
        raise TimerStateError("la sesión no puede mezclar eventos sintéticos y reales")


def _validate_history(events: list[EffortEvent]) -> None:
    """Valida identidad, orden y terminalidad de una única sesión del JSONL."""
    if not events:
        return
    session_ids = {event.session_id for event in events}
    actors = {event.actor for event in events}
    artifacts = {event.artifact_sha256 for event in events}
    synthetics = {event.synthetic for event in events}
    event_ids = [event.event_id for event in events]
    if len(session_ids) != 1:
        raise TimerStateError("historial mezcla sesiones")
    if len(actors) != 1:
        raise TimerStateError("historial mezcla participantes o fuentes de tiempo")
    if len(artifacts) != 1:
        raise TimerStateError("historial mezcla artefactos")
    if len(synthetics) != 1:
        raise TimerStateError("historial mezcla eventos sintéticos y reales")
    if len(event_ids) != len(set(event_ids)):
        raise TimerStateError("identificador de evento duplicado")
    active = False
    previous: datetime | None = None
    finished = False
    for event in events:
        if finished:
            raise TimerStateError("la sesión es terminal después de FIN; no se permiten eventos posteriores")
        timestamp = event.timestamp_utc
        if timestamp.tzinfo is None or timestamp.utcoffset() is None or timestamp.utcoffset().total_seconds() != 0:
            raise TimerStateError("timestamp fuera de UTC")
        if previous is not None and timestamp <= previous:
            raise TimerStateError("eventos fuera de orden o intervalo no positivo")
        allowed = {
            "INICIO": not active and previous is None,
            "PAUSA": active,
            "REANUDACION": not active and previous is not None,
            "FIN": active,
        }
        if not allowed[event.event_type]:
            raise TimerStateError(f"transición inválida en historial: {event.event_type}")
        if event.event_type in ("INICIO", "REANUDACION"):
            active = True
        elif event.event_type in ("PAUSA", "FIN"):
            active = False
            finished = event.event_type == "FIN"
        previous = timestamp


def active_seconds(events: list[EffortEvent]) -> float:
    """Calcula solo intervalos observados; no cierra ni completa sesiones abiertas."""
    if not events or any(event.synthetic for event in events):
        raise ValueError("se requiere historial real no vacío")
    _validate_history(events)
    total = 0.0
    started: datetime | None = None
    for event in events:
        if event.event_type in ("INICIO", "REANUDACION"):
            started = event.timestamp_utc
        elif event.event_type in ("PAUSA", "FIN"):
            if started is None:
                raise TimerStateError("intervalo de cierre sin inicio")
            total += (event.timestamp_utc - started).total_seconds()
            started = None
    if started is not None:
        raise ValueError("sesión todavía activa; no se inventa hora de fin")
    return total
