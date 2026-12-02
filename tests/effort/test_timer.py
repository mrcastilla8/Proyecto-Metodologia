import json
import multiprocessing
from datetime import datetime, timedelta, timezone

import pytest
from pydantic import ValidationError

from tesis_exp.contracts.models import EffortEvent
from tesis_exp.effort.timer import EffortTimer, TimerStateError, active_seconds

SHA = "b" * 64
START = datetime(2026, 11, 30, 12, tzinfo=timezone.utc)


def event(kind, seconds, *, session="s", actor="CPU", artifact=SHA, event_id=None, synthetic=False):
    return EffortEvent(
        session_id=session,
        event_id=event_id or f"id-{kind}-{seconds}",
        event_type=kind,
        timestamp_utc=START + timedelta(seconds=seconds),
        actor=actor,
        artifact_sha256=artifact,
        synthetic=synthetic,
    )


def write_events(path, events):
    path.write_text("".join(item.model_dump_json() + "\n" for item in events), encoding="utf-8")


def make_timer(path, *, session="s", actor="CPU", artifact=SHA, timeout=0.1, synthetic=False):
    return EffortTimer(
        path,
        session_id=session,
        actor=actor,
        artifact_sha256=artifact,
        lock_timeout=timeout,
        synthetic=synthetic,
    )


def test_timer_persists_real_event_transitions(tmp_path):
    path = tmp_path / "events.jsonl"
    timer = make_timer(path)
    timer.start()
    timer.pause()
    timer.resume()
    timer.finish()
    events = [EffortEvent.model_validate_json(line) for line in path.read_text(encoding="utf-8").splitlines()]
    assert [item.event_type for item in events] == ["INICIO", "PAUSA", "REANUDACION", "FIN"]
    assert all(item.synthetic is False for item in events)
    assert active_seconds(events) >= 0


def test_timer_rejects_transition_before_start(tmp_path):
    with pytest.raises(TimerStateError):
        make_timer(tmp_path / "events.jsonl").pause()


@pytest.mark.parametrize("method", ["start", "pause", "resume", "finish"])
def test_timer_rejects_every_transition_after_finish(tmp_path, method):
    timer = make_timer(tmp_path / "events.jsonl")
    timer.start()
    timer.finish()
    with pytest.raises(TimerStateError):
        getattr(timer, method)()


def test_timer_rejects_mixed_sessions_participants_and_artifacts(tmp_path):
    path = tmp_path / "events.jsonl"
    for stale, kwargs, match in [
        (event("INICIO", 1, session="other"), {}, "otra sesión"),
        (event("INICIO", 1, actor="AGENTE"), {}, "participantes"),
        (event("INICIO", 1, artifact="c" * 64), {}, "artefacto"),
    ]:
        write_events(path, [stale])
        with pytest.raises(TimerStateError, match=match):
            make_timer(path, **kwargs).pause()


@pytest.mark.parametrize(
    "events,match",
    [
        ([event("INICIO", 0, session="a"), event("PAUSA", 1, session="b")], "mezcla sesiones"),
        ([event("INICIO", 0), event("PAUSA", 1, actor="AGENTE")], "mezcla participantes"),
        ([event("INICIO", 0), event("PAUSA", 1, artifact="c" * 64)], "mezcla artefactos"),
        ([event("INICIO", 0, event_id="duplicate"), event("PAUSA", 1, event_id="duplicate")], "duplicado"),
        ([event("INICIO", 0), event("PAUSA", -1)], "fuera de orden"),
        ([event("INICIO", 0), event("PAUSA", 0)], "fuera de orden"),
        ([event("INICIO", 0), event("REANUDACION", 1)], "transición inválida"),
        ([event("PAUSA", 0)], "transición inválida"),
        ([event("INICIO", 0), event("PAUSA", 1), event("FIN", 2)], "transición inválida"),
        ([event("INICIO", 0), event("FIN", 1), event("REANUDACION", 2), event("FIN", 3)], "terminal después de FIN"),
    ],
)
def test_active_seconds_rejects_corrupt_event_histories(events, match):
    with pytest.raises(TimerStateError, match=match):
        active_seconds(events)


@pytest.mark.parametrize("timestamp", [datetime(2026, 11, 30), datetime(2026, 11, 30, 7, tzinfo=timezone(timedelta(hours=-5)))])
def test_effort_event_rejects_naive_or_non_utc_timestamp(timestamp):
    with pytest.raises(ValidationError, match="UTC"):
        EffortEvent(session_id="s", event_id="e", event_type="INICIO", timestamp_utc=timestamp, actor="HUMANO", artifact_sha256=SHA)


def test_active_seconds_rejects_incomplete_session_without_filling_end_time():
    with pytest.raises(ValueError, match="no se inventa hora de fin"):
        active_seconds([event("INICIO", 0)])


def test_timer_rejects_resume_after_terminal_event_when_reading_jsonl(tmp_path):
    path = tmp_path / "events.jsonl"
    write_events(path, [event("INICIO", 0), event("FIN", 1), event("REANUDACION", 2), event("FIN", 3)])
    with pytest.raises(TimerStateError, match="terminal después de FIN"):
        make_timer(path)._events()


def test_timer_rejects_transition_after_finish_from_valid_file(tmp_path):
    path = tmp_path / "events.jsonl"
    timer = make_timer(path)
    timer.start()
    timer.finish()
    with pytest.raises(TimerStateError, match="transición inválida"):
        timer.resume()


def test_active_seconds_accepts_valid_pause_and_multiple_resumes():
    events = [
        event("INICIO", 0),
        event("PAUSA", 10),
        event("REANUDACION", 20),
        event("PAUSA", 25),
        event("REANUDACION", 40),
        event("FIN", 50),
    ]
    assert active_seconds(events) == 25


def test_agent_and_cpu_effort_remain_attributed_to_their_actual_actor(tmp_path):
    for actor in ("AGENTE", "CPU"):
        timer = make_timer(tmp_path / f"{actor}.jsonl", session=actor, actor=actor)
        assert timer.start().actor == actor
        assert timer.finish().actor == actor


def test_synthetic_human_events_are_flagged_and_rejected_by_active_seconds(tmp_path):
    path = tmp_path / "synthetic_human.jsonl"
    timer = make_timer(path, session="syn-hum", actor="HUMANO", synthetic=True)
    assert timer.start().synthetic is True
    assert timer.finish().synthetic is True
    events = timer._events()
    with pytest.raises(ValueError, match="real"):
        active_seconds(events)


def test_timer_rejects_mixing_synthetic_and_real_events_on_append_and_load(tmp_path):
    path = tmp_path / "mixed_synthetic.jsonl"
    write_events(path, [event("INICIO", 0, actor="HUMANO", synthetic=False)])
    with pytest.raises(TimerStateError, match="sintéticos y reales"):
        make_timer(path, actor="HUMANO", synthetic=True).pause()

    write_events(path, [event("INICIO", 0, actor="HUMANO", synthetic=True)])
    with pytest.raises(TimerStateError, match="sintéticos y reales"):
        make_timer(path, actor="HUMANO", synthetic=False).pause()

    write_events(
        path,
        [
            event("INICIO", 0, actor="HUMANO", synthetic=False),
            event("FIN", 1, actor="HUMANO", synthetic=True),
        ],
    )
    with pytest.raises(TimerStateError, match="mezcla eventos sintéticos y reales"):
        make_timer(path, actor="HUMANO", synthetic=False)._events()


def _race_start(path, barrier, queue):
    timer = make_timer(path, timeout=2)
    barrier.wait()
    try:
        timer.start()
        queue.put("started")
    except TimerStateError:
        queue.put("rejected")


def test_concurrent_starts_cannot_corrupt_or_duplicate_session(tmp_path):
    path = tmp_path / "events.jsonl"
    barrier = multiprocessing.Barrier(2)
    queue = multiprocessing.Queue()
    processes = [multiprocessing.Process(target=_race_start, args=(path, barrier, queue)) for _ in range(2)]
    for process in processes:
        process.start()
    for process in processes:
        process.join(timeout=10)
    outcomes = [queue.get(timeout=2) for _ in processes]
    assert sorted(outcomes) == ["rejected", "started"]
    assert all(process.exitcode == 0 for process in processes)
    records = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    assert len(records) == 1
    assert records[0]["event_type"] == "INICIO"
