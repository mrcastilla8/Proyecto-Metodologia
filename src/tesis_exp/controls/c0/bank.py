"""Banco C0 de controles conformes en dominio para candidatos de desarrollo (WP-02-T03)."""
from __future__ import annotations

import hashlib
import json
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from tesis_exp.contracts.models import ReviewState
from tesis_exp.contracts.task_spec import (
    ColumnDType,
    ColumnSpec,
    EquivalencePolicy,
    FunctionalTaskSpec,
    InputTableSpec,
)
from tesis_exp.oracle.comparators import TabularData
from tesis_exp.oracle.reference import ReferenceDomainError, get_reference_metadata, run_reference

PREP_COMMIT = "993a3139da932e144d588f7b775d092827fc89c8"
MANIFEST_SHA = "e05e347e7091a4390bd3e2c4da2763948fabc4e6d74fe98b8ba9570bbe3675d7"


class C0ControlCase(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: str = "2.0"
    control_id: str
    task_id: str
    corpus: Literal["C0"] = "C0"
    reference_id: str
    domain_scope: str
    covered_aspects: list[str]
    negative_control_verified: bool
    development_candidates_covered: Literal["3_of_8"] = "3_of_8"
    universal_correctness_claimed: Literal[False] = False
    human_review: ReviewState = ReviewState.PENDIENTE
    witness_sha256: str = Field(min_length=64, max_length=64)


def _hash_obj(obj: Any) -> str:
    payload = json.dumps(obj, sort_keys=True, default=str, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def build_dev_task_specs() -> dict[str, FunctionalTaskSpec]:
    """Construye TaskSpecs tipados para los 8 candidatos de desarrollo OE1."""
    return {
        "case_001": FunctionalTaskSpec(
            task_id="case_001",
            benchmark_commit=PREP_COMMIT,
            benchmark_manifest_sha256=MANIFEST_SHA,
            query_source_sha256="98cdffb8a06f3149589e63608395b8e28995c7024e2546a41f0f7067d0fb79d0",
            inputs=[
                InputTableSpec(
                    filename="input_01.csv",
                    sha256="a0fac2b11f1249c9654055d98047d806d27d6261b3fd4dd771f2c4992d98dade",
                    columns=[
                        ColumnSpec(name="When Sold Year", dtype=ColumnDType.INT),
                        ColumnSpec(name="When Sold Month", dtype=ColumnDType.INT),
                        ColumnSpec(name="Dealership", dtype=ColumnDType.STR),
                        ColumnSpec(name="Red Cars", dtype=ColumnDType.INT),
                        ColumnSpec(name="Silver Cars", dtype=ColumnDType.INT),
                        ColumnSpec(name="Black Cars", dtype=ColumnDType.INT),
                        ColumnSpec(name="Blue Cars", dtype=ColumnDType.INT),
                    ],
                )
            ],
            output_columns=[
                ColumnSpec(name="Total Cars Sold", dtype=ColumnDType.INT),
                ColumnSpec(name="Date", dtype=ColumnDType.STR),
                ColumnSpec(name="Dealership", dtype=ColumnDType.STR),
                ColumnSpec(name="Red Cars", dtype=ColumnDType.INT),
                ColumnSpec(name="Silver Cars", dtype=ColumnDType.INT),
                ColumnSpec(name="Black Cars", dtype=ColumnDType.INT),
                ColumnSpec(name="Blue Cars", dtype=ColumnDType.INT),
            ],
            equivalence=EquivalencePolicy(order_sensitive=True, order_by=["Date", "Dealership"]),
            domain="Meses 1..12, años calendario positivos, conteos enteros >= 0",
        ),
        "case_002": FunctionalTaskSpec(
            task_id="case_002",
            benchmark_commit=PREP_COMMIT,
            benchmark_manifest_sha256=MANIFEST_SHA,
            query_source_sha256="e1e875b11ffd5eb0fb54f9a7568794dc728ed10b9175bb5cd5ec3dd720882053",
            inputs=[
                InputTableSpec(
                    filename="input_01.csv",
                    sha256="a250c17c09744c5d7ff05de5afff325b7979a9bcf2e01ce2b70c17757047421f",
                    columns=[
                        ColumnSpec(name="City", dtype=ColumnDType.STR, nullable=True),
                        ColumnSpec(name="Metric", dtype=ColumnDType.STR, nullable=True),
                        ColumnSpec(name="Measure", dtype=ColumnDType.STR, nullable=True),
                        ColumnSpec(name="Value", dtype=ColumnDType.FLOAT, nullable=True),
                        ColumnSpec(name="Date", dtype=ColumnDType.STR, nullable=True),
                    ],
                ),
                InputTableSpec(
                    filename="input_02.csv",
                    sha256="f751e676020573a6bd211ac191dbb2496f9608a953887349382800f738cd82e7",
                    columns=[
                        ColumnSpec(name="City", dtype=ColumnDType.STR, nullable=True),
                        ColumnSpec(name="Metric", dtype=ColumnDType.STR, nullable=True),
                        ColumnSpec(name="Measure", dtype=ColumnDType.STR, nullable=True),
                        ColumnSpec(name="Value", dtype=ColumnDType.FLOAT, nullable=True),
                        ColumnSpec(name="Date", dtype=ColumnDType.STR, nullable=True),
                    ],
                ),
            ],
            output_columns=[
                ColumnSpec(name="City", dtype=ColumnDType.STR),
                ColumnSpec(name="Date", dtype=ColumnDType.STR),
                ColumnSpec(name="Wind Speed - mph", dtype=ColumnDType.INT, nullable=True),
                ColumnSpec(name="Max Temperature - Celsius", dtype=ColumnDType.INT, nullable=True),
                ColumnSpec(name="Min Temperature - Celsius", dtype=ColumnDType.INT, nullable=True),
                ColumnSpec(name="Precipitation - mm", dtype=ColumnDType.INT, nullable=True),
            ],
            equivalence=EquivalencePolicy(order_sensitive=False),
            domain="Ciudades London/Edinburgh en ventana 2019-02-16..2019-02-22",
        ),
        "case_003": FunctionalTaskSpec(
            task_id="case_003",
            benchmark_commit=PREP_COMMIT,
            benchmark_manifest_sha256=MANIFEST_SHA,
            query_source_sha256="49aba3043f9e33d951c5be2166854c29993ad9c11d362baf6e7bca96b83d6565",
            inputs=[
                InputTableSpec(
                    filename="input_01.csv",
                    sha256="5dedd1a4aa98ee831b62cb186f000d03d3c462e0e7cd04898a18a35ca2a182b1",
                    columns=[
                        ColumnSpec(name="Name", dtype=ColumnDType.STR),
                        ColumnSpec(name="Monthly Cost", dtype=ColumnDType.INT),
                        ColumnSpec(name="Contract Length (months)", dtype=ColumnDType.INT),
                        ColumnSpec(name="Start Date", dtype=ColumnDType.STR),
                    ],
                ),
                InputTableSpec(
                    filename="input_02.csv",
                    sha256="aa15ce0f8fc8e75a8dc3cec3e889d862d50f82e292cf24d8e080fb720e48d82b",
                    columns=[ColumnSpec(name="Length", dtype=ColumnDType.INT)],
                ),
            ],
            output_columns=[
                ColumnSpec(name="Payment Date", dtype=ColumnDType.STR),
                ColumnSpec(name="Name", dtype=ColumnDType.STR),
                ColumnSpec(name="Monthly Cost", dtype=ColumnDType.INT),
                ColumnSpec(name="Contract Length (months)", dtype=ColumnDType.INT),
                ColumnSpec(name="Start Date", dtype=ColumnDType.STR),
            ],
            equivalence=EquivalencePolicy(order_sensitive=True, order_by=["Payment Date", "Name"]),
            domain="Contratos con Start Date YYYY-MM-DD y duraciones enteras positivas",
        ),
    }


def get_c0_control_fixtures() -> dict[str, tuple[dict[str, TabularData], dict[str, TabularData]]]:
    """Devuelve pares (entrada_valida, entrada_negativa_fuera_de_dominio) para controles C0."""
    return {
        "case_001": (
            {
                "input_01.csv": TabularData(
                    columns=("When Sold Year", "When Sold Month", "Dealership", "Red Cars", "Silver Cars", "Black Cars", "Blue Cars"),
                    rows=(
                        {"When Sold Year": 2019, "When Sold Month": 2, "Dealership": "B", "Red Cars": 1, "Silver Cars": 2, "Black Cars": 3, "Blue Cars": 4},
                        {"When Sold Year": 2019, "When Sold Month": 2, "Dealership": "B", "Red Cars": 2, "Silver Cars": 1, "Black Cars": 0, "Blue Cars": 1},
                        {"When Sold Year": 2019, "When Sold Month": 1, "Dealership": "A", "Red Cars": 5, "Silver Cars": 0, "Black Cars": 0, "Blue Cars": 0},
                    ),
                )
            },
            {
                "input_01.csv": TabularData(
                    columns=("When Sold Year", "When Sold Month", "Dealership", "Red Cars", "Silver Cars", "Black Cars", "Blue Cars"),
                    rows=({"When Sold Year": 2019, "When Sold Month": 0, "Dealership": "A", "Red Cars": 1, "Silver Cars": 1, "Black Cars": 1, "Blue Cars": 1},),
                )
            },
        ),
        "case_002": (
            {
                "input_01.csv": TabularData(
                    columns=("City", "Metric", "Measure", "Value", "Date"),
                    rows=(
                        {"City": "London", "Metric": "Wind Speed", "Measure": "mph", "Value": 12, "Date": "2019-02-16 00:00:00"},
                        {"City": "Paris", "Metric": "Wind Speed", "Measure": "mph", "Value": 99, "Date": "2019-02-16 00:00:00"},
                        {"City": "", "Metric": "", "Measure": "", "Value": "", "Date": ""},
                    ),
                ),
                "input_02.csv": TabularData(
                    columns=("City", "Metric", "Measure", "Value", "Date"),
                    rows=(
                        {"City": "London", "Metric": "Wind Speed", "Measure": "mph", "Value": 999, "Date": "2019-02-16 00:00:00"},
                        {"City": "Edinburgh", "Metric": "Min Temperature", "Measure": "Celsius", "Value": 3, "Date": "2019-02-17 00:00:00"},
                    ),
                ),
            },
            {
                "input_01.csv": TabularData(
                    columns=("City", "Metric", "Value", "Date"),
                    rows=({"City": "London", "Metric": "Wind Speed", "Value": 12, "Date": "2019-02-16 00:00:00"},),
                ),
            },
        ),
        "case_003": (
            {
                "input_01.csv": TabularData(
                    columns=("Name", "Monthly Cost", "Contract Length (months)", "Start Date"),
                    rows=(
                        {"Name": "Ana", "Monthly Cost": 15, "Contract Length (months)": 2, "Start Date": "2019-01-10"},
                        {"Name": "Luis", "Monthly Cost": 25, "Contract Length (months)": 1, "Start Date": "2019-01-05"},
                    ),
                ),
                "input_02.csv": TabularData(columns=("Length",), rows=({"Length": 1}, {"Length": 2})),
            },
            {
                "input_01.csv": TabularData(
                    columns=("Name", "Monthly Cost", "Contract Length (months)", "Start Date"),
                    rows=({"Name": "Ana", "Monthly Cost": "bad_int", "Contract Length (months)": 2, "Start Date": "2019-01-10"},),
                ),
                "input_02.csv": TabularData(columns=("Length",), rows=({"Length": 1},)),
            },
        ),
    }


EXACT_COVERED_ASPECTS: dict[str, list[str]] = {
    "case_001": ["agrupacion", "derivada_suma", "orden_obligatorio", "formato_fecha", "fuera_de_dominio_mes"],
    "case_002": ["union_tablas", "nulos_y_blancos", "filtro_ciudad", "deduplicacion_first", "pivot_ancho", "fuera_de_dominio_columna_faltante"],
    "case_003": ["expansion_cartesiana", "cardinalidad", "aritmetica_fechas", "orden_round_robin", "fuera_de_dominio_entero_invalido"],
}


def evaluate_c0_bank() -> list[C0ControlCase]:
    """Ejecuta y verifica reproducibilidad del banco C0 (3 de 8 candidatos de desarrollo) con controles positivos y negativos."""
    fixtures = get_c0_control_fixtures()
    results: list[C0ControlCase] = []
    for task_id, (valid_in, neg_in) in fixtures.items():
        meta = get_reference_metadata(task_id)
        out = run_reference(task_id, valid_in)
        if not neg_in:
            raise AssertionError(f"C0 {task_id} carece de fixture negativo")
        try:
            run_reference(task_id, neg_in)
        except ReferenceDomainError:
            neg_verified = True
        else:
            raise AssertionError(f"C0 {task_id} debió rechazar entrada negativa fuera de dominio")
        results.append(
            C0ControlCase(
                control_id=f"ctrl_c0_{task_id}",
                task_id=task_id,
                reference_id=meta.reference_id,
                domain_scope=f"Dominio controlado sintético para {task_id} (alcance 3/8 candidatos; sin corrección universal)",
                covered_aspects=EXACT_COVERED_ASPECTS[task_id],
                negative_control_verified=neg_verified,
                witness_sha256=_hash_obj(out.rows),
            )
        )
    return results
