"""Especificación de registro, adaptación mecánica y congelamiento de SUT (WP-02-T06).

Reglas metodológicas:
- Un adaptador solo puede ajustar E/S mecánica (rutas de entrada/salida), nunca la lógica algorítmica.
- Debe conservar el código original, su SHA-256, el diff y pasar prueba de equivalencia verificable.
- Booleanos autodeclarados o evidencia sin verificador confiable no congelan un SUT adaptado.
- La política AST verifica que no existan cambios algorítmicos/estructurales más allá de comentarios,
  formato o literales de ruta en llamadas de E/S reconocidas.
- En esta fase no se crean ni congelan programas C2 reales (eso ocurre en WP-07-T04).
"""
from __future__ import annotations

import ast
from datetime import datetime
import difflib
import hashlib
import json
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from tesis_exp.contracts.models import ReviewState, SUTManifest, require_sha256, require_utc

# Reglas estrictas por función: (índices posicionales de ruta, kwargs de ruta)
_IO_PATH_RULES: dict[str, tuple[frozenset[int], frozenset[str]]] = {
    "read_csv": (frozenset({0}), frozenset({"filepath_or_buffer"})),
    "to_csv": (frozenset({0}), frozenset({"path_or_buf"})),
    "read_parquet": (frozenset({0}), frozenset({"path"})),
    "to_parquet": (frozenset({0}), frozenset({"path"})),
    "open": (frozenset({0}), frozenset({"file"})),
    "Path": (frozenset({0}), frozenset()),
    "load_csv_raw": (frozenset({0}), frozenset({"path"})),
}


class SUTRegistrationError(ValueError):
    """Error cuando un SUT o adaptación incumple las reglas de congelamiento."""


class _IOPathNormalizer(ast.NodeTransformer):
    """Normaliza únicamente parámetros inequívocos de ruta en llamadas de E/S reconocidas."""

    def visit_Call(self, node: ast.Call) -> ast.AST:
        func_name: str | None = None
        if isinstance(node.func, ast.Name):
            func_name = node.func.id
        elif isinstance(node.func, ast.Attribute):
            func_name = node.func.attr

        self.generic_visit(node)
        rule = _IO_PATH_RULES.get(func_name or "")
        if rule is not None:
            pos_indices, kw_names = rule
            # Para Path(...) solo normalizar si recibe un único argumento posicional de ruta
            if func_name == "Path" and (len(node.args) != 1 or node.keywords):
                return node
            node.args = [
                ast.Constant(value="__IO_PATH__")
                if idx in pos_indices and isinstance(arg, ast.Constant) and isinstance(arg.value, str)
                else arg
                for idx, arg in enumerate(node.args)
            ]
            for kw in node.keywords:
                if (
                    kw.arg in kw_names
                    and isinstance(kw.value, ast.Constant)
                    and isinstance(kw.value.value, str)
                ):
                    kw.value = ast.Constant(value="__IO_PATH__")
        return node


def verify_mechanical_io_adaptation(original_code: str, adapted_code: str) -> tuple[bool, str | None]:
    """Verifica mediante AST que la adaptación solo cambie comentarios/espacios o rutas de E/S."""
    try:
        orig_ast = ast.parse(original_code)
        adap_ast = ast.parse(adapted_code)
    except SyntaxError as exc:
        return False, f"código no parseable en AST para verificar adaptación mecánica: {exc.msg}"

    norm_orig = _IOPathNormalizer().visit(orig_ast)
    norm_adap = _IOPathNormalizer().visit(adap_ast)
    ast.fix_missing_locations(norm_orig)
    ast.fix_missing_locations(norm_adap)
    if ast.dump(norm_orig) != ast.dump(norm_adap):
        return False, "modificación algorítmica o estructural detectada en AST (no limitada a E/S mecánica)"
    return True, None


class EquivalenceEvidence(BaseModel):
    """Evidencia verificable de equivalencia sobre fixtures controlados para un par original/adaptado."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: str = "1.1"
    pair_original_sha256: str
    pair_adapted_sha256: str
    fixture_manifest_sha256: str
    cases_total: int = Field(ge=1)
    cases_passed: int = Field(ge=0)
    original_outputs_sha256: str
    adapted_outputs_sha256: str
    verifier_kind: Literal["TRUSTED_EXECUTOR", "CALLER_DECLARED"] = "CALLER_DECLARED"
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
    verifier_kind: Literal["TRUSTED_EXECUTOR", "CALLER_DECLARED"] = "CALLER_DECLARED",
) -> str:
    payload = {
        "pair_original_sha256": pair_original_sha256,
        "pair_adapted_sha256": pair_adapted_sha256,
        "fixture_manifest_sha256": fixture_manifest_sha256,
        "cases_total": cases_total,
        "cases_passed": cases_passed,
        "original_outputs_sha256": original_outputs_sha256,
        "adapted_outputs_sha256": adapted_outputs_sha256,
        "verifier_kind": verifier_kind,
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
    verifier_kind: Literal["TRUSTED_EXECUTOR", "CALLER_DECLARED"] = "CALLER_DECLARED",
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
        verifier_kind=verifier_kind,
    )
    return EquivalenceEvidence(
        pair_original_sha256=orig_sha,
        pair_adapted_sha256=adap_sha,
        fixture_manifest_sha256=fixture_manifest_sha256,
        cases_total=cases_total,
        cases_passed=cases_passed,
        original_outputs_sha256=original_outputs_sha256,
        adapted_outputs_sha256=adapted_outputs_sha256,
        verifier_kind=verifier_kind,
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
    """Valida política AST de modificación mecánica y contrato verificable de equivalencia."""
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

    ast_ok, ast_reason = verify_mechanical_io_adaptation(original_code, adapted_code)
    if not ast_ok and ast_reason:
        reasons.append(ast_reason)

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
            verifier_kind=equivalence_evidence.verifier_kind,
        )
        if equivalence_evidence.verifier_kind != "TRUSTED_EXECUTOR":
            reasons.append("evidencia de equivalencia no verificada por ejecutor confiable (CALLER_DECLARED bloqueado)")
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
        # Política de fallo seguro (OE1 / WP-02-T06): sin ejecutor real conectado (WP-05-T03),
        # ningún objeto EquivalenceEvidence presentado por el llamador certifica equivalencia efectiva.
        reasons.append(
            "política de fallo seguro (OE1): sin verificador real de ejecución conectado (WP-05-T03) para certificar equivalencia"
        )
        equiv_ok = False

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
