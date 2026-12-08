"""Banco C0 de controles conformes en dominio para los 8 candidatos de desarrollo (WP-02-T03)."""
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
from tesis_exp.oracle.comparators import TabularData, compare_against_spec
from tesis_exp.oracle.reference import ReferenceDomainError, get_reference_metadata, run_reference

PREP_COMMIT = "993a3139da932e144d588f7b775d092827fc89c8"
MANIFEST_SHA = "e05e347e7091a4390bd3e2c4da2763948fabc4e6d74fe98b8ba9570bbe3675d7"


class C0ControlFixtureBundle(BaseModel):
    """Paquete de fixtures independientes para un caso C0: positivo, frontera y negativo."""

    model_config = ConfigDict(extra="forbid", frozen=True, arbitrary_types_allowed=True)

    task_id: str
    positive_input: dict[str, TabularData]
    positive_expected: TabularData
    boundary_input: dict[str, TabularData]
    boundary_expected: TabularData
    negative_input: dict[str, TabularData]
    declared_limitations: list[str]


class C0ControlCase(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: str = "3.0"
    control_id: str
    task_id: str
    corpus: Literal["C0"] = "C0"
    reference_id: str
    domain_scope: str
    covered_aspects: list[str]
    positive_verified: bool
    boundary_verified: bool
    negative_control_verified: bool
    development_candidates_covered: Literal["8_of_8"] = "8_of_8"
    universal_correctness_claimed: Literal[False] = False
    human_review: ReviewState = ReviewState.RESTRINGIDO
    input_sha256: str = Field(min_length=64, max_length=64)
    expected_output_sha256: str = Field(min_length=64, max_length=64)
    boundary_input_sha256: str = Field(min_length=64, max_length=64)
    witness_sha256: str = Field(min_length=64, max_length=64)
    declared_limitations: list[str] = Field(min_length=1)


def _hash_obj(obj: Any) -> str:
    payload = json.dumps(obj, sort_keys=True, default=str, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _serialize_inputs(inputs: dict[str, TabularData]) -> dict[str, Any]:
    return {k: {"columns": list(v.columns), "rows": list(v.rows)} for k, v in sorted(inputs.items())}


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
            human_review=ReviewState.RESTRINGIDO,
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
            human_review=ReviewState.APROBADO,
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
            human_review=ReviewState.APROBADO,
        ),
        "case_009": FunctionalTaskSpec(
            task_id="case_009",
            benchmark_commit=PREP_COMMIT,
            benchmark_manifest_sha256=MANIFEST_SHA,
            query_source_sha256="981e06c319c66518e5e80c47ff2fb7285879e87693d8aa960f7d064cbe2d42c5",
            inputs=[
                InputTableSpec(
                    filename="input_01.csv",
                    sha256="bf98319f9007a8f34c7c415460e8feffa5d5fe83b132134cac9338bf554a9e6f",
                    columns=[ColumnSpec(name="Tweet", dtype=ColumnDType.STR)],
                ),
                InputTableSpec(
                    filename="input_02.csv",
                    sha256="7b0268f00c83a53078446df75b4a0ebf58ecf2cc1f007e2dabf29d6262fc078b",
                    columns=[
                        ColumnSpec(name="Rank", dtype=ColumnDType.INT),
                        ColumnSpec(name="Word", dtype=ColumnDType.STR),
                    ],
                ),
            ],
            output_columns=[
                ColumnSpec(name="Words", dtype=ColumnDType.STR),
                ColumnSpec(name="Tweet", dtype=ColumnDType.STR),
            ],
            equivalence=EquivalencePolicy(order_sensitive=False),
            domain="Tweets no nulos tokenizados alfabéticamente y tabla de stop-words",
            human_review=ReviewState.APROBADO,
        ),
        "case_014": FunctionalTaskSpec(
            task_id="case_014",
            contract_version="1.1.0",
            benchmark_commit=PREP_COMMIT,
            benchmark_manifest_sha256=MANIFEST_SHA,
            query_source_sha256="292e148985b341f70aa2961ecb3be711cea092c391680aff302fddb0c50d3ae9",
            inputs=[
                InputTableSpec(
                    filename="input_01.csv",
                    sha256="c89baeb634a9a8c038cacbebfb878a4238ed59769ccc0d60596019e4dd9f6444",
                    columns=[
                        ColumnSpec(name="TicketID", dtype=ColumnDType.INT),
                        ColumnSpec(name="Date", dtype=ColumnDType.STR),
                        ColumnSpec(name="MemberID", dtype=ColumnDType.INT, nullable=True),
                        ColumnSpec(name="Desc", dtype=ColumnDType.STR),
                        ColumnSpec(name="Price", dtype=ColumnDType.FLOAT, nullable=True),
                        ColumnSpec(name="Type", dtype=ColumnDType.STR),
                    ],
                )
            ],
            output_columns=[
                ColumnSpec(name="Total Ticket Price", dtype=ColumnDType.FLOAT),
                ColumnSpec(name="Ticket Price Variance to Meal Deal Earnings", dtype=ColumnDType.FLOAT),
                ColumnSpec(name="Total Meal Deal Earnings", dtype=ColumnDType.FLOAT),
                ColumnSpec(name="Total Excess", dtype=ColumnDType.FLOAT),
                ColumnSpec(name="TicketID", dtype=ColumnDType.INT),
                ColumnSpec(name="MemberID", dtype=ColumnDType.INT),
            ],
            equivalence=EquivalencePolicy(order_sensitive=False, default_float_atol=1e-6),
            domain="Tickets con TicketID entero, imputación Price=1.5 / MemberID=0 y redondeo binary64 (v1.1.0)",
            human_review=ReviewState.RESTRINGIDO,
        ),
        "case_019": FunctionalTaskSpec(
            task_id="case_019",
            benchmark_commit=PREP_COMMIT,
            benchmark_manifest_sha256=MANIFEST_SHA,
            query_source_sha256="0cf4700b3ca90a4b0ca1d7608fcb845a1834c2a20a75b62a45c065965cce53b1",
            inputs=[
                InputTableSpec(
                    filename="input_01.csv",
                    sha256="e437888f26c5a64991801961a4db283bcc6fcbf1359a002777a5911213db852f",
                    columns=[
                        ColumnSpec(name="Rank", dtype=ColumnDType.INT),
                        ColumnSpec(name="Rider", dtype=ColumnDType.STR),
                        ColumnSpec(name="Rider No.", dtype=ColumnDType.INT),
                        ColumnSpec(name="Team", dtype=ColumnDType.STR),
                        ColumnSpec(name="Times", dtype=ColumnDType.STR),
                        ColumnSpec(name="Gap", dtype=ColumnDType.STR),
                    ],
                )
            ],
            output_columns=[
                ColumnSpec(name="Team Avg Gap in Mins", dtype=ColumnDType.INT),
                ColumnSpec(name="Team", dtype=ColumnDType.STR),
                ColumnSpec(name="Number of Riders", dtype=ColumnDType.INT),
            ],
            equivalence=EquivalencePolicy(order_sensitive=True, order_by=["Team Avg Gap in Mins", "Team"]),
            domain="Equipos con formato Gap válido ('-' o ±HHh MM' SS''), >=7 corredores y floor(avg) <= 100",
            human_review=ReviewState.APROBADO,
        ),
        "case_022": FunctionalTaskSpec(
            task_id="case_022",
            benchmark_commit=PREP_COMMIT,
            benchmark_manifest_sha256=MANIFEST_SHA,
            query_source_sha256="ba756d805912820fe9c82dc217ebc402323207e6cdccbca4b4f371481e2f09e6",
            inputs=[
                InputTableSpec(
                    filename="input_01.csv",
                    sha256="aef0b781945e6548832d813abab88d9634e71e7ee9b9bd3ecefae284ceeb5158",
                    columns=[
                        ColumnSpec(name="Date", dtype=ColumnDType.STR),
                        ColumnSpec(name="Sales", dtype=ColumnDType.FLOAT),
                    ],
                )
            ],
            output_columns=[
                ColumnSpec(name="Date", dtype=ColumnDType.STR),
                ColumnSpec(name="Sales", dtype=ColumnDType.FLOAT),
                ColumnSpec(name="Moving Avg Sales", dtype=ColumnDType.FLOAT, nullable=True),
            ],
            equivalence=EquivalencePolicy(order_sensitive=True, order_by=["Date"], default_float_atol=1e-6),
            domain="Fechas DD/MM/YYYY ordenables cronológicamente y ventas numéricas no nulas",
            human_review=ReviewState.RESTRINGIDO,
        ),
        "case_032": FunctionalTaskSpec(
            task_id="case_032",
            benchmark_commit=PREP_COMMIT,
            benchmark_manifest_sha256=MANIFEST_SHA,
            query_source_sha256="4c837826879d3e02c2ef7e45936e5558e8552d50786e77a989b77ac72e68fabb",
            inputs=[
                InputTableSpec(
                    filename="input_01.csv",
                    sha256="546257186e0d5fac85cffa18cea04e67af739d9b0fc0b9da9ce04457e395afc0",
                    columns=[
                        ColumnSpec(name="Customer", dtype=ColumnDType.STR),
                        ColumnSpec(name="Address", dtype=ColumnDType.STR),
                        ColumnSpec(name="Product 1", dtype=ColumnDType.STR, nullable=True),
                        ColumnSpec(name="Sales", dtype=ColumnDType.INT, nullable=True),
                        ColumnSpec(name="Product 2", dtype=ColumnDType.STR, nullable=True),
                        ColumnSpec(name="Sales.1", dtype=ColumnDType.INT, nullable=True),
                    ],
                )
            ],
            output_columns=[
                ColumnSpec(name="Property Number", dtype=ColumnDType.INT),
                ColumnSpec(name="Town", dtype=ColumnDType.STR),
                ColumnSpec(name="Postal Code", dtype=ColumnDType.STR),
                ColumnSpec(name="Country", dtype=ColumnDType.STR),
                ColumnSpec(name="Customer", dtype=ColumnDType.STR),
                ColumnSpec(name="Product", dtype=ColumnDType.STR),
                ColumnSpec(name="Sales", dtype=ColumnDType.INT),
            ],
            equivalence=EquivalencePolicy(order_sensitive=False),
            domain="Direcciones con 4 componentes separados por coma y número de propiedad entero",
            human_review=ReviewState.APROBADO,
        ),
    }


def get_c0_full_control_suite() -> dict[str, C0ControlFixtureBundle]:
    """Devuelve controles positivos, expectativas independientes, fronteras y negativos para los 8 casos."""
    return {
        "case_001": C0ControlFixtureBundle(
            task_id="case_001",
            positive_input={
                "input_01.csv": TabularData(
                    columns=("When Sold Year", "When Sold Month", "Dealership", "Red Cars", "Silver Cars", "Black Cars", "Blue Cars"),
                    rows=(
                        {"When Sold Year": 2019, "When Sold Month": 2, "Dealership": "B", "Red Cars": 1, "Silver Cars": 2, "Black Cars": 3, "Blue Cars": 4},
                        {"When Sold Year": 2019, "When Sold Month": 2, "Dealership": "B", "Red Cars": 2, "Silver Cars": 1, "Black Cars": 0, "Blue Cars": 1},
                        {"When Sold Year": 2019, "When Sold Month": 1, "Dealership": "A", "Red Cars": 5, "Silver Cars": 0, "Black Cars": 0, "Blue Cars": 0},
                    ),
                )
            },
            positive_expected=TabularData(
                columns=("Total Cars Sold", "Date", "Dealership", "Red Cars", "Silver Cars", "Black Cars", "Blue Cars"),
                rows=(
                    {"Total Cars Sold": 5, "Date": "01/01/2019", "Dealership": "A", "Red Cars": 5, "Silver Cars": 0, "Black Cars": 0, "Blue Cars": 0},
                    {"Total Cars Sold": 14, "Date": "01/02/2019", "Dealership": "B", "Red Cars": 3, "Silver Cars": 3, "Black Cars": 3, "Blue Cars": 5},
                ),
            ),
            boundary_input={
                "input_01.csv": TabularData(
                    columns=("When Sold Year", "When Sold Month", "Dealership", "Red Cars", "Silver Cars", "Black Cars", "Blue Cars"),
                    rows=(
                        {"When Sold Year": 2018, "When Sold Month": 10, "Dealership": "A", "Red Cars": 1, "Silver Cars": 0, "Black Cars": 0, "Blue Cars": 0},
                        {"When Sold Year": 2019, "When Sold Month": 1, "Dealership": "A", "Red Cars": 2, "Silver Cars": 0, "Black Cars": 0, "Blue Cars": 0},
                    ),
                )
            },
            boundary_expected=TabularData(
                columns=("Total Cars Sold", "Date", "Dealership", "Red Cars", "Silver Cars", "Black Cars", "Blue Cars"),
                rows=(
                    {"Total Cars Sold": 2, "Date": "01/01/2019", "Dealership": "A", "Red Cars": 2, "Silver Cars": 0, "Black Cars": 0, "Blue Cars": 0},
                    {"Total Cars Sold": 1, "Date": "01/10/2018", "Dealership": "A", "Red Cars": 1, "Silver Cars": 0, "Black Cars": 0, "Blue Cars": 0},
                ),
            ),
            negative_input={
                "input_01.csv": TabularData(
                    columns=("When Sold Year", "When Sold Month", "Dealership", "Red Cars", "Silver Cars", "Black Cars", "Blue Cars"),
                    rows=({"When Sold Year": 2019, "When Sold Month": 0, "Dealership": "A", "Red Cars": 1, "Silver Cars": 1, "Black Cars": 1, "Blue Cars": 1},),
                )
            },
            declared_limitations=[
                "Orden lexicográfico DD/MM/YYYY vs cronológico abierto por decisión humana RESTRINGIDA (2026-12-08); no afirma corrección universal."
            ],
        ),
        "case_002": C0ControlFixtureBundle(
            task_id="case_002",
            positive_input={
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
            positive_expected=TabularData(
                columns=("City", "Date", "Wind Speed - mph", "Max Temperature - Celsius", "Min Temperature - Celsius", "Precipitation - mm"),
                rows=(
                    {"City": "Edinburgh", "Date": "17/02/2019", "Wind Speed - mph": None, "Max Temperature - Celsius": None, "Min Temperature - Celsius": 3, "Precipitation - mm": None},
                    {"City": "London", "Date": "16/02/2019", "Wind Speed - mph": 12, "Max Temperature - Celsius": None, "Min Temperature - Celsius": None, "Precipitation - mm": None},
                ),
            ),
            boundary_input={
                "input_01.csv": TabularData(
                    columns=("City", "Metric", "Measure", "Value", "Date"),
                    rows=(
                        {"City": "London", "Metric": "Precipitation", "Measure": "mm", "Value": 2.6, "Date": "2019-02-22"},
                        {"City": "London", "Metric": "Precipitation", "Measure": "mm", "Value": 9.0, "Date": "2019-02-23"},
                    ),
                )
            },
            boundary_expected=TabularData(
                columns=("City", "Date", "Wind Speed - mph", "Max Temperature - Celsius", "Min Temperature - Celsius", "Precipitation - mm"),
                rows=(
                    {"City": "London", "Date": "22/02/2019", "Wind Speed - mph": None, "Max Temperature - Celsius": None, "Min Temperature - Celsius": None, "Precipitation - mm": 3},
                ),
            ),
            negative_input={
                "input_01.csv": TabularData(
                    columns=("City", "Metric", "Value", "Date"),
                    rows=({"City": "London", "Metric": "Wind Speed", "Value": 12, "Date": "2019-02-16 00:00:00"},),
                )
            },
            declared_limitations=["Válido únicamente para ciudades London/Edinburgh y ventana 2019-02-16..2019-02-22."],
        ),
        "case_003": C0ControlFixtureBundle(
            task_id="case_003",
            positive_input={
                "input_01.csv": TabularData(
                    columns=("Name", "Monthly Cost", "Contract Length (months)", "Start Date"),
                    rows=(
                        {"Name": "Ana", "Monthly Cost": 15, "Contract Length (months)": 2, "Start Date": "2019-01-10"},
                        {"Name": "Luis", "Monthly Cost": 25, "Contract Length (months)": 1, "Start Date": "2019-01-05"},
                    ),
                ),
                "input_02.csv": TabularData(columns=("Length",), rows=({"Length": 1}, {"Length": 2})),
            },
            positive_expected=TabularData(
                columns=("Payment Date", "Name", "Monthly Cost", "Contract Length (months)", "Start Date"),
                rows=(
                    {"Payment Date": "05/01/2019", "Name": "Luis", "Monthly Cost": 25, "Contract Length (months)": 1, "Start Date": "05/01/2019"},
                    {"Payment Date": "10/01/2019", "Name": "Ana", "Monthly Cost": 15, "Contract Length (months)": 2, "Start Date": "10/01/2019"},
                    {"Payment Date": "10/02/2019", "Name": "Ana", "Monthly Cost": 15, "Contract Length (months)": 2, "Start Date": "10/01/2019"},
                ),
            ),
            boundary_input={
                "input_01.csv": TabularData(
                    columns=("Name", "Monthly Cost", "Contract Length (months)", "Start Date"),
                    rows=({"Name": "FinMes", "Monthly Cost": 50, "Contract Length (months)": 2, "Start Date": "2019-01-31"},),
                ),
                "input_02.csv": TabularData(columns=("Length",), rows=({"Length": 1}, {"Length": 2})),
            },
            boundary_expected=TabularData(
                columns=("Payment Date", "Name", "Monthly Cost", "Contract Length (months)", "Start Date"),
                rows=(
                    {"Payment Date": "31/01/2019", "Name": "FinMes", "Monthly Cost": 50, "Contract Length (months)": 2, "Start Date": "31/01/2019"},
                    {"Payment Date": "28/02/2019", "Name": "FinMes", "Monthly Cost": 50, "Contract Length (months)": 2, "Start Date": "31/01/2019"},
                ),
            ),
            negative_input={
                "input_01.csv": TabularData(
                    columns=("Name", "Monthly Cost", "Contract Length (months)", "Start Date"),
                    rows=({"Name": "Ana", "Monthly Cost": "bad_int", "Contract Length (months)": 2, "Start Date": "2019-01-10"},),
                ),
                "input_02.csv": TabularData(columns=("Length",), rows=({"Length": 1},)),
            },
            declared_limitations=["Sujeto a ajuste de fin de mes calendario (2019-01-31 -> 28/02/2019)."],
        ),
        "case_009": C0ControlFixtureBundle(
            task_id="case_009",
            positive_input={
                "input_01.csv": TabularData(columns=("Tweet",), rows=({"Tweet": "@C&BSudsCo Great soap, the great SOAP!"},)),
                "input_02.csv": TabularData(columns=("Rank", "Word"), rows=({"Rank": 1, "Word": "the"},)),
            },
            positive_expected=TabularData(
                columns=("Words", "Tweet"),
                rows=(
                    {"Words": "Great", "Tweet": " Great soap, the great SOAP!"},
                    {"Words": "soap", "Tweet": " Great soap, the great SOAP!"},
                    {"Words": "great", "Tweet": " Great soap, the great SOAP!"},
                    {"Words": "SOAP", "Tweet": " Great soap, the great SOAP!"},
                ),
            ),
            boundary_input={
                "input_01.csv": TabularData(columns=("Tweet",), rows=({"Tweet": "@C&BSudsCo 123 the THE!"},)),
                "input_02.csv": TabularData(columns=("Rank", "Word"), rows=({"Rank": 1, "Word": "the"},)),
            },
            boundary_expected=TabularData(columns=("Words", "Tweet"), rows=()),
            negative_input={
                "input_01.csv": TabularData(columns=("Tweet",), rows=({"Tweet": None},)),
                "input_02.csv": TabularData(columns=("Rank", "Word"), rows=({"Rank": 1, "Word": "the"},)),
            },
            declared_limitations=["Tokenización alfabética literal preservando distinción de mayúsculas por tweet."],
        ),
        "case_014": C0ControlFixtureBundle(
            task_id="case_014",
            positive_input={
                "input_01.csv": TabularData(
                    columns=("TicketID", "Date", "MemberID", "Desc", "Price", "Type"),
                    rows=(
                        {"TicketID": 1, "Date": "01/01/2019", "MemberID": "", "Desc": "D", "Price": "", "Type": "Drink"},
                        {"TicketID": 1, "Date": "01/01/2019", "MemberID": "", "Desc": "M", "Price": 4.0, "Type": "Main"},
                        {"TicketID": 1, "Date": "01/01/2019", "MemberID": "", "Desc": "S", "Price": 1.0, "Type": "Snack"},
                        {"TicketID": 2, "Date": "01/01/2019", "MemberID": 9, "Desc": "D", "Price": 2.0, "Type": "Drink"},
                    ),
                )
            },
            positive_expected=TabularData(
                columns=("Total Ticket Price", "Ticket Price Variance to Meal Deal Earnings", "Total Meal Deal Earnings", "Total Excess", "TicketID", "MemberID"),
                rows=(
                    {"Total Ticket Price": 6.5, "Ticket Price Variance to Meal Deal Earnings": 1.5, "Total Meal Deal Earnings": 5.0, "Total Excess": 0.0, "TicketID": 1, "MemberID": 0},
                ),
            ),
            boundary_input={
                "input_01.csv": TabularData(
                    columns=("TicketID", "Date", "MemberID", "Desc", "Price", "Type"),
                    rows=(
                        {"TicketID": 10, "Date": "01/01/2019", "MemberID": None, "Desc": "D", "Price": None, "Type": "Drink"},
                        {"TicketID": 10, "Date": "01/01/2019", "MemberID": 0, "Desc": "M", "Price": 4.0, "Type": "Main"},
                        {"TicketID": 10, "Date": "01/01/2019", "MemberID": 0, "Desc": "S1", "Price": 10.0, "Type": "Snack"},
                        {"TicketID": 10, "Date": "01/01/2019", "MemberID": 0, "Desc": "S2", "Price": 17.15, "Type": "Snack"},
                    ),
                )
            },
            boundary_expected=TabularData(
                columns=("Total Ticket Price", "Ticket Price Variance to Meal Deal Earnings", "Total Meal Deal Earnings", "Total Excess", "TicketID", "MemberID"),
                rows=(
                    {"Total Ticket Price": 32.65, "Ticket Price Variance to Meal Deal Earnings": 14.07, "Total Meal Deal Earnings": 5.0, "Total Excess": 13.58, "TicketID": 10, "MemberID": 0},
                ),
            ),
            negative_input={
                "input_01.csv": TabularData(
                    columns=("TicketID", "Date", "MemberID", "Desc", "Price", "Type"),
                    rows=({"TicketID": "bad_id", "Date": "01/01/2019", "MemberID": 1, "Desc": "D", "Price": 1.5, "Type": "Drink"},),
                )
            },
            declared_limitations=["Semántica pandas/NumPy binary64 en v1.1.0 (v1.0.0 preservado); no autoriza atol=0.01."],
        ),
        "case_019": C0ControlFixtureBundle(
            task_id="case_019",
            positive_input={
                "input_01.csv": TabularData(
                    columns=("Rank", "Rider", "Rider No.", "Team", "Times", "Gap"),
                    rows=tuple(
                        {"Rank": i, "Rider": f"R{i}", "Rider No.": i, "Team": "SKY", "Times": "10h", "Gap": "-" if i == 1 else "+ 00h 02' 00''"}
                        for i in range(1, 8)
                    ),
                )
            },
            positive_expected=TabularData(
                columns=("Team Avg Gap in Mins", "Team", "Number of Riders"),
                rows=({"Team Avg Gap in Mins": 1, "Team": "SKY", "Number of Riders": 7},),
            ),
            boundary_input={
                "input_01.csv": TabularData(
                    columns=("Rank", "Rider", "Rider No.", "Team", "Times", "Gap"),
                    rows=(
                        *(
                            {"Rank": i, "Rider": f"A{i}", "Rider No.": i, "Team": "ALPHA", "Times": "10h", "Gap": "+ 01h 40' 00''"}
                            for i in range(1, 8)
                        ),
                        *(
                            {"Rank": i, "Rider": f"B{i}", "Rider No.": i, "Team": "BETA", "Times": "10h", "Gap": "+ 01h 41' 00''"}
                            for i in range(1, 8)
                        ),
                        *(
                            {"Rank": i, "Rider": f"S{i}", "Rider No.": i, "Team": "SMALL", "Times": "10h", "Gap": "-"}
                            for i in range(1, 7)
                        ),
                    ),
                )
            },
            boundary_expected=TabularData(
                columns=("Team Avg Gap in Mins", "Team", "Number of Riders"),
                rows=({"Team Avg Gap in Mins": 100, "Team": "ALPHA", "Number of Riders": 7},),
            ),
            negative_input={
                "input_01.csv": TabularData(
                    columns=("Rank", "Rider", "Rider No.", "Team", "Times", "Gap"),
                    rows=({"Rank": 1, "Rider": "R1", "Rider No.": 1, "Team": "SKY", "Times": "10h", "Gap": "bad_gap"},),
                )
            },
            declared_limitations=["Requiere >=7 corredores por equipo y floor(avg_min) <= 100."],
        ),
        "case_022": C0ControlFixtureBundle(
            task_id="case_022",
            positive_input={
                "input_01.csv": TabularData(
                    columns=("Date", "Sales"),
                    rows=tuple({"Date": f"0{i}/01/2019", "Sales": float(i * 10)} for i in range(7, 0, -1)),
                )
            },
            positive_expected=TabularData(
                columns=("Date", "Sales", "Moving Avg Sales"),
                rows=(
                    {"Date": "01/01/2019", "Sales": 10.0, "Moving Avg Sales": None},
                    {"Date": "02/01/2019", "Sales": 20.0, "Moving Avg Sales": None},
                    {"Date": "03/01/2019", "Sales": 30.0, "Moving Avg Sales": None},
                    {"Date": "04/01/2019", "Sales": 40.0, "Moving Avg Sales": None},
                    {"Date": "05/01/2019", "Sales": 50.0, "Moving Avg Sales": None},
                    {"Date": "06/01/2019", "Sales": 60.0, "Moving Avg Sales": None},
                    {"Date": "07/01/2019", "Sales": 70.0, "Moving Avg Sales": 40.0},
                ),
            ),
            boundary_input={
                "input_01.csv": TabularData(
                    columns=("Date", "Sales"),
                    rows=tuple({"Date": f"0{i}/01/2019", "Sales": 20.25} for i in range(1, 7)),
                )
            },
            boundary_expected=TabularData(
                columns=("Date", "Sales", "Moving Avg Sales"),
                rows=tuple({"Date": f"0{i}/01/2019", "Sales": 20.25, "Moving Avg Sales": None} for i in range(1, 7)),
            ),
            negative_input={
                "input_01.csv": TabularData(
                    columns=("Date", "Sales"),
                    rows=({"Date": "2019-01-01", "Sales": 10.0},),
                )
            },
            declared_limitations=["Exige orden cronológico real para ventana de 7 filas; contraste contenido/orden separado contra GT."],
        ),
        "case_032": C0ControlFixtureBundle(
            task_id="case_032",
            positive_input={
                "input_01.csv": TabularData(
                    columns=("Customer", "Address", "Product 1", "Sales", "Product 2", "Sales.1"),
                    rows=({"Customer": "Ana", "Address": "10 Main St, Leeds, LS1, UK", "Product 1": "Soap-Bar", "Sales": 5, "Product 2": "Bath-Oil", "Sales.1": 3},),
                )
            },
            positive_expected=TabularData(
                columns=("Property Number", "Town", "Postal Code", "Country", "Customer", "Product", "Sales"),
                rows=(
                    {"Property Number": 10, "Town": "Leeds", "Postal Code": "LS1", "Country": "UK", "Customer": "Ana", "Product": "Soap Bar", "Sales": 5},
                    {"Property Number": 10, "Town": "Leeds", "Postal Code": "LS1", "Country": "UK", "Customer": "Ana", "Product": "Bath Oil", "Sales": 3},
                ),
            ),
            boundary_input={
                "input_01.csv": TabularData(
                    columns=("Customer", "Address", "Product 1", "Sales", "Product 2", "Sales.1"),
                    rows=({"Customer": "Bob", "Address": "Flat 42, York, YO1, UK", "Product 1": "Gel-1", "Sales": 2, "Product 2": "", "Sales.1": 0},),
                )
            },
            boundary_expected=TabularData(
                columns=("Property Number", "Town", "Postal Code", "Country", "Customer", "Product", "Sales"),
                rows=({"Property Number": 42, "Town": "York", "Postal Code": "YO1", "Country": "UK", "Customer": "Bob", "Product": "Gel 1", "Sales": 2},),
            ),
            negative_input={
                "input_01.csv": TabularData(
                    columns=("Customer", "Address", "Product 1", "Sales", "Product 2", "Sales.1"),
                    rows=({"Customer": "Ana", "Address": "SoloDos, Partes", "Product 1": "Soap", "Sales": 5, "Product 2": "", "Sales.1": 0},),
                )
            },
            declared_limitations=["Requiere Address con exactamente 4 componentes separados por coma y dígitos en el primero."],
        ),
    }


def get_c0_control_fixtures() -> dict[str, tuple[dict[str, TabularData], dict[str, TabularData]]]:
    """Compatibilidad: devuelve pares (entrada_valida, entrada_negativa_fuera_de_dominio) para los 8 casos."""
    suite = get_c0_full_control_suite()
    return {tid: (b.positive_input, b.negative_input) for tid, b in suite.items()}


EXACT_COVERED_ASPECTS: dict[str, list[str]] = {
    "case_001": ["agrupacion", "derivada_suma", "orden_obligatorio", "formato_fecha", "fuera_de_dominio_mes"],
    "case_002": ["union_tablas", "nulos_y_blancos", "filtro_ciudad", "deduplicacion_first", "pivot_ancho", "fuera_de_dominio_columna_faltante"],
    "case_003": ["expansion_cartesiana", "cardinalidad", "aritmetica_fechas", "orden_round_robin", "fuera_de_dominio_entero_invalido"],
    "case_009": ["limpieza_handle", "tokenizacion_alfabetica", "deduplicacion_por_tweet", "stopwords", "fuera_de_dominio_tweet_nulo"],
    "case_014": ["imputacion_nulos", "agrupacion_ticket_member", "meal_deals_min", "redondeo_binary64_v1_1_0", "fuera_de_dominio_ticket_invalido"],
    "case_019": ["parseo_gap", "filtro_min_7_corredores", "floor_promedio_umbral_100", "orden_compuesto", "fuera_de_dominio_gap_invalido"],
    "case_022": ["orden_cronologico_real", "ventana_7_filas", "primeras_6_nulas", "redondeo_2_decimales", "fuera_de_dominio_fecha_invalida"],
    "case_032": ["apilado_ancho_a_largo", "exclusion_producto_vacio", "parseo_address_4_partes", "reemplazo_guion", "fuera_de_dominio_address_invalida"],
}


def evaluate_c0_bank() -> list[C0ControlCase]:
    """Ejecuta y verifica reproducibilidad del banco C0 (8 de 8 candidatos) con positivos, fronteras y negativos."""
    specs = build_dev_task_specs()
    suite = get_c0_full_control_suite()
    results: list[C0ControlCase] = []
    for task_id, bundle in suite.items():
        spec = specs[task_id]
        meta = get_reference_metadata(task_id)

        pos_out = run_reference(task_id, bundle.positive_input)
        pos_cmp = compare_against_spec(pos_out, bundle.positive_expected, spec)
        if not pos_cmp.equivalent:
            raise AssertionError(f"C0 {task_id} falló control positivo independiente: {pos_cmp.details}")

        bnd_out = run_reference(task_id, bundle.boundary_input)
        bnd_cmp = compare_against_spec(bnd_out, bundle.boundary_expected, spec)
        if not bnd_cmp.equivalent:
            raise AssertionError(f"C0 {task_id} falló control frontera independiente: {bnd_cmp.details}")

        try:
            run_reference(task_id, bundle.negative_input)
        except ReferenceDomainError:
            neg_verified = True
        else:
            raise AssertionError(f"C0 {task_id} debió rechazar entrada negativa fuera de dominio")

        in_sha = _hash_obj(_serialize_inputs(bundle.positive_input))
        exp_sha = _hash_obj({"columns": list(bundle.positive_expected.columns), "rows": list(bundle.positive_expected.rows)})
        bnd_sha = _hash_obj(_serialize_inputs(bundle.boundary_input))
        wit_sha = _hash_obj({
            "reference_id": meta.reference_id,
            "input_sha256": in_sha,
            "expected_output_sha256": exp_sha,
            "boundary_input_sha256": bnd_sha,
            "pos": {"columns": list(pos_out.columns), "rows": list(pos_out.rows)},
            "bnd": {"columns": list(bnd_out.columns), "rows": list(bnd_out.rows)},
            "neg": True,
        })
        results.append(
            C0ControlCase(
                control_id=f"ctrl_c0_{task_id}",
                task_id=task_id,
                reference_id=meta.reference_id,
                domain_scope=spec.domain,
                covered_aspects=EXACT_COVERED_ASPECTS[task_id],
                positive_verified=True,
                boundary_verified=True,
                negative_control_verified=neg_verified,
                development_candidates_covered="8_of_8",
                universal_correctness_claimed=False,
                human_review=ReviewState.RESTRINGIDO,
                input_sha256=in_sha,
                expected_output_sha256=exp_sha,
                boundary_input_sha256=bnd_sha,
                witness_sha256=wit_sha,
                declared_limitations=bundle.declared_limitations,
            )
        )
    return results
