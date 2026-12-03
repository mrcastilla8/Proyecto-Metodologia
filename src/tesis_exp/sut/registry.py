"""Especificación de registro, adaptación mecánica y congelamiento de SUT (WP-02-T06).

Reglas metodológicas:
- Un adaptador solo puede ajustar E/S mecánica (rutas de entrada/salida), nunca la lógica algorítmica.
- Debe conservar el código original, su SHA-256, el diff y pasar prueba de equivalencia inicial.
- En esta fase no se crean ni congelan programas C2 reales (eso ocurre en WP-07-T04).
"""
from __future__ import annotations

from datetime import datetime
import difflib
import hashlib
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from tesis_exp.contracts.models import ReviewState, SUTManifest, require_sha256, require_utc


class SUTRegistrationError(ValueError):
    """Error cuando un SUT o adaptación incumple las reglas de congelamiento."""


class AdaptationSpec(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: str = "1.0"
    adaptation_kind: Literal["NONE", "IO_PATH_ADAPTER"]
    original_code: str = Field(min_length=1)
    adapted_code: str = Field(min_length=1)
    diff_text: str = ""
    equivalence_verified: bool = False
    algorithm_untouched_declared: bool = True
    rejection_reasons: list[str] = Field(default_factory=list)


class FrozenSUTEntry(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: str = "1.0"
    sut_id: str = Field(min_length=1)
    task_id: str = Field(min_length=1)
    provenance: Literal["C0", "C1", "C2"]
    frozen_version: str = Field(min_length=1)
    original_sha256: str
    adapted_sha256: str | None = None
    adaptation_kind: Literal["NONE", "IO_PATH_ADAPTER"]
    diff_sha256: str | None = None
    equivalence_verified: bool
    frozen_at_utc: datetime
    freeze_status: Literal["CONGELADO", "RECHAZADO"]
    rejection_reasons: list[str] = Field(default_factory=list)
    human_review: ReviewState = ReviewState.PENDIENTE

    @field_validator("original_sha256", "adapted_sha256", "diff_sha256")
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
            if self.adaptation_kind != "NONE" and not self.equivalence_verified:
                raise ValueError("SUT adaptado no puede congelarse sin prueba de equivalencia")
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


def register_and_freeze_sut(
    *,
    sut_id: str,
    task_id: str,
    provenance: Literal["C0", "C1", "C2"],
    frozen_version: str,
    original_code: str,
    adapted_code: str | None = None,
    equivalence_verified: bool = True,
    algorithm_untouched: bool = True,
    frozen_at_utc: datetime,
) -> FrozenSUTEntry:
    """Valida política de adaptación/congelamiento y registra el SUT o lo rechaza explícitamente."""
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
            equivalence_verified=True,
            frozen_at_utc=frozen_at_utc,
            freeze_status="CONGELADO",
            rejection_reasons=[],
        )

    diff_text = compute_unified_diff(original_code, adapted_code)
    if not algorithm_untouched:
        reasons.append("modificación algorítmica detectada: solo se permite adaptación mecánica de E/S")
    if not equivalence_verified:
        reasons.append("prueba de equivalencia inicial fallida o no ejecutada")

    status: Literal["CONGELADO", "RECHAZADO"] = "RECHAZADO" if reasons else "CONGELADO"
    return FrozenSUTEntry(
        sut_id=sut_id,
        task_id=task_id,
        provenance=provenance,
        frozen_version=frozen_version,
        original_sha256=orig_sha,
        adapted_sha256=_sha256_str(adapted_code),
        adaptation_kind="IO_PATH_ADAPTER",
        diff_sha256=_sha256_str(diff_text),
        equivalence_verified=equivalence_verified,
        frozen_at_utc=frozen_at_utc,
        freeze_status=status,
        rejection_reasons=reasons,
    )
