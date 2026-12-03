"""Clasificación estructural versus semántica de salidas tabulares (WP-01-T05)."""
from __future__ import annotations

from enum import StrEnum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from tesis_exp.contracts.task_spec import FunctionalTaskSpec
from tesis_exp.oracle.comparators import ComparisonResult, MismatchKind, compare_against_spec


class FunctionalOutcome(StrEnum):
    EJECUCION_FALLIDA = "EJECUCION_FALLIDA"
    SALIDA_ESTRUCTURALMENTE_INVALIDA = "SALIDA_ESTRUCTURALMENTE_INVALIDA"
    DISCREPANCIA_FUNCIONAL = "DISCREPANCIA_FUNCIONAL"
    CONFORME_EN_DOMINIO = "CONFORME_EN_DOMINIO"
    INDETERMINADO = "INDETERMINADO"


class ExecutionOutcomeInput(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    execution_succeeded: bool
    failure_reason: str | None = None
    domain_precondition_met: bool = True
    reference_disputed: bool = False
    actual_output: Any | None = None


class FunctionalClassification(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: str = "1.0"
    outcome: FunctionalOutcome
    is_silent_semantic_candidate: bool
    mismatch_kind: MismatchKind = MismatchKind.NONE
    reasons: list[str] = Field(default_factory=list)
    comparison: ComparisonResult | None = None


def classify_functional_result(
    exec_input: ExecutionOutcomeInput,
    expected_output: Any | None,
    spec: FunctionalTaskSpec,
) -> FunctionalClassification:
    """Clasifica una ejecución respetando precedencia estricta técnica -> dominio -> estructura -> semántica."""
    # 1. Fallo de ejecución nunca es discrepancia funcional silenciosa
    if not exec_input.execution_succeeded:
        return FunctionalClassification(
            outcome=FunctionalOutcome.EJECUCION_FALLIDA,
            is_silent_semantic_candidate=False,
            reasons=[exec_input.failure_reason or "ejecución fallida del SUT"],
        )

    # 2. Precondición de dominio incumplida o referencia en disputa -> INDETERMINADO
    if not exec_input.domain_precondition_met:
        return FunctionalClassification(
            outcome=FunctionalOutcome.INDETERMINADO,
            is_silent_semantic_candidate=False,
            reasons=["precondición de dominio no satisfecha"],
        )

    if exec_input.reference_disputed:
        return FunctionalClassification(
            outcome=FunctionalOutcome.INDETERMINADO,
            is_silent_semantic_candidate=False,
            reasons=["referencia independiente en disputa documental (WP-01-T07)"],
        )

    if exec_input.actual_output is None or expected_output is None:
        return FunctionalClassification(
            outcome=FunctionalOutcome.INDETERMINADO,
            is_silent_semantic_candidate=False,
            reasons=["salida o referencia ausente tras ejecución exitosa"],
        )

    # 3. Comparación estructural y semántica guiada por contrato
    comparison = compare_against_spec(exec_input.actual_output, expected_output, spec)

    if not comparison.structural_valid:
        return FunctionalClassification(
            outcome=FunctionalOutcome.SALIDA_ESTRUCTURALMENTE_INVALIDA,
            is_silent_semantic_candidate=False,
            mismatch_kind=comparison.mismatch_kind,
            reasons=comparison.details,
            comparison=comparison,
        )

    if not comparison.equivalent:
        return FunctionalClassification(
            outcome=FunctionalOutcome.DISCREPANCIA_FUNCIONAL,
            is_silent_semantic_candidate=True,
            mismatch_kind=comparison.mismatch_kind,
            reasons=comparison.details,
            comparison=comparison,
        )

    return FunctionalClassification(
        outcome=FunctionalOutcome.CONFORME_EN_DOMINIO,
        is_silent_semantic_candidate=False,
        mismatch_kind=MismatchKind.NONE,
        reasons=comparison.details,
        comparison=comparison,
    )
