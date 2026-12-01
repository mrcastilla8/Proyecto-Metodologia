from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from tesis_exp.contracts.models import (
    AdjudicationRecord,
    ExecutionResult,
    GenerationRecord,
    MRSpec,
    TaskSpec,
)

SHA = "a" * 64


def test_task_spec_accepts_hashes_and_pending_review():
    task = TaskSpec(
        task_id="fixture-task",
        benchmark_sha=SHA,
        query_source_hash=SHA,
        inputs=["fixture/input.csv"],
        output_policy={"synthetic_fixture": True},
        domain="fixture-only",
    )
    assert task.human_review == "PENDIENTE"


@pytest.mark.parametrize("value", ["", "abc", "g" * 64])
def test_task_spec_rejects_missing_or_invalid_hash(value):
    with pytest.raises(ValidationError):
        TaskSpec(
            task_id="fixture-task",
            benchmark_sha=value,
            query_source_hash=SHA,
            inputs=["fixture/input.csv"],
            output_policy={},
            domain="fixture-only",
        )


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


def test_execution_result_rejects_unknown_status():
    with pytest.raises(ValidationError):
        ExecutionResult(
            execution_id="fixture-execution",
            sut_id="fixture-sut",
            status="DEFECTO_CONFIRMADO",
            invocation_attempted=True,
        )


def test_adjudication_requires_evidence_hash_and_real_reviewer():
    with pytest.raises(ValidationError):
        AdjudicationRecord(
            sut_id="fixture-sut",
            label="DEFECTO_CONFIRMADO",
            evidence_sha256="",
            reviewer_id="researcher-fixture",
            reviewed_at_utc=datetime.now(timezone.utc),
            decision="APROBADO",
        )


def test_successful_generation_requires_resolved_model_and_response():
    with pytest.raises(ValidationError):
        GenerationRecord(
            generation_id="fixture-generation",
            task_id="fixture-task",
            model_requested="fixture-model",
            prompt_sha256=SHA,
            timestamp_utc=datetime.now(timezone.utc),
            attempt_index=1,
            status="EXITO",
            api_invocation_made=True,
        )

