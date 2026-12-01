"""Modelos estrictos; la validez estructural no sustituye gates humanos."""
from __future__ import annotations

from datetime import datetime
from enum import StrEnum
import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


class StrictRecord(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    schema_version: Literal["1.0"] = "1.0"


class ReviewState(StrEnum):
    PENDIENTE = "PENDIENTE"
    APROBADO = "APROBADO"
    RESTRINGIDO = "RESTRINGIDO"
    RECHAZADO = "RECHAZADO"
    NO_APLICA = "NO_APLICA"


class TaskSpec(StrictRecord):
    task_id: str = Field(min_length=1)
    benchmark_sha: str
    query_source_hash: str
    inputs: list[str] = Field(min_length=1)
    output_policy: dict[str, object]
    domain: str = Field(min_length=1)
    human_review: ReviewState = ReviewState.PENDIENTE

    @field_validator("benchmark_sha", "query_source_hash")
    @classmethod
    def valid_sha256(cls, value: str) -> str:
        if not SHA256_RE.fullmatch(value):
            raise ValueError("se requiere SHA-256 hexadecimal de 64 caracteres")
        return value


class MRSpec(StrictRecord):
    mr_id: str = Field(min_length=1)
    task_id: str = Field(min_length=1)
    precondition: str = Field(min_length=1)
    transformation: str = Field(min_length=1)
    relation: str = Field(min_length=1)
    domain: str = Field(min_length=1)
    validation_state: ReviewState = ReviewState.PENDIENTE
    reference_evidence_sha: str | None = None

    @field_validator("reference_evidence_sha")
    @classmethod
    def valid_optional_sha256(cls, value: str | None) -> str | None:
        if value is not None and not SHA256_RE.fullmatch(value):
            raise ValueError("se requiere SHA-256 hexadecimal de 64 caracteres")
        return value


class SUTManifest(StrictRecord):
    sut_id: str = Field(min_length=1)
    task_id: str = Field(min_length=1)
    source_sha256: str
    frozen_at_utc: datetime
    adapter_sha256: str | None = None

    @field_validator("source_sha256", "adapter_sha256")
    @classmethod
    def valid_sha256(cls, value: str | None) -> str | None:
        if value is not None and not SHA256_RE.fullmatch(value):
            raise ValueError("se requiere SHA-256 hexadecimal de 64 caracteres")
        return value

    @field_validator("frozen_at_utc")
    @classmethod
    def require_utc(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("timestamp debe incluir zona horaria UTC")
        if value.utcoffset().total_seconds() != 0:
            raise ValueError("timestamp debe estar normalizado a UTC")
        return value


class GenerationRecord(StrictRecord):
    generation_id: str = Field(min_length=1)
    task_id: str = Field(min_length=1)
    model_requested: str = Field(min_length=1)
    model_resolved: str | None = None
    prompt_sha256: str
    response_sha256: str | None = None
    timestamp_utc: datetime
    attempt_index: int = Field(ge=1)
    status: Literal["PLANIFICADO", "EXITO", "ERROR"]
    api_invocation_made: bool

    @field_validator("prompt_sha256", "response_sha256")
    @classmethod
    def valid_sha256(cls, value: str | None) -> str | None:
        if value is not None and not SHA256_RE.fullmatch(value):
            raise ValueError("se requiere SHA-256 hexadecimal de 64 caracteres")
        return value

    @model_validator(mode="after")
    def consistent_response(self) -> "GenerationRecord":
        if self.status == "EXITO" and (not self.response_sha256 or not self.model_resolved):
            raise ValueError("generación exitosa requiere respuesta y modelo resuelto")
        if self.status == "PLANIFICADO" and self.api_invocation_made:
            raise ValueError("una generación planificada no puede afirmar llamada realizada")
        return self


class ExecutionResult(StrictRecord):
    execution_id: str = Field(min_length=1)
    sut_id: str = Field(min_length=1)
    status: Literal["PASS", "FAIL", "ERROR_TECNICO", "INDETERMINADO"]
    invocation_attempted: bool
    stdout_sha256: str | None = None
    stderr_sha256: str | None = None
    witness_sha256: str | None = None

    @field_validator("stdout_sha256", "stderr_sha256", "witness_sha256")
    @classmethod
    def valid_sha256(cls, value: str | None) -> str | None:
        if value is not None and not SHA256_RE.fullmatch(value):
            raise ValueError("se requiere SHA-256 hexadecimal de 64 caracteres")
        return value


class AdjudicationRecord(StrictRecord):
    sut_id: str = Field(min_length=1)
    label: Literal["CONFORME", "DEFECTO_CONFIRMADO", "INDETERMINADO"]
    evidence_sha256: str
    reviewer_id: str = Field(min_length=1)
    reviewed_at_utc: datetime
    decision: Literal["APROBADO", "RESTRINGIDO", "RECHAZADO"]

    @field_validator("evidence_sha256")
    @classmethod
    def valid_sha256(cls, value: str) -> str:
        if not SHA256_RE.fullmatch(value):
            raise ValueError("adjudicación requiere hash de evidencia SHA-256")
        return value

    @field_validator("reviewed_at_utc")
    @classmethod
    def require_utc(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None or value.utcoffset().total_seconds() != 0:
            raise ValueError("timestamp debe incluir zona horaria UTC")
        return value


class EffortEvent(StrictRecord):
    session_id: str = Field(min_length=1)
    event_id: str = Field(min_length=1)
    event_type: Literal["INICIO", "PAUSA", "REANUDACION", "FIN"]
    timestamp_utc: datetime
    actor: Literal["HUMANO", "AGENTE", "CPU"]
    artifact_sha256: str
    synthetic: bool = False

    @field_validator("artifact_sha256")
    @classmethod
    def valid_sha256(cls, value: str) -> str:
        if not SHA256_RE.fullmatch(value):
            raise ValueError("se requiere SHA-256 hexadecimal de 64 caracteres")
        return value


class ExperimentRun(StrictRecord):
    run_id: str = Field(min_length=1)
    sut_sha256: str
    plan_sha256: str
    arm: Literal["A", "B", "A+B"]
    planned_budget: int = Field(gt=0)
    attempted_invocations: int = Field(ge=0)
    status: Literal["PLANIFICADO", "COMPLETO", "INCOMPLETO", "INCOMPARABLE"]

    @field_validator("sut_sha256", "plan_sha256")
    @classmethod
    def valid_sha256(cls, value: str) -> str:
        if not SHA256_RE.fullmatch(value):
            raise ValueError("se requiere SHA-256 hexadecimal de 64 caracteres")
        return value


class EvidenceManifest(StrictRecord):
    evidence_id: str = Field(min_length=1)
    task_id: str = Field(min_length=1)
    artifact_sha256: str
    created_at_utc: datetime
    technical_state: Literal[
        "PENDIENTE", "EN_CURSO", "IMPLEMENTADO_SIN_VALIDAR",
        "VALIDADO_TECNICAMENTE", "BLOQUEADO", "COMPLETADO"
    ]
    methodological_state: ReviewState = ReviewState.PENDIENTE
    commands: list[str] = Field(default_factory=list)

    @field_validator("artifact_sha256")
    @classmethod
    def valid_sha256(cls, value: str) -> str:
        if not SHA256_RE.fullmatch(value):
            raise ValueError("se requiere SHA-256 hexadecimal de 64 caracteres")
        return value
