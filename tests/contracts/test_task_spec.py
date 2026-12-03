import pytest
from pydantic import ValidationError

from tesis_exp.contracts.models import ReviewState
from tesis_exp.contracts.task_spec import (
    ColumnDType,
    ColumnSpec,
    EquivalencePolicy,
    FunctionalTaskSpec,
    InputTableSpec,
    TaskSpecValidationError,
)

VALID_COMMIT = "993a3139da932e144d588f7b775d092827fc89c8"
VALID_SHA = "a" * 64


def _make_valid_spec(**overrides) -> FunctionalTaskSpec:
    payload = {
        "task_id": "case_001",
        "benchmark_commit": VALID_COMMIT,
        "benchmark_manifest_sha256": VALID_SHA,
        "query_source_sha256": VALID_SHA,
        "inputs": [
            InputTableSpec(
                filename="input_01.csv",
                sha256=VALID_SHA,
                columns=[
                    ColumnSpec(name="When Sold Year", dtype=ColumnDType.INT),
                    ColumnSpec(name="Dealership", dtype=ColumnDType.STR),
                ],
            )
        ],
        "output_columns": [
            ColumnSpec(name="Date", dtype=ColumnDType.STR),
            ColumnSpec(name="Dealership", dtype=ColumnDType.STR),
            ColumnSpec(name="Total Cars Sold", dtype=ColumnDType.INT),
        ],
        "equivalence": EquivalencePolicy(order_sensitive=True, order_by=["Date", "Dealership"]),
        "domain": "Enteros no negativos y meses 1..12",
        "human_review": ReviewState.PENDIENTE,
    }
    payload.update(overrides)
    return FunctionalTaskSpec(**payload)


def test_valid_functional_task_spec_and_pre_sut_check():
    spec = _make_valid_spec()
    assert spec.schema_version == "2.0"
    spec.validate_inputs_before_sut({"input_01.csv": ["When Sold Year", "Dealership"]})
    base = spec.to_base_task_spec()
    assert base.task_id == "case_001"
    assert base.human_review == ReviewState.PENDIENTE


def test_rejects_missing_input_or_missing_column_before_sut():
    spec = _make_valid_spec()
    with pytest.raises(TaskSpecValidationError, match="falta archivo de entrada"):
        spec.validate_inputs_before_sut({})
    with pytest.raises(TaskSpecValidationError, match="faltan columnas requeridas"):
        spec.validate_inputs_before_sut({"input_01.csv": ["When Sold Year"]})


def test_rejects_inconsistent_order_by_and_tolerances():
    with pytest.raises(ValidationError, match="order_by referencia columnas inexistentes"):
        _make_valid_spec(equivalence=EquivalencePolicy(order_sensitive=True, order_by=["MissingCol"]))

    with pytest.raises(ValidationError, match="order_sensitive"):
        _make_valid_spec(equivalence=EquivalencePolicy(order_sensitive=True, order_by=[]))

    with pytest.raises(ValidationError, match="column_tolerances referencia columnas inexistentes"):
        _make_valid_spec(
            equivalence=EquivalencePolicy(
                order_sensitive=False,
                column_tolerances={"Unknown": 1e-3},
            )
        )


def test_rejects_duplicate_columns_and_non_numeric_tolerances():
    with pytest.raises(ValidationError, match="tolerancias float solo aplican"):
        ColumnSpec(name="City", dtype=ColumnDType.STR, float_atol=0.01)

    with pytest.raises(ValidationError, match="columnas de salida duplicadas"):
        _make_valid_spec(
            output_columns=[
                ColumnSpec(name="Date", dtype=ColumnDType.STR),
                ColumnSpec(name="Date", dtype=ColumnDType.STR),
            ],
            equivalence=EquivalencePolicy(order_sensitive=False),
        )
