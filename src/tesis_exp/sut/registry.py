"""Especificación de registro, adaptación mecánica y congelamiento de SUT (WP-02-T06).

Reglas metodológicas:
- Un adaptador solo puede ajustar E/S mecánica (rutas de entrada/salida), nunca la lógica algorítmica.
- Debe conservar el código original, su SHA-256, el diff y pasar prueba de equivalencia verificable.
- Booleanos autodeclarados sin manifiesto de evidencia no congelan un SUT adaptado.
- En esta fase no se crean ni congelan programas C2 reales (eso ocurre en WP-07-T04).
"""
from __future__ import annotations

from datetime import datetime
import difflib
import hashlib
import json
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from tesis_exp.contracts.models import ReviewState, SUTManifest, require_sha256, require_utc


class SUTRegistrationError(ValueError):
    """Error cuando un SUT o adaptación incumple las reglas de congelamiento."""


class EquivalenceEvidence(BaseModel):
    """Evidencia verificable de equivalencia sobre fixtures controlados para un par original/adaptado."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: str = "1.0"
    pair_original_sha256: str
    pair_adapted_sha256: str
    fixture_manifest_sha256: str
    cases_total: int = Field(ge=1)
    cases_passed: int = Field(ge=0)
    original_outputs_sha256: str
    adapted_outputs_sha256: str
    evidence_sha256: str

    @field_validator(
        "pair_original_sha256",
        "pair_adapted_sha256",
        "fixture_manifest_sha256",
        "original_outputs_sha256",
        "adapted_outputs_sha256",
        "evidence_sha256",
    )
    @classmethod
    def valid_hashes(cls, value: str) -> str:
        require_sha256(value)
        return value


class AdaptationSpec(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: str = "1.0"
    adaptation_kind: Literal["NONE", "IO_PATH_ADAPTER"]
    original_code: str = Field(min_length=1)
    adapted_code: str = Field(min_length=1)
    diff_text: str = ""
    equivalence_verified: bool = False
    algorithm_untouched_declared: bool = False
    rejection_reasons: list[str] = Field(default_factory=list)


class FrozenSUTEntry(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: str = "2.0"
    sut_id: str = Field(min_length=1)
    task_id: str = Field(min_length=1)
    provenance: Literal["C0", "C1", "C2"]
    frozen_version: str = Field(min_length=1)
    original_sha256: str
    adapted_sha256: str | None = None
    adaptation_kind: Literal["NONE", "IO_PATH_ADAPTER"]
    diff_sha256: str | None = None
    evidence_sha256: str | None = None
    equivalence_verified: bool
    frozen_at_utc: datetime
    freeze_status: Literal["CONGELADO", "RECHAZADO"]
    rejection_reasons: list[str] = Field(default_factory=list)
    human_review: ReviewState = ReviewState.RESTRINGIDO

    @field_validator("original_sha256", "adapted_sha256", "diff_sha256", "evidence_sha256")
    @classmethod
    def valid_hashes(cls, value: str | None) -> str | None:
        return require_sha256(value)

    @field_validator("frozen_at_utc")
    @classmethod
    def valid_utc(cls, value: datetime) -> datetime:
        return require_utc(value)

    @model_validator(mode="after")
    def consistent_freeze(self) -> "FrozenSUTEntry":
        if self.freeze_status == "CONGELADO":
            if self.adaptation_kind != "NONE" and (not self.equivalence_verified or not self.evidence_sha256):
                raise ValueError("SUT adaptado no puede congelarse sin evidencia verificable de equivalencia")
            if self.rejection_reasons:
                raise ValueError("SUT congelado no puede tener motivos de rechazo activos")
        if self.freeze_status == "RECHAZADO" and not self.rejection_reasons:
            raise ValueError("SUT rechazado requiere describir los motivos")
        return self

    def to_sut_manifest(self) -> SUTManifest:
        if self.freeze_status != "CONGELADO":
            raise SUTRegistrationError("solo un SUT CONGELADO puede exportarse a SUTManifest")
        return SUTManifest(
            sut_id=self.sut_id,
            task_id=self.task_id,
            source_sha256=self.original_sha256,
            frozen_at_utc=self.frozen_at_utc,
            adapter_sha256=self.adapted_sha256,
        )


def _sha256_str(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def compute_unified_diff(original_code: str, adapted_code: str, *, filename: str = "sut.py") -> str:
    lines = difflib.unified_diff(
        original_code.splitlines(keepends=True),
        adapted_code.splitlines(keepends=True),
        fromfile=f"a/{filename}",
        tofile=f"b/{filename}",
    )
    return "".join(lines)


def compute_equivalence_evidence_sha256(
    *,
    pair_original_sha256: str,
    pair_adapted_sha256: str,
    fixture_manifest_sha256: str,
    cases_total: int,
    cases_passed: int,
    original_outputs_sha256: str,
    adapted_outputs_sha256: str,
) -> str:
    payload = {
        "pair_original_sha256": pair_original_sha256,
        "pair_adapted_sha256": pair_adapted_sha256,
        "fixture_manifest_sha256": fixture_manifest_sha256,
        "cases_total": cases_total,
        "cases_passed": cases_passed,
        "original_outputs_sha256": original_outputs_sha256,
        "adapted_outputs_sha256": adapted_outputs_sha256,
    }
    return _sha256_str(json.dumps(payload, sort_keys=True, ensure_ascii=False))


def build_equivalence_evidence(
    *,
    original_code: str,
    adapted_code: str,
    fixture_manifest_sha256: str,
    cases_total: int,
    cases_passed: int,
    original_outputs_sha256: str,
    adapted_outputs_sha256: str,
) -> EquivalenceEvidence:
    orig_sha = _sha256_str(original_code)
    adap_sha = _sha256_str(adapted_code)
    ev_sha = compute_equivalence_evidence_sha256(
        pair_original_sha256=orig_sha,
        pair_adapted_sha256=adap_sha,
        fixture_manifest_sha256=fixture_manifest_sha256,
        cases_total=cases_total,
        cases_passed=cases_passed,
        original_outputs_sha256=original_outputs_sha256,
        adapted_outputs_sha256=adapted_outputs_sha256,
    )
    return EquivalenceEvidence(
        pair_original_sha256=orig_sha,
        pair_adapted_sha256=adap_sha,
        fixture_manifest_sha256=fixture_manifest_sha256,
        cases_total=cases_total,
        cases_passed=cases_passed,
        original_outputs_sha256=original_outputs_sha256,
        adapted_outputs_sha256=adapted_outputs_sha256,
        evidence_sha256=ev_sha,
    )


def register_and_freeze_sut(
    *,
    sut_id: str,
    task_id: str,
    provenance: Literal["C0", "C1", "C2"],
    frozen_version: str,
    original_code: str,
    adapted_code: str | None = None,
    equivalence_verified: bool = False,
    algorithm_untouched: bool = False,
    equivalence_evidence: EquivalenceEvidence | None = None,
    declared_diff_sha256: str | None = None,
    frozen_at_utc: datetime,
) -> FrozenSUTEntry:
    """Valida contrato verificable de adaptación/congelamiento y rechaza auto-certificación sin evidencia."""
    orig_sha = _sha256_str(original_code)
    reasons: list[str] = []

    if adapted_code is None or adapted_code == original_code:
        return FrozenSUTEntry(
            sut_id=sut_id,
            task_id=task_id,
            provenance=provenance,
            frozen_version=frozen_version,
            original_sha256=orig_sha,
            adapted_sha256=None,
            adaptation_kind="NONE",
            diff_sha256=None,
            evidence_sha256=None,
            equivalence_verified=True,
            frozen_at_utc=frozen_at_utc,
            freeze_status="CONGELADO",
            rejection_reasons=[],
        )

    adap_sha = _sha256_str(adapted_code)
    diff_text = compute_unified_diff(original_code, adapted_code)
    actual_diff_sha = _sha256_str(diff_text)

    if declared_diff_sha256 is not None and declared_diff_sha256 != actual_diff_sha:
        reasons.append("diff falsificado o inconsistente con el par original/adaptado")

    if not algorithm_untouched:
        reasons.append("modificación algorítmica detectada o no declarada intacta: solo se permite adaptación mecánica de E/S")

    equiv_ok = False
    ev_sha: str | None = None
    if equivalence_evidence is None:
        reasons.append("falta evidencia verificable de equivalencia (auto-certificación booleana prohibida)")
    else:
        ev_sha = equivalence_evidence.evidence_sha256
        expected_ev_sha = compute_equivalence_evidence_sha256(
            pair_original_sha256=equivalence_evidence.pair_original_sha256,
            pair_adapted_sha256=equivalence_evidence.pair_adapted_sha256,
            fixture_manifest_sha256=equivalence_evidence.fixture_manifest_sha256,
            cases_total=equivalence_evidence.cases_total,
            cases_passed=equivalence_evidence.cases_passed,
            original_outputs_sha256=equivalence_evidence.original_outputs_sha256,
            adapted_outputs_sha256=equivalence_evidence.adapted_outputs_sha256,
        )
        if equivalence_evidence.pair_original_sha256 != orig_sha or equivalence_evidence.pair_adapted_sha256 != adap_sha:
            reasons.append("evidencia de equivalencia corresponde a un par original/adaptado ajeno")
        if equivalence_evidence.evidence_sha256 != expected_ev_sha:
            reasons.append("hash de evidencia de equivalencia inconsistente o alterado")
        if (
            equivalence_evidence.cases_passed != equivalence_evidence.cases_total
            or equivalence_evidence.original_outputs_sha256 != equivalence_evidence.adapted_outputs_sha256
        ):
            reasons.append("prueba de equivalencia inicial fallida sobre fixtures controlados")
        if not equivalence_verified:
            reasons.append("prueba de equivalencia no marcada como verificada")
        equiv_ok = len(reasons) == 0

    status: Literal["CONGELADO", "RECHAZADO"] = "RECHAZADO" if reasons else "CONGELADO"
    return FrozenSUTEntry(
        sut_id=sut_id,
        task_id=task_id,
        provenance=provenance,
        frozen_version=frozen_version,
        original_sha256=orig_sha,
        adapted_sha256=adap_sha,
        adaptation_kind="IO_PATH_ADAPTER",
        diff_sha256=actual_diff_sha,
        evidence_sha256=ev_sha,
        equivalence_verified=equiv_ok,
        frozen_at_utc=frozen_at_utc,
        freeze_status=status,
        rejection_reasons=reasons,
    )
