"""Suite determinista y parametrizada de comparadores semánticos y clasificación (WP-01-T06)."""
from __future__ import annotations

from datetime import date
import math

import pytest

from tesis_exp.contracts.task_spec import (
    ColumnDType,
    ColumnSpec,
    EquivalencePolicy,
    FunctionalTaskSpec,
    InputTableSpec,
)
from tesis_exp.oracle.classification import (
    ExecutionOutcomeInput,
    FunctionalOutcome,
    classify_functional_result,
)
from tesis_exp.oracle.comparators import (
    MismatchKind,
    TabularData,
    compare_content_and_order,
    compare_tables,
)

VALID_COMMIT = "993a3139da932e144d588f7b775d092827fc89c8"
VALID_SHA = "b" * 64


class _FakeNA:
    """Simula un marcador NA tipo pandas.NA sin requerir pandas en CI."""


_FakeNA.__name__ = "NAType"


def _spec_for_tests(
    *,
    order_sensitive: bool = False,
    order_by: list[str] | None = None,
    default_float_atol: float = 0.0,
) -> FunctionalTaskSpec:
    return FunctionalTaskSpec(
        task_id="test_case",
        benchmark_commit=VALID_COMMIT,
        benchmark_manifest_sha256=VALID_SHA,
        query_source_sha256=VALID_SHA,
        inputs=[
            InputTableSpec(
                filename="input_01.csv",
                columns=[ColumnSpec(name="k", dtype=ColumnDType.STR)],
            )
        ],
        output_columns=[
            ColumnSpec(name="k", dtype=ColumnDType.STR),
            ColumnSpec(name="v", dtype=ColumnDType.FLOAT, nullable=True),
        ],
        equivalence=EquivalencePolicy(
            order_sensitive=order_sensitive,
            order_by=order_by or ([] if not order_sensitive else ["k"]),
            default_float_atol=default_float_atol,
        ),
        domain="Dominio de prueba",
    )


@pytest.mark.parametrize(
    ("actual_val", "expected_val", "null_mode", "should_match"),
    [
        (None, None, "NA_EQUIVALENT", True),
        (float("nan"), None, "NA_EQUIVALENT", True),
        (_FakeNA(), float("nan"), "NA_EQUIVALENT", True),
        (float("nan"), None, "STRICT_TYPED", False),
        ("", None, "NA_EQUIVALENT", False),
        (None, 1.0, "NA_EQUIVALENT", False),
    ],
)
def test_null_nan_na_and_empty_string_semantics(actual_val, expected_val, null_mode, should_match):
    cols = [ColumnSpec(name="x", dtype=ColumnDType.STR, nullable=True)] if isinstance(actual_val, str) or isinstance(expected_val, str) else None
    policy = EquivalencePolicy(order_sensitive=False, null_equivalence=null_mode)
    res = compare_tables(
        TabularData(columns=("x",), rows=({"x": actual_val},)),
        TabularData(columns=("x",), rows=({"x": expected_val},)),
        policy=policy,
        output_columns=cols,
    )
    assert res.equivalent is should_match


def test_preserves_duplicates_and_rejects_lost_duplicate():
    policy = EquivalencePolicy(order_sensitive=False, preserve_duplicates=True)
    expected = TabularData(columns=("k",), rows=({"k": "A"}, {"k": "A"}, {"k": "B"}))
    permuted = TabularData(columns=("k",), rows=({"k": "B"}, {"k": "A"}, {"k": "A"}))
    lost_dup = TabularData(columns=("k",), rows=({"k": "A"}, {"k": "B"}))
    wrong_mult = TabularData(columns=("k",), rows=({"k": "A"}, {"k": "B"}, {"k": "B"}))

    assert compare_tables(permuted, expected, policy=policy).equivalent is True
    res_lost = compare_tables(lost_dup, expected, policy=policy)
    assert res_lost.equivalent is False
    assert res_lost.mismatch_kind == MismatchKind.ROW_COUNT_MISMATCH

    res_mult = compare_tables(wrong_mult, expected, policy=policy)
    assert res_mult.equivalent is False
    assert res_mult.mismatch_kind == MismatchKind.MULTIPLICITY_MISMATCH


def test_distinguishes_allowed_vs_prohibited_permutations():
    expected = TabularData(columns=("k", "v"), rows=({"k": "a", "v": 1}, {"k": "b", "v": 2}))
    swapped = TabularData(columns=("k", "v"), rows=({"k": "b", "v": 2}, {"k": "a", "v": 1}))

    assert compare_tables(swapped, expected, policy=EquivalencePolicy(order_sensitive=False)).equivalent is True

    res_ordered = compare_tables(
        swapped,
        expected,
        policy=EquivalencePolicy(order_sensitive=True, order_by=["k"]),
    )
    assert res_ordered.equivalent is False
    assert res_ordered.structural_valid is True
    assert res_ordered.mismatch_kind == MismatchKind.ORDER_MISMATCH


def test_dates_and_format_conversions():
    cols = [ColumnSpec(name="dt", dtype=ColumnDType.DATE, date_format="%d/%m/%Y")]
    policy = EquivalencePolicy(order_sensitive=True, order_by=["dt"])
    t_str = TabularData(columns=("dt",), rows=({"dt": "01/02/2019"},))
    t_date = TabularData(columns=("dt",), rows=({"dt": date(2019, 2, 1)},))
    t_bad = TabularData(columns=("dt",), rows=({"dt": "2019-99-99"},))

    assert compare_tables(t_str, t_date, policy=policy, output_columns=cols).equivalent is True
    bad_res = compare_tables(t_bad, t_date, policy=policy, output_columns=cols)
    assert bad_res.structural_valid is False
    assert bad_res.mismatch_kind == MismatchKind.DTYPE_MISMATCH


def test_index_and_extra_columns_policies():
    base = TabularData(columns=("a",), rows=({"a": 1},), index=(10,))
    diff_idx = TabularData(columns=("a",), rows=({"a": 1},), index=(0,))
    extra_col = TabularData(columns=("a", "extra"), rows=({"a": 1, "extra": 9},), index=(10,))

    res_idx = compare_tables(diff_idx, base, policy=EquivalencePolicy(check_index=True))
    assert res_idx.structural_valid is False
    assert res_idx.mismatch_kind == MismatchKind.INDEX_MISMATCH

    res_extra_blocked = compare_tables(
        extra_col,
        base,
        policy=EquivalencePolicy(allow_extra_columns=False),
        output_columns=[ColumnSpec(name="a", dtype=ColumnDType.INT)],
    )
    assert res_extra_blocked.structural_valid is False
    assert res_extra_blocked.mismatch_kind == MismatchKind.EXTRA_COLUMNS

    res_extra_ok = compare_tables(
        extra_col,
        base,
        policy=EquivalencePolicy(allow_extra_columns=True),
        output_columns=[ColumnSpec(name="a", dtype=ColumnDType.INT)],
    )
    assert res_extra_ok.equivalent is True


def test_strings_and_bool_not_confused_with_int():
    cols = [ColumnSpec(name="n", dtype=ColumnDType.INT), ColumnSpec(name="s", dtype=ColumnDType.STR)]
    policy = EquivalencePolicy(order_sensitive=False)
    t_exp = TabularData(columns=("n", "s"), rows=({"n": 1, "s": "abc"},))
    t_bool = TabularData(columns=("n", "s"), rows=({"n": True, "s": "abc"},))
    t_ws = TabularData(columns=("n", "s"), rows=({"n": 1, "s": "abc "},))

    res_bool = compare_tables(t_bool, t_exp, policy=policy, output_columns=cols)
    assert res_bool.structural_valid is False
    assert res_bool.mismatch_kind == MismatchKind.DTYPE_MISMATCH

    res_ws = compare_tables(t_ws, t_exp, policy=policy, output_columns=cols)
    assert res_ws.structural_valid is True
    assert res_ws.equivalent is False
    assert res_ws.mismatch_kind == MismatchKind.VALUE_MISMATCH


def test_numeric_tolerances_and_classification_of_silent_error():
    spec_exact = _spec_for_tests(default_float_atol=0.0)
    spec_tol = _spec_for_tests(default_float_atol=1e-4)

    expected = TabularData(columns=("k", "v"), rows=({"k": "A", "v": 10.0},))
    tiny_diff = TabularData(columns=("k", "v"), rows=({"k": "A", "v": 10.0 + 1e-6},))
    wrong_agg = TabularData(columns=("k", "v"), rows=({"k": "A", "v": 99.0},))

    assert compare_tables(tiny_diff, expected, policy=spec_tol.equivalence, output_columns=spec_tol.output_columns).equivalent is True
    assert compare_tables(tiny_diff, expected, policy=spec_exact.equivalence, output_columns=spec_exact.output_columns).equivalent is False

    # Criterio WP-01-T05: agregación numéricamente equivocada con esquema válido -> DISCREPANCIA_FUNCIONAL
    cls_wrong = classify_functional_result(
        ExecutionOutcomeInput(execution_succeeded=True, actual_output=wrong_agg),
        expected,
        spec_tol,
    )
    assert cls_wrong.outcome == FunctionalOutcome.DISCREPANCIA_FUNCIONAL
    assert cls_wrong.is_silent_semantic_candidate is True

    # Excepción o error de esquema nunca es defecto semántico silencioso
    cls_exc = classify_functional_result(
        ExecutionOutcomeInput(execution_succeeded=False, failure_reason="ZeroDivisionError"),
        expected,
        spec_tol,
    )
    assert cls_exc.outcome == FunctionalOutcome.EJECUCION_FALLIDA
    assert cls_exc.is_silent_semantic_candidate is False

    cls_disputed = classify_functional_result(
        ExecutionOutcomeInput(execution_succeeded=True, reference_disputed=True, actual_output=wrong_agg),
        expected,
        spec_tol,
    )
    assert cls_disputed.outcome == FunctionalOutcome.INDETERMINADO
    assert cls_disputed.is_silent_semantic_candidate is False


def test_pandas_dataframe_adapter_if_installed():
    pd = pytest.importorskip("pandas")
    df_a = pd.DataFrame({"k": ["x", "y"], "v": [1.0, math.nan]})
    df_b = pd.DataFrame({"k": ["y", "x"], "v": [math.nan, 1.0]})
    spec = _spec_for_tests(order_sensitive=False)
    res = compare_tables(df_a, df_b, policy=spec.equivalence, output_columns=spec.output_columns)
    assert res.equivalent is True


def test_compare_content_and_order_and_partial_disputed_aspect():
    spec_ord = _spec_for_tests(order_sensitive=True, order_by=["k"])
    expected = TabularData(columns=("k", "v"), rows=({"k": "a", "v": 1.0}, {"k": "b", "v": 2.0}))
    swapped = TabularData(columns=("k", "v"), rows=({"k": "b", "v": 2.0}, {"k": "a", "v": 1.0}))
    wrong_val = TabularData(columns=("k", "v"), rows=({"k": "b", "v": 2.0}, {"k": "a", "v": 9.0}))
    bad_struct = TabularData(columns=("k",), rows=({"k": "a"}, {"k": "b"}))

    sep = compare_content_and_order(swapped, expected, spec_ord)
    assert sep.structural_valid is True
    assert sep.content_equivalent is True
    assert sep.order_equivalent is False

    # Con orden disputado: contenido conforme -> INDETERMINADO (no DEFECTO_CONFIRMADO ni CONFORME)
    cls_order_only = classify_functional_result(
        ExecutionOutcomeInput(
            execution_succeeded=True,
            reference_disputed=True,
            disputed_aspects=["order"],
            actual_output=swapped,
        ),
        expected,
        spec_ord,
    )
    assert cls_order_only.outcome == FunctionalOutcome.INDETERMINADO
    assert cls_order_only.is_silent_semantic_candidate is False
    assert cls_order_only.evaluated_non_disputed_aspects == ["structure", "content"]
    assert cls_order_only.disputed_aspects == ["order"]

    # Con orden disputado: discrepancia real en contenido sí es DISCREPANCIA_FUNCIONAL
    cls_bad_content = classify_functional_result(
        ExecutionOutcomeInput(
            execution_succeeded=True,
            reference_disputed=True,
            disputed_aspects=["order"],
            actual_output=wrong_val,
        ),
        expected,
        spec_ord,
    )
    assert cls_bad_content.outcome == FunctionalOutcome.DISCREPANCIA_FUNCIONAL
    assert cls_bad_content.is_silent_semantic_candidate is True

    # Con orden disputado: estructura inválida no se relaja
    cls_bad_struct = classify_functional_result(
        ExecutionOutcomeInput(
            execution_succeeded=True,
            reference_disputed=True,
            disputed_aspects=["order"],
            actual_output=bad_struct,
        ),
        expected,
        spec_ord,
    )
    assert cls_bad_struct.outcome == FunctionalOutcome.SALIDA_ESTRUCTURALMENTE_INVALIDA
    assert cls_bad_struct.is_silent_semantic_candidate is False
