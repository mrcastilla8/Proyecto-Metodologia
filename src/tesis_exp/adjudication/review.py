"""Interfaz de adjudicación ciega e independiente (WP-02-T07).

Regla metodológica: el paquete de revisión presentado al investigador oculta el
brazo experimental (A, B, A+B) que originó la alerta y no permite que la alerta
de prueba decida por sí sola la etiqueta de verdad.
"""
from __future__ import annotations

from datetime import datetime
import hashlib
import json
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from tesis_exp.adjudication.statuses import DefectTag, SUTAdjudicationStatus
from tesis_exp.contracts.models import AdjudicationRecord, ReviewState, require_sha256, require_utc


class BlindReviewPromptItem(BaseModel):
    """Vista ciega para el revisor humano: sin campo de brazo experimental (A/B/A+B)."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: str = "1.0"
    adjudication_id: str = Field(min_length=1)
    task_id: str = Field(min_length=1)
    sut_id: str = Field(min_length=1)
    corpus: Literal["C0", "C1", "C2"]
    sut_sha256: str
    reference_id: str = Field(min_length=1)
    reference_sha256: str
    witness_input_summary: dict[str, Any]
    sut_output_summary: dict[str, Any]
    reference_output_summary: dict[str, Any]
    discrepancy_summary: str = Field(min_length=1)

    @field_validator("sut_sha256", "reference_sha256")
    @classmethod
    def valid_hashes(cls, value: str) -> str:
        require_sha256(value)
        return value


class BlindAdjudicationSubmission(BaseModel):
    """Registro completo de adjudicación independiente vinculado a testigo y revisión."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: str = "1.0"
    adjudication_id: str = Field(min_length=1)
    task_id: str = Field(min_length=1)
    sut_id: str = Field(min_length=1)
    corpus: Literal["C0", "C1", "C2"]
    sut_sha256: str
    reference_sha256: str
    witness_sha256: str
    functional_evidence_sha256: str
    status: SUTAdjudicationStatus
    defect_tags: list[DefectTag] = Field(default_factory=list)
    justification: str = Field(min_length=1)
    reviewer_id: str = Field(min_length=1)
    reviewed_at_utc: datetime
    review_state: ReviewState = ReviewState.PENDIENTE

    @field_validator("sut_sha256", "reference_sha256", "witness_sha256", "functional_evidence_sha256")
    @classmethod
    def valid_hashes(cls, value: str) -> str:
        require_sha256(value)
        return value

    @field_validator("reviewed_at_utc")
    @classmethod
    def valid_utc(cls, value: datetime) -> datetime:
        return require_utc(value)

    @model_validator(mode="after")
    def validate_semantic_rules(self) -> "BlindAdjudicationSubmission":
        if self.status == SUTAdjudicationStatus.DEFECTO_SEMANTICO_CONFIRMADO and not self.defect_tags:
            raise ValueError("DEFECTO_SEMANTICO_CONFIRMADO requiere al menos una etiqueta de taxonomía")
        if self.status != SUTAdjudicationStatus.DEFECTO_SEMANTICO_CONFIRMADO and self.defect_tags:
            raise ValueError("solo DEFECTO_SEMANTICO_CONFIRMADO puede llevar etiquetas de taxonomía")
        if len(self.defect_tags) != len(set(self.defect_tags)):
            raise ValueError("defect_tags no puede contener duplicados")
        if self.status == SUTAdjudicationStatus.INDETERMINADO and self.review_state == ReviewState.APROBADO:
            raise ValueError("estado INDETERMINADO no puede aprobarse como resuelto")
        return self

    def to_adjudication_record(self, *, review_act_sha256: str) -> AdjudicationRecord:
        if self.review_state not in (ReviewState.APROBADO, ReviewState.RESTRINGIDO, ReviewState.RECHAZADO):
            raise ValueError("se requiere decisión humana explícita (APROBADO|RESTRINGIDO|RECHAZADO)")
        if self.status == SUTAdjudicationStatus.DEFECTO_SEMANTICO_CONFIRMADO:
            label: Literal["CONFORME", "DEFECTO_CONFIRMADO", "INDETERMINADO"] = "DEFECTO_CONFIRMADO"
        elif self.status == SUTAdjudicationStatus.CONFORME_EN_DOMINIO:
            label = "CONFORME"
        else:
            label = "INDETERMINADO"

        return AdjudicationRecord(
            sut_id=self.sut_id,
            label=label,
            evidence_sha256=self.functional_evidence_sha256,
            reviewer_id=self.reviewer_id,
            reviewed_at_utc=self.reviewed_at_utc,
            decision=self.review_state.value,  # type: ignore[arg-type]
            review_act_sha256=review_act_sha256,
        )


def build_blind_review_item(
    *,
    adjudication_id: str,
    task_id: str,
    sut_id: str,
    corpus: Literal["C0", "C1", "C2"],
    sut_sha256: str,
    reference_id: str,
    reference_sha256: str,
    witness_input: dict[str, Any],
    sut_output: dict[str, Any],
    reference_output: dict[str, Any],
    discrepancy_summary: str,
) -> BlindReviewPromptItem:
    """Construye un ítem de revisión ciega excluyendo deliberadamente el brazo experimental."""
    return BlindReviewPromptItem(
        adjudication_id=adjudication_id,
        task_id=task_id,
        sut_id=sut_id,
        corpus=corpus,
        sut_sha256=sut_sha256,
        reference_id=reference_id,
        reference_sha256=reference_sha256,
        witness_input_summary=witness_input,
        sut_output_summary=sut_output,
        reference_output_summary=reference_output,
        discrepancy_summary=discrepancy_summary,
    )


def hash_evidence_payload(payload: dict[str, Any]) -> str:
    raw = json.dumps(payload, sort_keys=True, default=str, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()
