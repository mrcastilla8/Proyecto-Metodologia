"""Cronómetro append-only; solo eventos observados desde su creación."""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import uuid

from tesis_exp.contracts.models import EffortEvent


class TimerStateError(ValueError):
    """Transición de cronómetro incompatible con el historial real."""


class EffortTimer:
    def __init__(self, path: Path, *, session_id: str, actor: str, artifact_sha256: str):
        self.path = Path(path)
        self.session_id = session_id
        self.actor = actor
        self.artifact_sha256 = artifact_sha256

    def _events(self) -> list[EffortEvent]:
        if not self.path.exists():
            return []
        return [EffortEvent.model_validate_json(line) for line in self.path.read_text(encoding="utf-8").splitlines() if line]

    def _append(self, event_type: str) -> EffortEvent:
        current = self._events()
        expected = {
            None: "INICIO",
            "INICIO": "PAUSA",
            "REANUDACION": "PAUSA",
            "PAUSA": "REANUDACION",
        }
        last = current[-1].event_type if current else None
        if expected.get(last) != event_type:
            raise TimerStateError(f"transición inválida: {last!r} -> {event_type!r}")
        event = EffortEvent(
            session_id=self.session_id,
            event_id=str(uuid.uuid4()),
            event_type=event_type,
            timestamp_utc=datetime.now(timezone.utc),
            actor=self.actor,
            artifact_sha256=self.artifact_sha256,
            synthetic=False,
        )
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8", newline="\n") as handle:
            handle.write(event.model_dump_json() + "\n")
        return event

    def start(self) -> EffortEvent:
        return self._append("INICIO")

    def pause(self) -> EffortEvent:
        return self._append("PAUSA")

    def resume(self) -> EffortEvent:
        return self._append("REANUDACION")

    def finish(self) -> EffortEvent:
        current = self._events()
        last = current[-1].event_type if current else None
        if last not in ("INICIO", "REANUDACION"):
            raise TimerStateError(f"transición inválida: {last!r} -> 'FIN'")
        event = EffortEvent(
            session_id=self.session_id,
            event_id=str(uuid.uuid4()),
            event_type="FIN",
            timestamp_utc=datetime.now(timezone.utc),
            actor=self.actor,
            artifact_sha256=self.artifact_sha256,
            synthetic=False,
        )
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8", newline="\n") as handle:
            handle.write(event.model_dump_json() + "\n")
        return event


def active_seconds(events: list[EffortEvent]) -> float:
    """Calcula duración activa de eventos aportados; no crea tiempos retroactivos."""
    if not events or any(event.synthetic for event in events):
        raise ValueError("se requiere historial real no vacío")
    total = 0.0
    started: datetime | None = None
    for event in events:
        if event.event_type in ("INICIO", "REANUDACION"):
            if started is not None:
                raise ValueError("historial contiene inicio sin pausa")
            started = event.timestamp_utc
        elif event.event_type == "PAUSA":
            if started is None:
                raise ValueError("pausa sin sesión activa")
            total += (event.timestamp_utc - started).total_seconds()
            started = None
        elif event.event_type == "FIN":
            if started is None:
                raise ValueError("fin sin sesión activa")
            total += (event.timestamp_utc - started).total_seconds()
            started = None
    if started is not None:
        raise ValueError("sesión todavía activa; no se inventa hora de fin")
    return total
