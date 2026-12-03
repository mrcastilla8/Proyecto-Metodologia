"""Reporte de caracterización OE1 separando C0, C1 y C2 (WP-02-T08).

Reglas metodológicas:
- C0, C1 y C2 se reportan siempre por separado.
- La unidad primaria es (task_id, sut_id): múltiples etiquetas de defecto no duplican
  el denominador de programas ni de tareas.
- Denominador cero produce 'NO_ESTIMABLE', nunca 0 %.
- No afirmar tasas empíricas de error de LLM antes de ejecutar C2 real.
"""
from __future__ import annotations

from collections import Counter
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from tesis_exp.adjudication.statuses import DefectTag, SUTAdjudicationStatus

TECHNICAL_FAILURE_STATUSES = frozenset({
    SUTAdjudicationStatus.ERROR_SINTAXIS,
    SUTAdjudicationStatus.EXCEPCION,
    SUTAdjudicationStatus.TIMEOUT,
    SUTAdjudicationStatus.SALIDA_INVALIDA,
})


class OE1UnitRecord(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    task_id: str = Field(min_length=1)
    sut_id: str = Field(min_length=1)
    corpus: Literal["C0", "C1", "C2"]
    status: SUTAdjudicationStatus
    defect_tags: list[DefectTag] = Field(default_factory=list)


class CorpusSummary(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    corpus: Literal["C0", "C1", "C2"]
    total_programs: int
    total_tasks: int
    conforming_count: int
    silent_defect_count: int
    technical_failure_count: int
    indeterminate_count: int
    silent_defect_rate: float | Literal["NO_ESTIMABLE"]
    defect_category_counts: dict[str, int]
    multilabel_programs: int
    notes: list[str] = Field(default_factory=list)


class OE1CharacterizationReport(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: str = "1.0"
    by_corpus: dict[Literal["C0", "C1", "C2"], CorpusSummary]
    coverage_tasks: list[str]
    limitations: list[str]


def _summarize_corpus(corpus: Literal["C0", "C1", "C2"], records: list[OE1UnitRecord]) -> CorpusSummary:
    # Deduplicar unidad primaria (task_id, sut_id) por si hubiera múltiples observaciones
    seen_units: dict[tuple[str, str], OE1UnitRecord] = {}
    for rec in records:
        key = (rec.task_id, rec.sut_id)
        if key in seen_units:
            raise ValueError(f"unidad primaria duplicada en reporte OE1 ({corpus}): {key}")
        seen_units[key] = rec

    units = list(seen_units.values())
    total_programs = len(units)
    total_tasks = len({u.task_id for u in units})
    conforming = sum(1 for u in units if u.status == SUTAdjudicationStatus.CONFORME_EN_DOMINIO)
    silent = sum(1 for u in units if u.status == SUTAdjudicationStatus.DEFECTO_SEMANTICO_CONFIRMADO)
    tech_fail = sum(1 for u in units if u.status in TECHNICAL_FAILURE_STATUSES)
    indet = sum(1 for u in units if u.status == SUTAdjudicationStatus.INDETERMINADO)

    rate: float | Literal["NO_ESTIMABLE"] = (
        round(silent / total_programs, 6) if total_programs > 0 else "NO_ESTIMABLE"
    )

    cat_counts: Counter[str] = Counter()
    multilabel_programs = 0
    for u in units:
        unique_tags = set(u.defect_tags)
        if len(unique_tags) > 1:
            multilabel_programs += 1
        for tag in unique_tags:
            cat_counts[tag.value] += 1

    notes: list[str] = []
    if total_programs == 0:
        notes.append(f"Sin programas evaluados en {corpus}; tasa NO_ESTIMABLE.")
    if sum(cat_counts.values()) > silent:
        notes.append("La suma de categorías supera silent_defect_count por programas multietiqueta.")

    return CorpusSummary(
        corpus=corpus,
        total_programs=total_programs,
        total_tasks=total_tasks,
        conforming_count=conforming,
        silent_defect_count=silent,
        technical_failure_count=tech_fail,
        indeterminate_count=indet,
        silent_defect_rate=rate,
        defect_category_counts=dict(sorted(cat_counts.items())),
        multilabel_programs=multilabel_programs,
        notes=notes,
    )


def build_oe1_report(
    records: list[OE1UnitRecord],
    *,
    limitations: list[str] | None = None,
) -> OE1CharacterizationReport:
    """Construye el reporte OE1 manteniendo separación estricta de C0, C1 y C2."""
    by_corpus: dict[Literal["C0", "C1", "C2"], CorpusSummary] = {}
    for corpus in ("C0", "C1", "C2"):
        subset = [r for r in records if r.corpus == corpus]
        by_corpus[corpus] = _summarize_corpus(corpus, subset)

    tasks = sorted({r.task_id for r in records})
    default_limits = [
        "C0 y C1 son controles instrumentales y no miden eficacia empírica sobre LLM.",
        "C2 permanece sin ejecución en OE1 hasta completar WP-07-T01..T03.",
    ]
    return OE1CharacterizationReport(
        by_corpus=by_corpus,
        coverage_tasks=tasks,
        limitations=limitations if limitations is not None else default_limits,
    )
