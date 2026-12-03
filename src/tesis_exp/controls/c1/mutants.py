"""Registro y verificación de mutantes controlados C1 (WP-02-T04).

Regla metodológica: C1 es un corpus instrumental para validar sensibilidad del arnés;
no equivale a programas C2 generados por LLM. Mutantes equivalentes o fallidos en
ejecución se excluyen de positivos silenciosos.
"""
from __future__ import annotations

from collections import defaultdict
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
from tesis_exp.contracts.task_spec import FunctionalTaskSpec
from tesis_exp.controls.c0.bank import build_dev_task_specs, get_c0_control_fixtures
from tesis_exp.oracle.classification import ExecutionOutcomeInput, classify_functional_result
from tesis_exp.oracle.comparators import TabularData
from tesis_exp.oracle.reference import run_reference


class MutantClassification(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: str = "1.0"
    mutant_id: str
    task_id: str
    corpus: Literal["C1"] = "C1"
    is_llm_c2: Literal[False] = False
    mutation_category: str
    diff_summary: str
    disposition: Literal["VALID_SILENT_MUTANT", "EQUIVALENT_EXCLUDED", "TECHNICAL_FAILURE_EXCLUDED"]
    adjudicated_status: SUTAdjudicationStatus
    defect_tags: list[DefectTag] = Field(default_factory=list)
    witness_sha256: str | None = None


def _hash_witness(obj: Any) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, default=str).encode("utf-8")).hexdigest()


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
    # Invierte el orden de tablas y filas para tomar el último registro
    rev_inputs = {
        "input_01.csv": TabularData(columns=inputs["input_02.csv"].columns, rows=tuple(reversed(inputs["input_02.csv"].rows))),
        "input_02.csv": TabularData(columns=inputs["input_01.csv"].columns, rows=tuple(reversed(inputs["input_01.csv"].rows))),
    }
    return run_reference("case_002", rev_inputs)


def mut_case_003_strict_less_than_filter(inputs: dict[str, TabularData]) -> TabularData:
    """Mutante C1: usa Length < Contract Length en lugar de <= (filtro y multiplicidad)."""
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
            if length < clen:  # BUG: < en vez de <=
                idx = length - 1
                expanded.append((
                    idx,
                    rev_order,
                    {
                        "Payment Date": start_dt.strftime("%d/%m/%Y"),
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


def evaluate_c1_mutants(
    specs: dict[str, FunctionalTaskSpec] | None = None,
) -> list[MutantClassification]:
    """Evalúa todos los mutantes C1 contra C0 y separa positivos silenciosos de equivalentes/fallidos."""
    specs = specs or build_dev_task_specs()
    fixtures = get_c0_control_fixtures()
    results: list[MutantClassification] = []

    for mutant_id, task_id, category, diff_summary, tags, fn in MUTANT_REGISTRY:
        valid_in, _ = fixtures[task_id]
        expected_c0 = run_reference(task_id, valid_in)
        spec = specs[task_id]

        try:
            actual = fn(valid_in)
            exec_in = ExecutionOutcomeInput(execution_succeeded=True, actual_output=actual)
        except Exception as exc:
            exec_in = ExecutionOutcomeInput(execution_succeeded=False, failure_reason=type(exc).__name__)
            actual = None

        cls = classify_functional_result(exec_in, expected_c0, spec)
        has_witness = cls.comparison is not None and cls.comparison.first_witness is not None
        if not has_witness and cls.comparison is not None and not cls.comparison.equivalent:
            has_witness = True

        signals = signals_from_functional_classification(
            cls,
            has_independent_witness=has_witness,
            defect_tags=tags,
        )
        decision = adjudicate_sut_status(signals)

        if decision.status == SUTAdjudicationStatus.DEFECTO_SEMANTICO_CONFIRMADO:
            disposition: Literal["VALID_SILENT_MUTANT", "EQUIVALENT_EXCLUDED", "TECHNICAL_FAILURE_EXCLUDED"] = (
                "VALID_SILENT_MUTANT"
            )
            witness_sha = _hash_witness(
                cls.comparison.first_witness if cls.comparison and cls.comparison.first_witness else {"task_id": task_id, "mutant_id": mutant_id}
            )
        elif decision.status == SUTAdjudicationStatus.CONFORME_EN_DOMINIO:
            disposition = "EQUIVALENT_EXCLUDED"
            witness_sha = None
        else:
            disposition = "TECHNICAL_FAILURE_EXCLUDED"
            witness_sha = None

        results.append(
            MutantClassification(
                mutant_id=mutant_id,
                task_id=task_id,
                mutation_category=category,
                diff_summary=diff_summary,
                disposition=disposition,
                adjudicated_status=decision.status,
                defect_tags=decision.defect_tags,
                witness_sha256=witness_sha,
            )
        )
    return results


# Evitar import no usado de defaultdict si ruff lo marca
_ = defaultdict
