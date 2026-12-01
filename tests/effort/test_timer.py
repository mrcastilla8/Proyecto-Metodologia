from datetime import datetime, timedelta, timezone

import pytest

from tesis_exp.contracts.models import EffortEvent
from tesis_exp.effort.timer import EffortTimer, TimerStateError, active_seconds

SHA = "b" * 64


def test_timer_persists_real_event_transitions(tmp_path):
    timer = EffortTimer(tmp_path / "events.jsonl", session_id="fixture-session", actor="HUMANO", artifact_sha256=SHA)
    timer.start()
    timer.pause()
    timer.resume()
    timer.finish()
    events = [EffortEvent.model_validate_json(line) for line in (tmp_path / "events.jsonl").read_text().splitlines()]
    assert [event.event_type for event in events] == ["INICIO", "PAUSA", "REANUDACION", "FIN"]
    assert all(event.synthetic is False for event in events)


def test_timer_rejects_pause_before_start(tmp_path):
    timer = EffortTimer(tmp_path / "events.jsonl", session_id="fixture-session", actor="HUMANO", artifact_sha256=SHA)
    with pytest.raises(TimerStateError):
        timer.pause()


def test_active_seconds_uses_supplied_events_only():
    start = datetime(2026, 11, 30, 12, tzinfo=timezone.utc)
    events = [
        EffortEvent(session_id="s", event_id="1", event_type="INICIO", timestamp_utc=start, actor="HUMANO", artifact_sha256=SHA),
        EffortEvent(session_id="s", event_id="2", event_type="PAUSA", timestamp_utc=start + timedelta(seconds=10), actor="HUMANO", artifact_sha256=SHA),
        EffortEvent(session_id="s", event_id="3", event_type="REANUDACION", timestamp_utc=start + timedelta(seconds=100), actor="HUMANO", artifact_sha256=SHA),
        EffortEvent(session_id="s", event_id="4", event_type="FIN", timestamp_utc=start + timedelta(seconds=115), actor="HUMANO", artifact_sha256=SHA),
    ]
    assert active_seconds(events) == 25


def test_active_seconds_rejects_incomplete_session():
    event = EffortEvent(
        session_id="s",
        event_id="1",
        event_type="INICIO",
        timestamp_utc=datetime.now(timezone.utc),
        actor="HUMANO",
        artifact_sha256=SHA,
    )
    with pytest.raises(ValueError, match="todavía activa"):
        active_seconds([event])
