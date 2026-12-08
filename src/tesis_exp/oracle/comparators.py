"""Comparadores semánticos configurables por contrato funcional (WP-01-T03)."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from datetime import date, datetime
from enum import StrEnum
import math
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from tesis_exp.contracts.task_spec import ColumnDType, ColumnSpec, EquivalencePolicy, FunctionalTaskSpec


class MismatchKind(StrEnum):
    NONE = "NONE"
    MISSING_COLUMNS = "MISSING_COLUMNS"
    EXTRA_COLUMNS = "EXTRA_COLUMNS"
    COLUMN_ORDER = "COLUMN_ORDER"
    DTYPE_MISMATCH = "DTYPE_MISMATCH"
    NULLABILITY_MISMATCH = "NULLABILITY_MISMATCH"
    INDEX_MISMATCH = "INDEX_MISMATCH"
    ROW_COUNT_MISMATCH = "ROW_COUNT_MISMATCH"
    MULTIPLICITY_MISMATCH = "MULTIPLICITY_MISMATCH"
    ORDER_MISMATCH = "ORDER_MISMATCH"
    VALUE_MISMATCH = "VALUE_MISMATCH"


STRUCTURAL_MISMATCHES = frozenset({
    MismatchKind.MISSING_COLUMNS,
    MismatchKind.EXTRA_COLUMNS,
    MismatchKind.COLUMN_ORDER,
    MismatchKind.DTYPE_MISMATCH,
    MismatchKind.NULLABILITY_MISMATCH,
    MismatchKind.INDEX_MISMATCH,
})


@dataclass(frozen=True)
class TabularData:
    """Representación tabular agnóstica de pandas para CI reproducible y ejecución local."""

    columns: tuple[str, ...]
    rows: tuple[dict[str, Any], ...]
    index: tuple[Any, ...] | None = None
    dtypes: dict[str, str] | None = None


class ComparisonResult(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: str = "1.0"
    equivalent: bool
    structural_valid: bool
    mismatch_kind: MismatchKind
    details: list[str] = Field(default_factory=list)
    first_witness: dict[str, Any] | None = None


def is_na(value: Any) -> bool:
    if value is None:
        return True
    if isinstance(value, float) and math.isnan(value):
        return True
    if type(value).__name__ in ("NAType", "NaTType"):
        return True
    return False


def _na_tag(value: Any) -> str:
    if value is None:
        return "NONE"
    if isinstance(value, float) and math.isnan(value):
        return "NAN"
    return type(value).__name__.upper()


def coerce_table(obj: Any) -> TabularData:
    """Convierte TabularData, lista de registros o DataFrame (duck-typed) a TabularData."""
    if isinstance(obj, TabularData):
        return obj
    if isinstance(obj, list):
        if not obj:
            return TabularData(columns=(), rows=())
        cols = tuple(obj[0].keys())
        return TabularData(columns=cols, rows=tuple(dict(r) for r in obj))
    if hasattr(obj, "to_dict") and hasattr(obj, "columns") and hasattr(obj, "index"):
        cols = tuple(str(c) for c in obj.columns)
        raw_rows = obj.to_dict(orient="records")
        rows = tuple({str(k): v for k, v in r.items()} for r in raw_rows)
        idx = tuple(obj.index.tolist()) if hasattr(obj.index, "tolist") else tuple(obj.index)
        dtypes = {str(k): str(v) for k, v in obj.dtypes.items()} if hasattr(obj, "dtypes") else None
        return TabularData(columns=cols, rows=rows, index=idx, dtypes=dtypes)
    raise TypeError(f"tipo tabular no soportado: {type(obj).__name__}")


def _parse_temporal(value: Any, fmt: str | None, *, date_only: bool = False) -> date | datetime | None:
    if isinstance(value, datetime):
        return value.date() if date_only else value
    if isinstance(value, date):
        return value
    if not isinstance(value, str):
        return None
    text = value.strip()
    if fmt:
        try:
            dt = datetime.strptime(text, fmt)
            return dt.date() if date_only else dt
        except ValueError:
            return None
    try:
        dt = datetime.fromisoformat(text)
        return dt.date() if date_only else dt
    except ValueError:
        return None


def _value_matches_dtype(value: Any, spec: ColumnSpec) -> bool:
    if is_na(value):
        return spec.nullable
    dtype = spec.dtype
    if dtype == ColumnDType.BOOL:
        return isinstance(value, bool)
    if dtype == ColumnDType.INT:
        if isinstance(value, bool):
            return False
        if isinstance(value, int):
            return True
        if isinstance(value, float) and value.is_integer():
            return True
        return False
    if dtype == ColumnDType.FLOAT:
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if dtype == ColumnDType.STR:
        return isinstance(value, str)
    if dtype in (ColumnDType.DATE, ColumnDType.DATETIME):
        return _parse_temporal(value, spec.date_format, date_only=(dtype == ColumnDType.DATE)) is not None
    return True


def _values_equal(
    actual: Any,
    expected: Any,
    col_spec: ColumnSpec | None,
    policy: EquivalencePolicy,
) -> bool:
    if is_na(actual) or is_na(expected):
        if not (is_na(actual) and is_na(expected)):
            return False
        if policy.null_equivalence == "STRICT_TYPED":
            return _na_tag(actual) == _na_tag(expected)
        return True

    if isinstance(actual, bool) or isinstance(expected, bool):
        return isinstance(actual, bool) and isinstance(expected, bool) and actual == expected

    if col_spec and col_spec.dtype in (ColumnDType.DATE, ColumnDType.DATETIME):
        date_only = col_spec.dtype == ColumnDType.DATE
        da = _parse_temporal(actual, col_spec.date_format, date_only=date_only)
        db = _parse_temporal(expected, col_spec.date_format, date_only=date_only)
        if da is not None and db is not None:
            return da == db
        return actual == expected

    if isinstance(actual, (int, float)) and isinstance(expected, (int, float)):
        atol = (
            col_spec.float_atol
            if (col_spec and col_spec.float_atol is not None)
            else policy.column_tolerances.get(
                col_spec.name if col_spec else "",
                policy.default_float_atol,
            )
        )
        rtol = (
            col_spec.float_rtol
            if (col_spec and col_spec.float_rtol is not None)
            else policy.default_float_rtol
        )
        if atol == 0.0 and rtol == 0.0:
            return actual == expected
        return math.isclose(float(actual), float(expected), rel_tol=rtol, abs_tol=atol)

    return actual == expected


def _canonical_cell(value: Any, col_spec: ColumnSpec | None, policy: EquivalencePolicy) -> Any:
    if is_na(value):
        return ("__NA__", "ANY" if policy.null_equivalence == "NA_EQUIVALENT" else _na_tag(value))
    if isinstance(value, bool):
        return ("__BOOL__", value)
    if col_spec and col_spec.dtype in (ColumnDType.DATE, ColumnDType.DATETIME):
        parsed = _parse_temporal(
            value,
            col_spec.date_format,
            date_only=(col_spec.dtype == ColumnDType.DATE),
        )
        if parsed is not None:
            return ("__DATE__", parsed.isoformat())
    if isinstance(value, (int, float)):
        return ("__NUM__", float(value))
    return (type(value).__name__, value)


def _rows_equal(
    row_a: dict[str, Any],
    row_b: dict[str, Any],
    cols: tuple[str, ...],
    col_map: dict[str, ColumnSpec],
    policy: EquivalencePolicy,
) -> bool:
    for col in cols:
        if not _values_equal(row_a.get(col), row_b.get(col), col_map.get(col), policy):
            return False
    return True


def compare_tables(
    actual_obj: Any,
    expected_obj: Any,
    *,
    policy: EquivalencePolicy,
    output_columns: list[ColumnSpec] | None = None,
) -> ComparisonResult:
    """Compara una salida tabular contra una referencia según política y esquema."""
    actual = coerce_table(actual_obj)
    expected = coerce_table(expected_obj)

    col_map: dict[str, ColumnSpec] = {c.name: c for c in (output_columns or [])}
    required_cols = tuple(c.name for c in output_columns) if output_columns else expected.columns

    # 1. Validación estructural de columnas
    missing = [c for c in required_cols if c not in actual.columns]
    if missing:
        return ComparisonResult(
            equivalent=False,
            structural_valid=False,
            mismatch_kind=MismatchKind.MISSING_COLUMNS,
            details=[f"faltan columnas obligatorias: {missing}"],
            first_witness={"missing_columns": missing},
        )

    extra = [c for c in actual.columns if c not in required_cols]
    if extra and not policy.allow_extra_columns:
        return ComparisonResult(
            equivalent=False,
            structural_valid=False,
            mismatch_kind=MismatchKind.EXTRA_COLUMNS,
            details=[f"columnas inesperadas no permitidas: {extra}"],
            first_witness={"extra_columns": extra},
        )

    if policy.check_column_order:
        projected_actual = tuple(c for c in actual.columns if c in required_cols)
        if projected_actual != required_cols:
            return ComparisonResult(
                equivalent=False,
                structural_valid=False,
                mismatch_kind=MismatchKind.COLUMN_ORDER,
                details=[f"orden de columnas inválido: esperado {list(required_cols)}, obtenido {list(projected_actual)}"],
                first_witness={"expected_columns": list(required_cols), "actual_columns": list(projected_actual)},
            )

    # 2. Validación estructural de dtypes y nulabilidad por columna
    if output_columns:
        for row_idx, row in enumerate(actual.rows):
            for spec in output_columns:
                val = row.get(spec.name)
                if is_na(val):
                    if not spec.nullable:
                        return ComparisonResult(
                            equivalent=False,
                            structural_valid=False,
                            mismatch_kind=MismatchKind.NULLABILITY_MISMATCH,
                            details=[f"valor nulo no permitido en columna {spec.name!r} (fila {row_idx})"],
                            first_witness={"row_index": row_idx, "column": spec.name, "value": None},
                        )
                elif not _value_matches_dtype(val, spec):
                    return ComparisonResult(
                        equivalent=False,
                        structural_valid=False,
                        mismatch_kind=MismatchKind.DTYPE_MISMATCH,
                        details=[f"tipo incompatible en columna {spec.name!r} (fila {row_idx}): {val!r} no cumple {spec.dtype}"],
                        first_witness={"row_index": row_idx, "column": spec.name, "value": repr(val), "expected_dtype": spec.dtype},
                    )

    # 3. Validación de índice si el contrato lo exige
    if policy.check_index:
        if actual.index != expected.index:
            return ComparisonResult(
                equivalent=False,
                structural_valid=False,
                mismatch_kind=MismatchKind.INDEX_MISMATCH,
                details=["el índice de salida no coincide con el contrato"],
                first_witness={"expected_index": list(expected.index or ()), "actual_index": list(actual.index or ())},
            )

    # 4. Comparación semántica de filas (cardinalidad, duplicados, orden, valores)
    if policy.preserve_duplicates and len(actual.rows) != len(expected.rows):
        return ComparisonResult(
            equivalent=False,
            structural_valid=True,
            mismatch_kind=MismatchKind.ROW_COUNT_MISMATCH,
            details=[f"cardinalidad distinta: esperada {len(expected.rows)}, obtenida {len(actual.rows)}"],
            first_witness={"expected_rows": len(expected.rows), "actual_rows": len(actual.rows)},
        )

    if policy.order_sensitive:
        for row_idx, (r_act, r_exp) in enumerate(zip(actual.rows, expected.rows, strict=True)):
            if not _rows_equal(r_act, r_exp, required_cols, col_map, policy):
                # Verificar si es solo una permutación prohibida
                act_bag = Counter(tuple(_canonical_cell(r.get(c), col_map.get(c), policy) for c in required_cols) for r in actual.rows)
                exp_bag = Counter(tuple(_canonical_cell(r.get(c), col_map.get(c), policy) for c in required_cols) for r in expected.rows)
                if act_bag == exp_bag:
                    return ComparisonResult(
                        equivalent=False,
                        structural_valid=True,
                        mismatch_kind=MismatchKind.ORDER_MISMATCH,
                        details=[f"orden de filas inválido en fila {row_idx} (permutación prohibida por order_by={policy.order_by})"],
                        first_witness={"row_index": row_idx, "expected": r_exp, "actual": r_act},
                    )
                return ComparisonResult(
                    equivalent=False,
                    structural_valid=True,
                    mismatch_kind=MismatchKind.VALUE_MISMATCH,
                    details=[f"discrepancia semántica en fila {row_idx}"],
                    first_witness={"row_index": row_idx, "expected": r_exp, "actual": r_act},
                )
        return ComparisonResult(
            equivalent=True,
            structural_valid=True,
            mismatch_kind=MismatchKind.NONE,
            details=["equivalencia exacta con orden verificado"],
        )

    # Orden-independiente: comparar como multiconjunto (o conjunto si preserve_duplicates=False)
    has_tolerances = (
        policy.default_float_atol > 0.0
        or policy.default_float_rtol > 0.0
        or any(v > 0.0 for v in policy.column_tolerances.values())
        or any((c.float_atol or 0.0) > 0.0 or (c.float_rtol or 0.0) > 0.0 for c in col_map.values())
    )

    if not has_tolerances:
        act_bag = Counter(tuple(_canonical_cell(r.get(c), col_map.get(c), policy) for c in required_cols) for r in actual.rows)
        exp_bag = Counter(tuple(_canonical_cell(r.get(c), col_map.get(c), policy) for c in required_cols) for r in expected.rows)
        if not policy.preserve_duplicates:
            act_set = set(act_bag.keys())
            exp_set = set(exp_bag.keys())
            if act_set == exp_set:
                return ComparisonResult(
                    equivalent=True,
                    structural_valid=True,
                    mismatch_kind=MismatchKind.NONE,
                    details=["equivalencia de conjunto de filas verificada"],
                )
            return ComparisonResult(
                equivalent=False,
                structural_valid=True,
                mismatch_kind=MismatchKind.VALUE_MISMATCH,
                details=["conjunto de filas distinto al esperado"],
            )
        if act_bag == exp_bag:
            return ComparisonResult(
                equivalent=True,
                structural_valid=True,
                mismatch_kind=MismatchKind.NONE,
                details=["equivalencia de multiconjunto verificada"],
            )
        if set(act_bag.keys()) == set(exp_bag.keys()):
            diff_keys = [k for k in exp_bag if exp_bag[k] != act_bag[k]]
            return ComparisonResult(
                equivalent=False,
                structural_valid=True,
                mismatch_kind=MismatchKind.MULTIPLICITY_MISMATCH,
                details=["mismas filas únicas pero multiplicidad de duplicados distinta"],
                first_witness={"key_sample": str(diff_keys[0]), "expected_count": exp_bag[diff_keys[0]], "actual_count": act_bag[diff_keys[0]]} if diff_keys else None,
            )
        missing_in_actual = list((exp_bag - act_bag).elements())
        extra_in_actual = list((act_bag - exp_bag).elements())
        return ComparisonResult(
            equivalent=False,
            structural_valid=True,
            mismatch_kind=MismatchKind.VALUE_MISMATCH,
            details=["discrepancia en multiconjunto de filas"],
            first_witness={
                "expected_sample": str(missing_in_actual[0]) if missing_in_actual else None,
                "actual_sample": str(extra_in_actual[0]) if extra_in_actual else None,
            },
        )

    # Con tolerancias numéricas: agrupar por columnas exactas (sin tolerancia) para evitar O(N^2)
    def _is_tolerant_col(col: str) -> bool:
        cs = col_map.get(col)
        if cs is not None:
            if cs.dtype == ColumnDType.INT:
                atol = cs.float_atol if cs.float_atol is not None else policy.column_tolerances.get(col, 0.0)
                rtol = cs.float_rtol if cs.float_rtol is not None else 0.0
                return atol > 0.0 or rtol > 0.0
            if cs.dtype != ColumnDType.FLOAT:
                return False
            atol = cs.float_atol if cs.float_atol is not None else policy.column_tolerances.get(col, policy.default_float_atol)
            rtol = cs.float_rtol if cs.float_rtol is not None else policy.default_float_rtol
            return atol > 0.0 or rtol > 0.0
        atol = policy.column_tolerances.get(col, policy.default_float_atol)
        rtol = policy.default_float_rtol
        return atol > 0.0 or rtol > 0.0

    exact_cols = tuple(c for c in required_cols if not _is_tolerant_col(c))
    # Nota: si un valor en columna tolerante es NA/bool, _rows_equal exige igualdad exacta igual;
    # el bucket por exact_cols es un superconjunto seguro de coincidencias posibles.
    buckets: dict[tuple[Any, ...], list[dict[str, Any]]] = {}
    for r_act in actual.rows:
        key = tuple(_canonical_cell(r_act.get(c), col_map.get(c), policy) for c in exact_cols)
        buckets.setdefault(key, []).append(r_act)

    for exp_idx, r_exp in enumerate(expected.rows):
        key = tuple(_canonical_cell(r_exp.get(c), col_map.get(c), policy) for c in exact_cols)
        candidates = buckets.get(key)
        match_pos = None
        if candidates:
            for idx, r_act in enumerate(candidates):
                if _rows_equal(r_act, r_exp, required_cols, col_map, policy):
                    match_pos = idx
                    break
        if match_pos is None:
            return ComparisonResult(
                equivalent=False,
                structural_valid=True,
                mismatch_kind=MismatchKind.VALUE_MISMATCH,
                details=[f"fila esperada {exp_idx} sin equivalente dentro de tolerancia"],
                first_witness={"expected_row_index": exp_idx, "expected": r_exp},
            )
        candidates.pop(match_pos)

    return ComparisonResult(
        equivalent=True,
        structural_valid=True,
        mismatch_kind=MismatchKind.NONE,
        details=["equivalencia de multiconjunto dentro de tolerancia verificada"],
    )


class ContentAndOrderComparison(BaseModel):
    """Resultado separado de contenido (multiconjunto) y orden para casos con orden disputado."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    structural_valid: bool
    content_equivalent: bool
    order_equivalent: bool | None
    content_result: ComparisonResult
    order_result: ComparisonResult


def compare_content_and_order(
    actual_obj: Any,
    expected_obj: Any,
    spec: FunctionalTaskSpec,
) -> ContentAndOrderComparison:
    """Evalúa contenido y orden por separado sin ocultar discrepancias de orden bajo order_sensitive=False."""
    content_policy = spec.equivalence.model_copy(update={"order_sensitive": False, "order_by": []})
    content_res = compare_tables(
        actual_obj,
        expected_obj,
        policy=content_policy,
        output_columns=spec.output_columns,
    )
    order_res = compare_against_spec(actual_obj, expected_obj, spec)
    order_eq: bool | None = order_res.equivalent if spec.equivalence.order_sensitive else None
    return ContentAndOrderComparison(
        structural_valid=content_res.structural_valid and order_res.structural_valid,
        content_equivalent=content_res.equivalent,
        order_equivalent=order_eq,
        content_result=content_res,
        order_result=order_res,
    )


def compare_against_spec(actual_obj: Any, expected_obj: Any, spec: FunctionalTaskSpec) -> ComparisonResult:
    """Ejecuta compare_tables utilizando directamente el FunctionalTaskSpec de la tarea."""
    return compare_tables(
        actual_obj,
        expected_obj,
        policy=spec.equivalence,
        output_columns=spec.output_columns,
    )
