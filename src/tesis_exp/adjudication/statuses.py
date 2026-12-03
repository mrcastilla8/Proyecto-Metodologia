"""Estados inequívocos de adjudicación del SUT y reglas de precedencia (WP-02-T02)."""
from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, model_validator

from tesis_exp.oracle.classification import FunctionalClassification, FunctionalOutcome


class DefectTag(StrEnum):
    DEF_FILT = "DEF-FILT"
    DEF_GRP = "DEF-GRP"
    DEF_AGG = "DEF-AGG"
    DEF_JOIN = "DEF-JOIN"
    DEF_DUP = "DEF-DUP"
    DEF_NULL = "DEF-NULL"
    DEF_CONV = "DEF-CONV"
    DEF_DERIV = "DEF-DERIV"
    DEF_ORD = "DEF-ORD"
    DEF_RESHAPE = "DEF-RESHAPE"


class SUTAdjudicationStatus(StrEnum):
    ERROR_SINTAXIS = "ERROR_SINTAXIS"
    EXCEPCION = "EXCEPCION"
    TIMEOUT = "TIMEOUT"
    SALIDA_INVALIDA = "SALIDA_INVALIDA"
    DEFECTO_SEMANTICO_CONFIRMADO = "DEFECTO_SEMANTICO_CONFIRMADO"
    CONFORME_EN_DOMINIO = "CONFORME_EN_DOMINIO"
    INDETERMINADO = "INDETERMINADO"


STATUS_PRECEDENCE: tuple[SUTAdjudicationStatus, ...] = (
    SUTAdjudicationStatus.ERROR_SINTAXIS,
    SUTAdjudicationStatus.TIMEOUT,
    SUTAdjudicationStatus.EXCEPCION,
    SUTAdjudicationStatus.SALIDA_INVALIDA,
    SUTAdjudicationStatus.INDETERMINADO,
    SUTAdjudicationStatus.DEFECTO_SEMANTICO_CONFIRMADO,
    SUTAdjudicationStatus.CONFORME_EN_DOMINIO,
)


class SUTStatusSignals(BaseModel):
    """Señales observadas de ejecución y oráculo para determinar el estado único del SUT."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    syntax_error: bool = False
    timed_out: bool = False
    raised_exception: bool = False
    structural_valid: bool = True
    indeterminate_reason: str | None = None
    semantic_discrepancy: bool = False
    has_independent_witness: bool = False
    defect_tags: list[DefectTag] = Field(default_factory=list)

    @model_validator(mode="after")
    def unique_sorted_tags(self) -> "SUTStatusSignals":
        if len(self.defect_tags) != len(set(self.defect_tags)):
            raise ValueError("defect_tags no debe duplicar etiquetas dentro de la misma unidad SUT")
        return self


class SUTStatusDecision(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: str = "1.0"
    status: SUTAdjudicationStatus
    is_silent_defect: bool
    is_technical_failure: bool
    defect_tags: list[DefectTag] = Field(default_factory=list)
    reason: str


def adjudicate_sut_status(signals: SUTStatusSignals) -> SUTStatusDecision:
    """Aplica precedencia estricta para evitar confundir fallos técnicos con defectos silenciosos."""
    if signals.syntax_error:
        return SUTStatusDecision(
            status=SUTAdjudicationStatus.ERROR_SINTAXIS,
            is_silent_defect=False,
            is_technical_failure=True,
            reason="error de sintaxis impide ejecutar el SUT",
        )
    if signals.timed_out:
        return SUTStatusDecision(
            status=SUTAdjudicationStatus.TIMEOUT,
            is_silent_defect=False,
            is_technical_failure=True,
            reason="ejecución excedió el límite de tiempo",
        )
    if signals.raised_exception:
        return SUTStatusDecision(
            status=SUTAdjudicationStatus.EXCEPCION,
            is_silent_defect=False,
            is_technical_failure=True,
            reason="el SUT lanzó una excepción en tiempo de ejecución",
        )
    if not signals.structural_valid:
        return SUTStatusDecision(
            status=SUTAdjudicationStatus.SALIDA_INVALIDA,
            is_silent_defect=False,
            is_technical_failure=True,
            reason="salida estructuralmente inválida respecto del contrato",
        )
    if signals.indeterminate_reason:
        return SUTStatusDecision(
            status=SUTAdjudicationStatus.INDETERMINADO,
            is_silent_defect=False,
            is_technical_failure=False,
            reason=signals.indeterminate_reason,
        )
    if signals.semantic_discrepancy:
        if not signals.has_independent_witness or not signals.defect_tags:
            return SUTStatusDecision(
                status=SUTAdjudicationStatus.INDETERMINADO,
                is_silent_defect=False,
                is_technical_failure=False,
                reason="discrepancia sin testigo independiente o sin etiqueta taxonómica",
            )
        return SUTStatusDecision(
            status=SUTAdjudicationStatus.DEFECTO_SEMANTICO_CONFIRMADO,
            is_silent_defect=True,
            is_technical_failure=False,
            defect_tags=sorted(signals.defect_tags, key=lambda t: t.value),
            reason="discrepancia semántica silenciosa confirmada con testigo independiente",
        )
    return SUTStatusDecision(
        status=SUTAdjudicationStatus.CONFORME_EN_DOMINIO,
        is_silent_defect=False,
        is_technical_failure=False,
        reason="conforme en el dominio evaluado",
    )


def signals_from_functional_classification(
    cls: FunctionalClassification,
    *,
    syntax_error: bool = False,
    timed_out: bool = False,
    has_independent_witness: bool = False,
    defect_tags: list[DefectTag] | None = None,
) -> SUTStatusSignals:
    """Traduce una clasificación WP-01-T05 a señales de adjudicación WP-02-T02."""
    if cls.outcome == FunctionalOutcome.EJECUCION_FALLIDA:
        return SUTStatusSignals(
            syntax_error=syntax_error,
            timed_out=timed_out,
            raised_exception=not (syntax_error or timed_out),
            structural_valid=False,
        )
    if cls.outcome == FunctionalOutcome.SALIDA_ESTRUCTURALMENTE_INVALIDA:
        return SUTStatusSignals(structural_valid=False)
    if cls.outcome == FunctionalOutcome.INDETERMINADO:
        return SUTStatusSignals(indeterminate_reason="; ".join(cls.reasons) or "indeterminado")
    if cls.outcome == FunctionalOutcome.DISCREPANCIA_FUNCIONAL:
        return SUTStatusSignals(
            structural_valid=True,
            semantic_discrepancy=True,
            has_independent_witness=has_independent_witness,
            defect_tags=defect_tags or [],
        )
    return SUTStatusSignals(structural_valid=True, semantic_discrepancy=False)
