import json
import subprocess
import sys
import time

import pytest

from tesis_exp.contracts.models import EffortEvent
from tesis_exp.effort.cli import compute_file_sha256, main, run_cli
from tesis_exp.effort.timer import TimerStateError, active_seconds

SHA = "d" * 64


def test_cli_full_lifecycle_with_artifact_file(tmp_path):
    artifact = tmp_path / "acta.md"
    artifact.write_text("# Acta de prueba\n", encoding="utf-8")
    session_file = tmp_path / "sesion.jsonl"

    start = run_cli(
        [
            "inicio",
            "--session-file",
            str(session_file),
            "--session-id",
            "cpu-test-01",
            "--actor",
            "CPU",
            "--artifact",
            str(artifact),
            "--artifact-id",
            "PRE-04",
            "--assistance-mode",
            "HUMANO_SOLO",
        ]
    )
    assert start["event_type"] == "INICIO"
    assert start["artifact_sha256"] == compute_file_sha256(artifact)
    assert start["assistance_mode"] == "HUMANO_SOLO"
    assert start["synthetic"] is False

    time.sleep(0.002)
    paused = run_cli(["pausa", "--session-file", str(session_file)])
    assert paused["event_type"] == "PAUSA"
    assert paused["completed_intervals_seconds"] > 0

    status_paused = run_cli(["estado", "--session-file", str(session_file)])
    assert status_paused["status"] == "PAUSADA"
    assert status_paused["active_seconds"] is None
    assert status_paused["event_count"] == 2

    time.sleep(0.002)
    resumed = run_cli(["reanudacion", "--session-file", str(session_file)])
    assert resumed["event_type"] == "REANUDACION"

    time.sleep(0.002)
    finished = run_cli(["fin", "--session-file", str(session_file)])
    assert finished["event_type"] == "FIN"
    assert finished["active_seconds"] > 0

    status_done = run_cli(["estado", "--session-file", str(session_file)])
    assert status_done["status"] == "FINALIZADA"
    assert status_done["event_count"] == 4
    assert status_done["active_seconds"] == pytest.approx(finished["active_seconds"])

    events = [EffortEvent.model_validate_json(line) for line in session_file.read_text(encoding="utf-8").splitlines()]
    assert [e.event_type for e in events] == ["INICIO", "PAUSA", "REANUDACION", "FIN"]


def test_cli_rejects_mismatched_artifact_sha256(tmp_path):
    artifact = tmp_path / "doc.md"
    artifact.write_text("contenido", encoding="utf-8")
    with pytest.raises(ValueError, match="no coincide"):
        run_cli(
            [
                "inicio",
                "--session-file",
                str(tmp_path / "s.jsonl"),
                "--session-id",
                "s1",
                "--artifact",
                str(artifact),
                "--artifact-sha256",
                SHA,
                "--assistance-mode",
                "HUMANO_SOLO",
            ]
        )


def test_cli_rejects_missing_artifact_and_sha(tmp_path):
    with pytest.raises(ValueError, match="se requiere"):
        run_cli(
            [
                "inicio",
                "--session-file",
                str(tmp_path / "s.jsonl"),
                "--session-id",
                "s1",
                "--assistance-mode",
                "HUMANO_SOLO",
            ]
        )


def test_cli_rejects_pause_without_meta_or_start(tmp_path):
    with pytest.raises(ValueError, match="no existe metadata"):
        run_cli(["pausa", "--session-file", str(tmp_path / "missing.jsonl")])


def test_cli_rejects_invalid_transition_and_returns_nonzero_exit(tmp_path, capsys):
    session_file = tmp_path / "s.jsonl"
    assert (
        main(
            [
                "inicio",
                "--session-file",
                str(session_file),
                "--session-id",
                "s1",
                "--artifact-sha256",
                SHA,
                "--assistance-mode",
                "REVISION_HUMANA_PROPUESTA_IA",
                "--synthetic",
            ]
        )
        == 0
    )
    time.sleep(0.002)
    assert main(["fin", "--session-file", str(session_file)]) == 0
    rc = main(["pausa", "--session-file", str(session_file)])
    assert rc == 1
    err = json.loads(capsys.readouterr().err)
    assert "transición inválida" in err["error"]


def test_cli_rejects_corrupt_meta(tmp_path):
    session_file = tmp_path / "s.jsonl"
    meta_file = tmp_path / "s.jsonl.meta.json"
    meta_file.write_text('{"session_id": "s1", "assistance_mode": "INVALIDA"}\n', encoding="utf-8")
    with pytest.raises(ValueError, match="metadata"):
        run_cli(["estado", "--session-file", str(session_file)])


def test_cli_rejects_restarting_existing_session_with_different_meta(tmp_path):
    session_file = tmp_path / "s.jsonl"
    run_cli(
        [
            "inicio",
            "--session-file",
            str(session_file),
            "--session-id",
            "s1",
            "--artifact-sha256",
            SHA,
            "--assistance-mode",
            "HUMANO_SOLO",
            "--synthetic",
        ]
    )
    with pytest.raises(TimerStateError, match="no coincide"):
        run_cli(
            [
                "inicio",
                "--session-file",
                str(session_file),
                "--session-id",
                "s2",
                "--artifact-sha256",
                SHA,
                "--assistance-mode",
                "HUMANO_SOLO",
                "--synthetic",
            ]
        )


def test_cli_synthetic_human_session_never_counts_as_real_active_seconds(tmp_path):
    session_file = tmp_path / "syn_hum.jsonl"
    start = run_cli(
        [
            "inicio",
            "--session-file",
            str(session_file),
            "--session-id",
            "syn-h1",
            "--actor",
            "HUMANO",
            "--artifact-sha256",
            SHA,
            "--assistance-mode",
            "HUMANO_SOLO",
            "--synthetic",
        ]
    )
    assert start["synthetic"] is True
    time.sleep(0.002)
    finished = run_cli(["fin", "--session-file", str(session_file)])
    assert finished["active_seconds"] is None
    events = [EffortEvent.model_validate_json(line) for line in session_file.read_text(encoding="utf-8").splitlines()]
    assert all(e.synthetic is True for e in events)
    with pytest.raises(ValueError, match="real"):
        active_seconds(events)


def test_script_wrapper_and_module_entrypoint_run_status(tmp_path):
    session_file = tmp_path / "mod.jsonl"
    run_cli(
        [
            "inicio",
            "--session-file",
            str(session_file),
            "--session-id",
            "mod-1",
            "--artifact-sha256",
            SHA,
            "--assistance-mode",
            "ASISTIDO_IA",
            "--synthetic",
        ]
    )
    proc = subprocess.run(
        [sys.executable, "scripts/effort_timer.py", "estado", "--session-file", str(session_file)],
        capture_output=True,
        text=True,
        check=True,
    )
    payload = json.loads(proc.stdout)
    assert payload["status"] == "ACTIVA"
    assert payload["assistance_mode"] == "ASISTIDO_IA"
