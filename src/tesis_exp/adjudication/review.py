"""Interfaz de adjudicación ciega e independiente (WP-02-T07).

Regla metodológica:
- La vista entregada al revisor humano usa un `blind_id` neutral y oculta el brazo
  experimental (`A`, `B`, `A+B`), `sut_id`, `corpus` y metadatos de procedencia.
- El mapeo `blind_id -> identificadores/procedencia originales` se conserva en el plano
  de auditoría (`BlindAuditMapping`), fuera del payload del revisor.
- El ocultamiento reduce el riesgo de sesgo, pero no garantiza ausencia absoluta de inferencias.
- Único revisor humano (`mrcastilla8`): prohibido afirmar acuerdo interevaluador.
"""
from __future__ import annotations

from datetime import datetime
import hashlib
import json
import re
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from tesis_exp.adjudication.statuses import DefectTag, SUTAdjudicationStatus
from tesis_exp.contracts.models import AdjudicationRecord, ReviewState, require_sha256, require_utc


class BlindLeakageError(ValueError):
    """Error cuando un payload de revisión ciega filtra brazo, origen o identificador revelador."""


_FORBIDDEN_META_KEYS = frozenset({
    "arm",
    "source_arm",
    "brazo",
    "corpus",
    "sut_id",
    "reference_id",
    "mutant_id",
    "alert_origin",
    "strategy",
})

_CONTEXT_ARM_KEYS = frozenset({
    "estrategia",
    "strategy",
    "metodo",
    "método",
    "method",
    "grupo",
    "group",
    "condicion",
    "condición",
    "condition",
    "modalidad",
    "modality",
    "tratamiento",
    "treatment",
    "experimento",
    "experiment",
    "enfoque",
    "approach",
})

_ARM_VALUE_RE = re.compile(r"^\s*(?:a\s*\+\s*b|a|b)\s*$", re.IGNORECASE)

_LEAK_PATTERNS = (
    re.compile(
        r"\b(?:brazo|arm|estrategia|strategy|m[eé]todo|method|grupo|group|condici[oó]n|condition|modalidad|modality|tratamiento|treatment|experimento|experiment|enfoque|approach|alerta(?:\s+de)?|origen(?:\s+de\s+alerta)?)"
        r"(?:\s*[:=_-]?\s*|\s+de\s+)(?:a\s*\+\s*b|a\b|b\b)",
        re.IGNORECASE,
    ),
    re.compile(r"\b(?:a\s*\+\s*b)\b", re.IGNORECASE),
    re.compile(r"\b(?:or[aá]culo\s+exacto|metam[oó]rfic[ao]s?|mr-\d{2})\b", re.IGNORECASE),
    re.compile(r"\b(?:c0|c1|c2|mutante|corpus)\b", re.IGNORECASE),
)


def _check_text_for_leaks(text: str, forbidden_tokens: tuple[str, ...]) -> None:
    low = text.lower()
    for tok in forbidden_tokens:
        if len(tok) >= 4 and tok.lower() in low:
            raise BlindLeakageError(f"filtración de identificador revelador en vista ciega: {tok!r}")
    for pat in _LEAK_PATTERNS:
        m = pat.search(text)
        if m:
            raise BlindLeakageError(f"filtración de procedencia o brazo en vista ciega: {m.group(0)!r}")


def _scan_nested_for_leaks(obj: Any, forbidden_tokens: tuple[str, ...]) -> None:
    if isinstance(obj, dict):
        for k, v in obj.items():
            k_str = str(k)
            k_low = k_str.lower()
            if k_low in _FORBIDDEN_META_KEYS:
                raise BlindLeakageError(f"clave de metadato reveladora prohibida en vista ciega: {k_str!r}")
            if k_low in _CONTEXT_ARM_KEYS and isinstance(v, str) and _ARM_VALUE_RE.fullmatch(v):
                raise BlindLeakageError(
                    f"par clave/valor revelador de estrategia experimental en vista ciega: {k_str}={v!r}"
                )
            _check_text_for_leaks(k_str, forbidden_tokens)
            _scan_nested_for_leaks(v, forbidden_tokens)
    elif isinstance(obj, (list, tuple)):
        for item in obj:
            _scan_nested_for_leaks(item, forbidden_tokens)
    elif isinstance(obj, str):
        _check_text_for_leaks(obj, forbidden_tokens)


class BlindReviewPromptItem(BaseModel):
    """Vista ciega neutral para el revisor humano: sin brazo, corpus ni sut_id revelador."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: str = "2.0"
    blind_id: str = Field(min_length=1)
    task_id: str = Field(min_length=1)
    witness_input_summary: dict[str, Any]
    sut_output_summary: dict[str, Any]
    reference_output_summary: dict[str, Any]
    discrepancy_facts: dict[str, Any] = Field(default_factory=dict)
    discrepancy_summary: str = Field(min_length=1)


class BlindAuditMapping(BaseModel):
    """Mapeo protegido en el plano de auditoría (no entregado al revisor)."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: str = "1.0"
    blind_id: str = Field(min_length=1)
    adjudication_id: str = Field(min_length=1)
    task_id: str = Field(min_length=1)
    sut_id: str = Field(min_length=1)
    corpus: Literal["C0", "C1", "C2"]
    sut_sha256: str
    reference_id: str = Field(min_length=1)
    reference_sha256: str
    source_arm: Literal["A", "B", "A+B"] | None = None

    @field_validator("sut_sha256", "reference_sha256")
    @classmethod
    def valid_hashes(cls, value: str) -> str:
        require_sha256(value)
        return value


class BlindReviewPackage(BaseModel):
    """Separa el payload entregado al revisor del mapeo privado de auditoría."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    reviewer_prompt: BlindReviewPromptItem
    audit_mapping: BlindAuditMapping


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


def _derive_blind_id(adjudication_id: str, task_id: str, sut_id: str) -> str:
    digest = hashlib.sha256(f"{adjudication_id}|{task_id}|{sut_id}".encode("utf-8")).hexdigest()[:12]
    return f"blind_{digest}"


def build_blind_review_package(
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
    discrepancy_facts: dict[str, Any] | None = None,
    source_arm: Literal["A", "B", "A+B"] | None = None,
) -> BlindReviewPackage:
    """Construye la vista ciega neutral y el mapeo privado de auditoría rechazando filtraciones."""
    facts = discrepancy_facts or {}
    forbidden_tokens = (sut_id, reference_id, adjudication_id)
    _check_text_for_leaks(discrepancy_summary, forbidden_tokens)
    _scan_nested_for_leaks(witness_input, forbidden_tokens)
    _scan_nested_for_leaks(sut_output, forbidden_tokens)
    _scan_nested_for_leaks(reference_output, forbidden_tokens)
    _scan_nested_for_leaks(facts, forbidden_tokens)

    blind_id = _derive_blind_id(adjudication_id, task_id, sut_id)
    prompt = BlindReviewPromptItem(
        blind_id=blind_id,
        task_id=task_id,
        witness_input_summary=witness_input,
        sut_output_summary=sut_output,
        reference_output_summary=reference_output,
        discrepancy_facts=facts,
        discrepancy_summary=discrepancy_summary,
    )
    mapping = BlindAuditMapping(
        blind_id=blind_id,
        adjudication_id=adjudication_id,
        task_id=task_id,
        sut_id=sut_id,
        corpus=corpus,
        sut_sha256=sut_sha256,
        reference_id=reference_id,
        reference_sha256=reference_sha256,
        source_arm=source_arm,
    )
    return BlindReviewPackage(reviewer_prompt=prompt, audit_mapping=mapping)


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
    discrepancy_facts: dict[str, Any] | None = None,
    source_arm: Literal["A", "B", "A+B"] | None = None,
) -> BlindReviewPromptItem:
    """Construye únicamente la vista ciega para el revisor humano."""
    return build_blind_review_package(
        adjudication_id=adjudication_id,
        task_id=task_id,
        sut_id=sut_id,
        corpus=corpus,
        sut_sha256=sut_sha256,
        reference_id=reference_id,
        reference_sha256=reference_sha256,
        witness_input=witness_input,
        sut_output=sut_output,
        reference_output=reference_output,
        discrepancy_summary=discrepancy_summary,
        discrepancy_facts=discrepancy_facts,
        source_arm=source_arm,
    ).reviewer_prompt


def hash_evidence_payload(payload: dict[str, Any]) -> str:
    raw = json.dumps(payload, sort_keys=True, default=str, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()
