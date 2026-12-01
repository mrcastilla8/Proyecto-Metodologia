from datetime import datetime, timedelta, timezone

import pytest
from pydantic import ValidationError

from tesis_exp.contracts.models import (
    AdjudicationRecord,
    EvidenceManifest,
    ExecutionResult,
    ExperimentRun,
    GenerationRecord,
    MRSpec,
    SUTManifest,
    TaskSpec,
)

SHA = "a" * 64
COMMIT = "b" * 40
NOW = datetime(2026, 11, 30, 12, tzinfo=timezone.utc)


def task_data(**overrides):
    return {
        "task_id": "fixture-task",
        "benchmark_commit": COMMIT,
        "benchmark_manifest_sha256": SHA,
        "query_source_sha256": SHA,
        "inputs": ["fixture/input.csv"],
        "output_policy": {"synthetic_fixture": True},
        "domain": "fixture-only",
        **overrides,
    }


def test_task_spec_separates_git_commit_from_sha256():
    task = TaskSpec(**task_data())
    assert task.benchmark_commit == COMMIT
    assert task.benchmark_manifest_sha256 == SHA
    assert task.human_review == "PENDIENTE"


@pytest.mark.parametrize("commit", ["", "a" * 39, "g" * 40, "a" * 64 + "a"])
def test_task_spec_rejects_invalid_or_abbreviated_commit(commit):
    with pytest.raises(ValidationError):
        TaskSpec(**task_data(benchmark_commit=commit))


@pytest.mark.parametrize("field", ["benchmark_manifest_sha256", "query_source_sha256"])
@pytest.mark.parametrize("value", ["", "abc", "g" * 64])
def test_task_spec_rejects_missing_or_invalid_file_hash(field, value):
    with pytest.raises(ValidationError):
        TaskSpec(**task_data(**{field: value}))


def test_sha256_commit_format_is_allowed_without_claiming_real_source():
    assert TaskSpec(**task_data(benchmark_commit="c" * 64)).benchmark_commit == "c" * 64


def test_mr_is_pending_until_human_review():
    mr = MRSpec(
        mr_id="MR-fixture",
        task_id="fixture-task",
        precondition="fixture-only",
        transformation="identity",
        relation="outputs equal",
        domain="fixture-only",
    )
    assert mr.validation_state == "PENDIENTE"


def test_mr_cannot_be_marked_approved_without_evidence():
    with pytest.raises(ValidationError, match="requiere evidencia"):
        MRSpec(
            mr_id="MR-fixture",
            task_id="fixture-task",
            precondition="fixture-only",
            transformation="identity",
            relation="outputs equal",
            domain="fixture-only",
            validation_state="APROBADO",
        )


@pytest.mark.parametrize("timestamp", [datetime(2026, 11, 30), datetime(2026, 11, 30, 7, tzinfo=timezone(timedelta(hours=-5)))])
def test_sut_manifest_rejects_naive_or_non_utc_timestamp(timestamp):
    with pytest.raises(ValidationError):
        SUTManifest(sut_id="s", task_id="t", source_sha256=SHA, frozen_at_utc=timestamp)


def test_sut_manifest_requires_sha256():
    with pytest.raises(ValidationError):
        SUTManifest(sut_id="s", task_id="t", source_sha256="short", frozen_at_utc=NOW)


def test_generation_requires_resolved_model_and_response_on_success():
    with pytest.raises(ValidationError):
        GenerationRecord(
            generation_id="fixture-generation", task_id="fixture-task", model_requested="fixture-model",
            prompt_sha256=SHA, timestamp_utc=NOW, attempt_index=1, status="EXITO", api_invocation_made=True,
        )


def test_generation_error_requires_actual_attempt():
    with pytest.raises(ValidationError, match="efectivamente intentada"):
        GenerationRecord(
            generation_id="g", task_id="t", model_requested="m", prompt_sha256=SHA, timestamp_utc=NOW,
            attempt_index=1, status="ERROR", api_invocation_made=False,
        )


def test_execution_result_requires_invocation_attempt():
    with pytest.raises(ValidationError, match="efectivamente intentada"):
        ExecutionResult(execution_id="e", sut_id="s", status="ERROR_TECNICO", invocation_attempted=False)


def test_adjudication_requires_evidence_hash_and_reviewer():
    with pytest.raises(ValidationError):
        AdjudicationRecord(
            sut_id="fixture-sut", label="DEFECTO_CONFIRMADO", evidence_sha256="", reviewer_id="researcher",
            reviewed_at_utc=NOW, decision="APROBADO",
        )


def test_adjudication_distinguishes_finding_from_mr_approval():
    with pytest.raises(ValidationError, match="no es aprobación de MR"):
        AdjudicationRecord(
            sut_id="s", label="DEFECTO_CONFIRMADO", evidence_sha256=SHA, reviewer_id="human",
            reviewed_at_utc=NOW, decision="RESTRINGIDO",
        )


def test_experiment_run_rejects_zero_calls_when_complete():
    with pytest.raises(ValidationError, match="al menos una invocación"):
        ExperimentRun(run_id="r", sut_sha256=SHA, plan_sha256=SHA, arm="A", planned_budget=8, attempted_invocations=0, status="COMPLETO")


@pytest.mark.parametrize("attempted,status", [(7, "COMPLETO"), (9, "COMPLETO"), (8, "INCOMPLETO"), (0, "INCOMPARABLE"), (9, "INCOMPARABLE")])
def test_experiment_run_rejects_inconsistent_budget(attempted, status):
    with pytest.raises(ValidationError):
        ExperimentRun(run_id="r", sut_sha256=SHA, plan_sha256=SHA, arm="A", planned_budget=8, attempted_invocations=attempted, status=status)


def test_experiment_run_accepts_exact_completed_budget():
    run = ExperimentRun(run_id="r", sut_sha256=SHA, plan_sha256=SHA, arm="A+B", planned_budget=8, attempted_invocations=8, status="COMPLETO")
    assert run.status == "COMPLETO"


def test_evidence_manifest_cannot_conflate_technical_completion_and_pending_methodology():
    with pytest.raises(ValidationError, match="estado metodológico explícito"):
        EvidenceManifest(
            evidence_id="e", task_id="t", artifact_sha256=SHA, created_at_utc=NOW,
            technical_state="COMPLETADO", methodological_state="PENDIENTE",
        )


def test_technical_validation_does_not_auto_approve_methodology():
    evidence = EvidenceManifest(
        evidence_id="e", task_id="t", artifact_sha256=SHA, created_at_utc=NOW,
        technical_state="VALIDADO_TECNICAMENTE", methodological_state="PENDIENTE",
    )
    assert evidence.methodological_state == "PENDIENTE"

