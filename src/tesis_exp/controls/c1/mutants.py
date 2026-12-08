"""Registro y verificación de mutantes controlados C1 (WP-02-T04).

Regla metodológica: C1 es un corpus instrumental para validar sensibilidad del arnés;
no equivale a programas C2 generados por LLM. Mutantes equivalentes, fallidos en
ejecución o sin testigo independiente verificable se excluyen de positivos silenciosos.
"""
from __future__ import annotations

from datetime import datetime
import hashlib
import json
from typing import Any, Callable, Literal

from pydantic import BaseModel, ConfigDict, Field

from tesis_exp.adjudication.statuses import (
    DefectTag,
    SUTAdjudicationStatus,
    adjudicate_sut_status,
    signals_from_functional_classification,
)
from tesis_exp.contracts.models import ReviewState
from tesis_exp.contracts.task_spec import FunctionalTaskSpec
from tesis_exp.controls.c0.bank import build_dev_task_specs, get_c0_control_fixtures
from tesis_exp.oracle.classification import ExecutionOutcomeInput, classify_functional_result
from tesis_exp.oracle.comparators import TabularData
from tesis_exp.oracle.reference import _add_months, run_reference


class IndependentWitness(BaseModel):
    """Testigo independiente persistible que vincula entrada, salida C0, salida mutante y discrepancia."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: str = "1.0"
    input_sha256: str = Field(min_length=64, max_length=64)
    c0_output_sha256: str = Field(min_length=64, max_length=64)
    mutant_output_sha256: str = Field(min_length=64, max_length=64)
    discrepancy_detail: dict[str, Any]
    witness_sha256: str = Field(min_length=64, max_length=64)


class MutantClassification(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: str = "2.0"
    mutant_id: str
    task_id: str
    corpus: Literal["C1"] = "C1"
    is_llm_c2: Literal[False] = False
    mutation_category: str
    diff_summary: str
    disposition: Literal[
        "VALID_SILENT_MUTANT",
        "EQUIVALENT_EXCLUDED",
        "TECHNICAL_FAILURE_EXCLUDED",
        "INDETERMINADO_EVIDENCIA_INSUFICIENTE",
        "INDETERMINADO_ASPECTO_DISPUTADO",
    ]
    auto_verification: Literal[
        "AUTO_DISCREPANCIA_SILENCIOSA",
        "AUTO_EQUIVALENTE",
        "AUTO_FALLO_TECNICO",
        "AUTO_EVIDENCIA_INSUFICIENTE",
        "AUTO_ASPECTO_DISPUTADO",
    ]
    human_confirmation: ReviewState = ReviewState.PENDIENTE
    adjudicated_status: SUTAdjudicationStatus
    defect_tags: list[DefectTag] = Field(default_factory=list)
    witness: IndependentWitness | None = None
    witness_sha256: str | None = None


def _hash_obj(obj: Any) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, default=str, ensure_ascii=False).encode("utf-8")).hexdigest()


def _serialize_inputs(inputs: dict[str, TabularData]) -> dict[str, Any]:
    return {k: {"columns": list(v.columns), "rows": list(v.rows)} for k, v in sorted(inputs.items())}


def mut_case_001_wrong_agg_omit_blue(inputs: dict[str, TabularData]) -> TabularData:
    """Mutante C1: omite Blue Cars en Total Cars Sold (agregación/derivada silenciosa)."""
    base = run_reference("case_001", inputs)
    rows = []
    for r in base.rows:
        nr = dict(r)
        nr["Total Cars Sold"] = r["Red Cars"] + r["Silver Cars"] + r["Black Cars"]
        rows.append(nr)
    return TabularData(columns=base.columns, rows=tuple(rows))


def mut_case_001_wrong_order_desc(inputs: dict[str, TabularData]) -> TabularData:
    """Mutante C1: ordena descendente en lugar de ascendente (orden prohibido)."""
    base = run_reference("case_001", inputs)
    return TabularData(columns=base.columns, rows=tuple(reversed(base.rows)))


def mut_case_002_take_last_duplicate(inputs: dict[str, TabularData]) -> TabularData:
    """Mutante C1: en deduplicación por (City, Date, Metric) toma el último en vez del primero."""
    rev_inputs = {
        "input_01.csv": TabularData(columns=inputs["input_02.csv"].columns, rows=tuple(reversed(inputs["input_02.csv"].rows))),
        "input_02.csv": TabularData(columns=inputs["input_01.csv"].columns, rows=tuple(reversed(inputs["input_01.csv"].rows))),
    }
    return run_reference("case_002", rev_inputs)


def mut_case_003_strict_less_than_filter(inputs: dict[str, TabularData]) -> TabularData:
    """Mutante C1: usa Length < Contract Length en lugar de <= (solo muta el predicado de frontera)."""
    contracts = inputs["input_01.csv"]
    lengths = [int(r["Length"]) for r in inputs["input_02.csv"].rows]
    n_contracts = len(contracts.rows)
    expanded = []
    for orig_idx, row in enumerate(contracts.rows):
        clen = int(row["Contract Length (months)"])
        mcost = int(row["Monthly Cost"])
        start_dt = datetime.strptime(str(row["Start Date"]), "%Y-%m-%d").date()
        rev_order = n_contracts - 1 - orig_idx
        for length in lengths:
            if length < clen:  # ÚNICA mutación: < en vez de <=
                idx = length - 1
                pay_dt = _add_months(start_dt, idx)
                expanded.append((
                    idx,
                    rev_order,
                    {
                        "Payment Date": pay_dt.strftime("%d/%m/%Y"),
                        "Name": str(row["Name"]),
                        "Monthly Cost": mcost,
                        "Contract Length (months)": clen,
                        "Start Date": start_dt.strftime("%d/%m/%Y"),
                    },
                ))
    expanded.sort(key=lambda x: (x[0], x[1]))
    cols = ("Payment Date", "Name", "Monthly Cost", "Contract Length (months)", "Start Date")
    return TabularData(columns=cols, rows=tuple(x[2] for x in expanded))


def mut_case_001_equivalent_noop(inputs: dict[str, TabularData]) -> TabularData:
    """Mutante equivalente de control negativo: renombra variable interna sin alterar salida."""
    return run_reference("case_001", inputs)


def mut_case_001_runtime_crash(inputs: dict[str, TabularData]) -> TabularData:
    """Mutante con excepción en ejecución: debe excluirse de positivos silenciosos."""
    _ = inputs["columna_inexistente"]
    return TabularData(columns=(), rows=())


def mut_case_001_invalid_schema_extra_col(inputs: dict[str, TabularData]) -> TabularData:
    """Mutante con esquema inválido (columna extra): debe excluirse de positivos silenciosos."""
    base = run_reference("case_001", inputs)
    rows = tuple({**r, "ExtraHelper": 1} for r in base.rows)
    return TabularData(columns=(*base.columns, "ExtraHelper"), rows=rows)


MUTANT_REGISTRY: list[tuple[str, str, str, str, list[DefectTag], Callable[[dict[str, TabularData]], TabularData]]] = [
    ("c1_001_omit_blue", "case_001", "derivada_agregacion", "Omite + Blue Cars en Total Cars Sold", [DefectTag.DEF_DERIV, DefectTag.DEF_AGG], mut_case_001_wrong_agg_omit_blue),
    ("c1_001_order_desc", "case_001", "orden", "Invierte orden ascendente a descendente", [DefectTag.DEF_ORD], mut_case_001_wrong_order_desc),
    ("c1_002_last_dup", "case_002", "multiplicidad_duplicados", "Deduplica tomando último registro en vez de primero", [DefectTag.DEF_DUP], mut_case_002_take_last_duplicate),
    ("c1_003_lt_filter", "case_003", "filtro_join", "Usa Length < Contract Length en vez de <=", [DefectTag.DEF_FILT, DefectTag.DEF_JOIN], mut_case_003_strict_less_than_filter),
    ("c1_001_equiv_noop", "case_001", "equivalente", "Refactorización equivalente sin cambio semántico", [], mut_case_001_equivalent_noop),
    ("c1_001_crash", "case_001", "excepcion", "Acceso a clave inexistente", [], mut_case_001_runtime_crash),
    ("c1_001_extra_col", "case_001", "esquema_invalido", "Retiene columna auxiliar ExtraHelper", [], mut_case_001_invalid_schema_extra_col),
]


DISPUTED_ORDER_TASKS = frozenset({"case_001"})


def evaluate_single_mutant(
    *,
    mutant_id: str,
    task_id: str,
    category: str,
    diff_summary: str,
    tags: list[DefectTag],
    fn: Callable[[dict[str, TabularData]], TabularData],
    valid_in: dict[str, TabularData],
    spec: FunctionalTaskSpec,
) -> MutantClassification:
    """Evalúa un mutante C1 exigiendo testigo real y separando verificación automática de confirmación humana."""
    expected_c0 = run_reference(task_id, valid_in)
    order_disputed = task_id in DISPUTED_ORDER_TASKS and category == "orden"
    try:
        actual = fn(valid_in)
        exec_in = ExecutionOutcomeInput(
            execution_succeeded=True,
            reference_disputed=order_disputed,
            disputed_aspects=["order"] if order_disputed else [],
            actual_output=actual,
        )
    except Exception as exc:
        exec_in = ExecutionOutcomeInput(execution_succeeded=False, failure_reason=type(exc).__name__)
        actual = None

    cls = classify_functional_result(exec_in, expected_c0, spec)
    raw_witness = cls.comparison.first_witness if cls.comparison else None
    has_real_witness = (
        exec_in.execution_succeeded
        and actual is not None
        and cls.comparison is not None
        and cls.comparison.structural_valid
        and not cls.comparison.equivalent
        and raw_witness is not None
    )

    signals = signals_from_functional_classification(
        cls,
        has_independent_witness=has_real_witness,
        defect_tags=tags,
    )
    decision = adjudicate_sut_status(signals)

    if decision.status == SUTAdjudicationStatus.DEFECTO_SEMANTICO_CONFIRMADO and has_real_witness and actual is not None:
        in_sha = _hash_obj(_serialize_inputs(valid_in))
        c0_sha = _hash_obj({"columns": list(expected_c0.columns), "rows": list(expected_c0.rows)})
        mut_sha = _hash_obj({"columns": list(actual.columns), "rows": list(actual.rows)})
        witness_payload = {
            "input_sha256": in_sha,
            "c0_output_sha256": c0_sha,
            "mutant_output_sha256": mut_sha,
            "discrepancy_detail": raw_witness,
        }
        w_sha = _hash_obj(witness_payload)
        witness = IndependentWitness(
            input_sha256=in_sha,
            c0_output_sha256=c0_sha,
            mutant_output_sha256=mut_sha,
            discrepancy_detail=raw_witness or {},
            witness_sha256=w_sha,
        )
        return MutantClassification(
            mutant_id=mutant_id,
            task_id=task_id,
            mutation_category=category,
            diff_summary=diff_summary,
            disposition="VALID_SILENT_MUTANT",
            auto_verification="AUTO_DISCREPANCIA_SILENCIOSA",
            human_confirmation=ReviewState.PENDIENTE,
            adjudicated_status=decision.status,
            defect_tags=decision.defect_tags,
            witness=witness,
            witness_sha256=w_sha,
        )

    if decision.status == SUTAdjudicationStatus.CONFORME_EN_DOMINIO:
        return MutantClassification(
            mutant_id=mutant_id,
            task_id=task_id,
            mutation_category=category,
            diff_summary=diff_summary,
            disposition="EQUIVALENT_EXCLUDED",
            auto_verification="AUTO_EQUIVALENTE",
            human_confirmation=ReviewState.PENDIENTE,
            adjudicated_status=decision.status,
        )

    if decision.status == SUTAdjudicationStatus.INDETERMINADO:
        if cls.disputed_aspects:
            return MutantClassification(
                mutant_id=mutant_id,
                task_id=task_id,
                mutation_category=category,
                diff_summary=diff_summary,
                disposition="INDETERMINADO_ASPECTO_DISPUTADO",
                auto_verification="AUTO_ASPECTO_DISPUTADO",
                human_confirmation=ReviewState.PENDIENTE,
                adjudicated_status=decision.status,
            )
        return MutantClassification(
            mutant_id=mutant_id,
            task_id=task_id,
            mutation_category=category,
            diff_summary=diff_summary,
            disposition="INDETERMINADO_EVIDENCIA_INSUFICIENTE",
            auto_verification="AUTO_EVIDENCIA_INSUFICIENTE",
            human_confirmation=ReviewState.PENDIENTE,
            adjudicated_status=decision.status,
        )

    return MutantClassification(
        mutant_id=mutant_id,
        task_id=task_id,
        mutation_category=category,
        diff_summary=diff_summary,
        disposition="TECHNICAL_FAILURE_EXCLUDED",
        auto_verification="AUTO_FALLO_TECNICO",
        human_confirmation=ReviewState.PENDIENTE,
        adjudicated_status=decision.status,
    )


def evaluate_c1_mutants(
    specs: dict[str, FunctionalTaskSpec] | None = None,
) -> list[MutantClassification]:
    """Evalúa todos los mutantes C1 contra C0 y separa positivos silenciosos de equivalentes/fallidos."""
    specs = specs or build_dev_task_specs()
    fixtures = get_c0_control_fixtures()
    return [
        evaluate_single_mutant(
            mutant_id=mutant_id,
            task_id=task_id,
            category=category,
            diff_summary=diff_summary,
            tags=tags,
            fn=fn,
            valid_in=fixtures[task_id][0],
            spec=specs[task_id],
        )
        for mutant_id, task_id, category, diff_summary, tags, fn in MUTANT_REGISTRY
    ]
