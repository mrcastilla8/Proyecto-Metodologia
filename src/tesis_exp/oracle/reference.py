"""Referencias funcionales independientes C0 derivadas de la especificación (WP-01-T04).

Regla metodológica: cada función de referencia se deriva exclusivamente de
`query_full.md` y el esquema de entrada, sin copiar ni derivar de soluciones
oficiales de PrepBench. El contraste posterior contra GT oficial se realiza
por separado en el espacio de referencia/adjudicación.
"""
from __future__ import annotations

from collections import defaultdict
import csv
from datetime import date, datetime
import hashlib
import math
from pathlib import Path
import re
from typing import Any, Callable, Literal

from pydantic import BaseModel, ConfigDict, Field

from tesis_exp.contracts.models import ReviewState
from tesis_exp.contracts.task_spec import FunctionalTaskSpec
from tesis_exp.oracle.comparators import (
    ComparisonResult,
    TabularData,
    compare_content_and_order,
    is_na,
)


class ReferenceDomainError(ValueError):
    """Error cuando una entrada viola las precondiciones de dominio de la referencia C0."""


class ReferenceImplementation(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: str = "1.0"
    reference_id: str = Field(min_length=1)
    task_id: str = Field(min_length=1)
    version: str = Field(min_length=1)
    derivation_source: Literal["query_full.md"] = "query_full.md"
    human_review: ReviewState = ReviewState.PENDIENTE
    implementation_sha256: str = Field(min_length=64, max_length=64)


class ContrastReport(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: str = "2.0"
    task_id: str
    reference_id: str
    reference_version: str
    contract_sha256: str = Field(min_length=64, max_length=64)
    c0_implementation_sha256: str = Field(min_length=64, max_length=64)
    reference_files_sha256: dict[str, str] = Field(default_factory=dict)
    contrast_status: Literal["CONFORME_CON_GT", "DISCORDANCIA_DOCUMENTADA"]
    discrepancy_type: str
    comparison: ComparisonResult
    content_comparison: ComparisonResult | None = None
    order_comparison: ComparisonResult | None = None
    witness_description: str
    policy_used: dict[str, Any] = Field(default_factory=dict)
    alternatives_for_review: list[str] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)


def load_csv_raw(path: Path) -> TabularData:
    """Carga un CSV con valores textuales crudos preservando encabezados exactos."""
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        cols = tuple(reader.fieldnames or ())
        rows = tuple(dict(r) for r in reader)
    return TabularData(columns=cols, rows=rows)


def _to_int(val: Any, field_name: str) -> int:
    if is_na(val) or str(val).strip() == "":
        raise ReferenceDomainError(f"valor nulo o vacío en campo entero {field_name!r}")
    if isinstance(val, bool):
        raise ReferenceDomainError(f"booleano inválido en campo entero {field_name!r}")
    if isinstance(val, int):
        return val
    s = str(val).strip()
    try:
        return int(s)
    except ValueError:
        try:
            f = float(s)
        except ValueError as exc:
            raise ReferenceDomainError(f"valor no entero en {field_name!r}: {val!r}") from exc
        if f.is_integer():
            return int(f)
        raise ReferenceDomainError(f"valor no entero en {field_name!r}: {val!r}") from None


def _to_float_or_none(val: Any) -> float | None:
    if is_na(val):
        return None
    s = str(val).strip()
    if s == "" or s.lower() in ("null", "nan", "na", "none"):
        return None
    return float(s)


def _to_int_or_none(val: Any) -> int | None:
    if is_na(val):
        return None
    s = str(val).strip()
    if s == "" or s.lower() in ("null", "nan", "na", "none"):
        return None
    f = float(s)
    if not f.is_integer():
        raise ReferenceDomainError(f"valor no entero: {val!r}")
    return int(f)


def _add_months(start: date, months: int) -> date:
    total_months = (start.year * 12 + (start.month - 1)) + months
    year, month_zero = divmod(total_months, 12)
    month = month_zero + 1
    # Ajuste seguro al último día del mes si el día excede la longitud del mes destino
    import calendar

    last_day = calendar.monthrange(year, month)[1]
    day = min(start.day, last_day)
    return date(year, month, day)


def ref_case_001(inputs: dict[str, TabularData]) -> TabularData:
    """Referencia C0 independiente para case_001."""
    table = inputs["input_01.csv"]
    agg: dict[tuple[str, str], list[int]] = defaultdict(lambda: [0, 0, 0, 0, 0])
    for row in table.rows:
        year = _to_int(row["When Sold Year"], "When Sold Year")
        month = _to_int(row["When Sold Month"], "When Sold Month")
        if not (1 <= month <= 12):
            raise ReferenceDomainError(f"mes fuera de rango 1..12: {month}")
        dealership = str(row["Dealership"]).strip()
        if not dealership:
            raise ReferenceDomainError("Dealership vacío")
        red = _to_int(row["Red Cars"], "Red Cars")
        silver = _to_int(row["Silver Cars"], "Silver Cars")
        black = _to_int(row["Black Cars"], "Black Cars")
        blue = _to_int(row["Blue Cars"], "Blue Cars")
        total = red + silver + black + blue
        date_str = f"01/{month:02d}/{year:04d}"
        bucket = agg[(date_str, dealership)]
        bucket[0] += total
        bucket[1] += red
        bucket[2] += silver
        bucket[3] += black
        bucket[4] += blue

    # Orden literal por cadena Date ("DD/MM/YYYY") y Dealership ascendente según
    # secuencia textual de query_full.md (formatear Date antes de ordenar).
    # Nota de auditoría: en datasets multimés/multiaño, el orden lexicográfico
    # ("01/01/2019" < "01/10/2018") difiere del cronológico; la alternativa
    # cronológica queda documentada en docs/task-contracts/case_001.md para decisión humana.
    out_rows = []
    for (date_str, dealership), (total, red, silver, black, blue) in sorted(
        agg.items(), key=lambda kv: (kv[0][0], kv[0][1])
    ):
        out_rows.append({
            "Total Cars Sold": total,
            "Date": date_str,
            "Dealership": dealership,
            "Red Cars": red,
            "Silver Cars": silver,
            "Black Cars": black,
            "Blue Cars": blue,
        })
    cols = ("Total Cars Sold", "Date", "Dealership", "Red Cars", "Silver Cars", "Black Cars", "Blue Cars")
    return TabularData(columns=cols, rows=tuple(out_rows))


def ref_case_002(inputs: dict[str, TabularData]) -> TabularData:
    """Referencia C0 independiente para case_002."""
    if not inputs:
        raise ReferenceDomainError("case_002 requiere al menos una tabla de entrada")
    required_cols = {"City", "Metric", "Measure", "Value", "Date"}
    for fname, tbl in inputs.items():
        missing_cols = required_cols - set(tbl.columns)
        if missing_cols:
            raise ReferenceDomainError(f"{fname}: faltan columnas requeridas {sorted(missing_cols)}")
    target_metrics = (
        "Wind Speed - mph",
        "Max Temperature - Celsius",
        "Min Temperature - Celsius",
        "Precipitation - mm",
    )
    valid_cities = {"London", "Edinburgh"}
    combined: list[dict[str, Any]] = []
    for fname in sorted(inputs):
        tbl = inputs[fname]
        for row in tbl.rows:
            combined.append({
                "City": "" if is_na(row.get("City")) else str(row.get("City")).strip(),
                "Metric": "" if is_na(row.get("Metric")) else str(row.get("Metric")).strip(),
                "Measure": "" if is_na(row.get("Measure")) else str(row.get("Measure")).strip(),
                "Value": row.get("Value"),
                "Date": row.get("Date"),
            })

    seen: dict[tuple[str, date, str], int] = {}
    keys_seen: set[tuple[str, date]] = set()

    for row in combined:
        city = row["City"]
        metric = row["Metric"]
        measure = row["Measure"]
        if not city or not metric or not measure:
            continue
        if city not in valid_cities:
            continue
        raw_val = _to_float_or_none(row["Value"])
        if raw_val is None:
            continue
        raw_date = "" if is_na(row["Date"]) else str(row["Date"]).strip()
        parsed_dt: date | None = None
        for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%d/%m/%Y"):
            try:
                parsed_dt = datetime.strptime(raw_date, fmt).date()
                break
            except ValueError:
                continue
        if parsed_dt is None:
            continue

        metric_clean = f"{metric} - {measure}"
        if metric_clean not in target_metrics:
            continue
        k = (city, parsed_dt, metric_clean)
        if k not in seen:
            seen[k] = int(round(raw_val))
            keys_seen.add((city, parsed_dt))

    win_start = date(2019, 2, 16)
    win_end = date(2019, 2, 22)
    out_rows = []
    for city, dt in sorted(keys_seen, key=lambda x: (x[0], x[1])):
        if not (win_start <= dt <= win_end):
            continue
        rec: dict[str, Any] = {
            "City": city,
            "Date": dt.strftime("%d/%m/%Y"),
        }
        for m in target_metrics:
            rec[m] = seen.get((city, dt, m))
        out_rows.append(rec)

    cols = ("City", "Date", *target_metrics)
    return TabularData(columns=cols, rows=tuple(out_rows))


def ref_case_003(inputs: dict[str, TabularData]) -> TabularData:
    """Referencia C0 independiente para case_003."""
    contracts_tbl = inputs["input_01.csv"]
    lengths_tbl = inputs["input_02.csv"]
    lengths = [_to_int(r["Length"], "Length") for r in lengths_tbl.rows]

    n_contracts = len(contracts_tbl.rows)
    expanded: list[tuple[int, int, dict[str, Any]]] = []
    for orig_idx, row in enumerate(contracts_tbl.rows):
        name = str(row["Name"])
        monthly_cost = _to_int(row["Monthly Cost"], "Monthly Cost")
        contract_len = _to_int(row["Contract Length (months)"], "Contract Length (months)")
        start_dt = datetime.strptime(str(row["Start Date"]).strip(), "%Y-%m-%d").date()
        rev_order = n_contracts - 1 - orig_idx
        for length in lengths:
            if length <= contract_len:
                idx = length - 1
                pay_dt = _add_months(start_dt, idx)
                expanded.append((
                    idx,
                    rev_order,
                    {
                        "Payment Date": pay_dt.strftime("%d/%m/%Y"),
                        "Name": name,
                        "Monthly Cost": monthly_cost,
                        "Contract Length (months)": contract_len,
                        "Start Date": start_dt.strftime("%d/%m/%Y"),
                    },
                ))

    expanded.sort(key=lambda item: (item[0], item[1]))
    cols = ("Payment Date", "Name", "Monthly Cost", "Contract Length (months)", "Start Date")
    return TabularData(columns=cols, rows=tuple(item[2] for item in expanded))


def ref_case_009(inputs: dict[str, TabularData]) -> TabularData:
    """Referencia C0 independiente para case_009."""
    if "input_01.csv" not in inputs or "input_02.csv" not in inputs:
        raise ReferenceDomainError("case_009 requiere input_01.csv e input_02.csv")
    tweets_tbl = inputs["input_01.csv"]
    stops_tbl = inputs["input_02.csv"]
    if "Tweet" not in tweets_tbl.columns or "Word" not in stops_tbl.columns:
        raise ReferenceDomainError("case_009 requiere columnas 'Tweet' y 'Word'")

    stop_words = {
        re.sub(r"[^A-Za-z]", "", str(r["Word"])).lower()
        for r in stops_tbl.rows
        if not is_na(r.get("Word"))
    }
    stop_words.discard("")

    out_rows: list[dict[str, Any]] = []
    for row in tweets_tbl.rows:
        if is_na(row.get("Tweet")):
            raise ReferenceDomainError("Tweet nulo no permitido en case_009")
        tweet_no_handle = str(row["Tweet"]).replace("@C&BSudsCo", "")
        cleaned = re.sub(r"[^A-Za-z ]", "", tweet_no_handle)
        tokens = cleaned.split()
        seen_in_tweet: set[str] = set()
        for tok in tokens:
            if tok in seen_in_tweet:
                continue
            seen_in_tweet.add(tok)
            norm = re.sub(r"[^A-Za-z]", "", tok).lower()
            if norm and norm not in stop_words:
                out_rows.append({"Words": tok, "Tweet": tweet_no_handle})

    return TabularData(columns=("Words", "Tweet"), rows=tuple(out_rows))


def ref_case_014(inputs: dict[str, TabularData]) -> TabularData:
    """Referencia C0 v1.0.0 para case_014 (round() decimal exacto de Python sobre float)."""
    return _run_case_014(inputs, binary64_scaled_round=False)


def ref_case_014_v1_1_0(inputs: dict[str, TabularData]) -> TabularData:
    """Referencia C0 v1.1.0 para case_014 (redondeo IEEE-754 binary64 escalado, semántica pandas/NumPy)."""
    return _run_case_014(inputs, binary64_scaled_round=True)


def _run_case_014(inputs: dict[str, TabularData], *, binary64_scaled_round: bool) -> TabularData:
    tbl = inputs["input_01.csv"]
    target_types = ("Drink", "Main", "Snack")
    # (TicketID, MemberID) -> {Type: [count, sum_price]}
    tickets: dict[tuple[int, int], dict[str, list[Any]]] = defaultdict(
        lambda: {t: [0, 0.0] for t in target_types}
    )

    for row in tbl.rows:
        ticket_id = _to_int(row["TicketID"], "TicketID")
        member_val = _to_int_or_none(row.get("MemberID"))
        member_id = 0 if member_val is None else member_val
        price_val = _to_float_or_none(row.get("Price"))
        price = 1.5 if price_val is None else price_val
        prod_type = str(row["Type"]).strip()
        if prod_type in target_types:
            bucket = tickets[(ticket_id, member_id)][prod_type]
            bucket[0] += 1
            bucket[1] += price

    out_rows: list[dict[str, Any]] = []
    for (ticket_id, member_id), by_type in tickets.items():
        n_deals = min(by_type[t][0] for t in target_types)
        if n_deals <= 0:
            continue
        total_ticket_price = sum(by_type[t][1] for t in target_types)
        total_deal_earnings = n_deals * 5.0
        excess_sum = 0.0
        for t in target_types:
            cnt, s_price = by_type[t]
            avg = (s_price / cnt) if cnt > 0 else 0.0
            excess_sum += (cnt - n_deals) * avg
        if binary64_scaled_round:
            # Semántica pandas/NumPy (np.round(..., 2)): escala en binary64 (x * 100.0),
            # redondea al entero par más cercano y reescala (/ 100.0).
            total_excess = round(excess_sum * 100.0) / 100.0
        else:
            total_excess = round(excess_sum, 2)
        variance = total_ticket_price - (total_deal_earnings + total_excess)
        out_rows.append({
            "Total Ticket Price": total_ticket_price,
            "Ticket Price Variance to Meal Deal Earnings": variance,
            "Total Meal Deal Earnings": total_deal_earnings,
            "Total Excess": total_excess,
            "TicketID": ticket_id,
            "MemberID": member_id,
        })

    cols = (
        "Total Ticket Price",
        "Ticket Price Variance to Meal Deal Earnings",
        "Total Meal Deal Earnings",
        "Total Excess",
        "TicketID",
        "MemberID",
    )
    return TabularData(columns=cols, rows=tuple(out_rows))


_GAP_RE = re.compile(r"^\s*([+-])?\s*(?:(\d+)\s*h)?\s*(?:(\d+)\s*')?\s*(?:(\d+)\s*'')?\s*$")


def _parse_gap_seconds(raw_gap: Any) -> int:
    text = str(raw_gap).strip()
    if text == "-":
        return 0
    m = _GAP_RE.fullmatch(text)
    if not m:
        raise ReferenceDomainError(f"formato de Gap no reconocido: {raw_gap!r}")
    sign = -1 if m.group(1) == "-" else 1
    hours = int(m.group(2) or 0)
    mins = int(m.group(3) or 0)
    secs = int(m.group(4) or 0)
    return sign * (hours * 3600 + mins * 60 + secs)


def ref_case_019(inputs: dict[str, TabularData]) -> TabularData:
    """Referencia C0 independiente para case_019."""
    tbl = inputs["input_01.csv"]
    by_team: dict[str, list[float]] = defaultdict(list)
    for row in tbl.rows:
        team = str(row["Team"]).strip()
        secs = _parse_gap_seconds(row["Gap"])
        by_team[team].append(secs / 60.0)

    out_rows: list[dict[str, Any]] = []
    for team, gaps_min in by_team.items():
        n_riders = len(gaps_min)
        if n_riders < 7:
            continue
        avg_min = math.floor(sum(gaps_min) / n_riders)
        if avg_min <= 100:
            out_rows.append({
                "Team Avg Gap in Mins": avg_min,
                "Team": team,
                "Number of Riders": n_riders,
            })

    out_rows.sort(key=lambda r: (r["Team Avg Gap in Mins"], r["Team"]))
    return TabularData(columns=("Team Avg Gap in Mins", "Team", "Number of Riders"), rows=tuple(out_rows))


def ref_case_022(inputs: dict[str, TabularData]) -> TabularData:
    """Referencia C0 independiente para case_022."""
    tbl = inputs["input_01.csv"]
    if "Date" not in tbl.columns or "Sales" not in tbl.columns:
        raise ReferenceDomainError("case_022 requiere columnas 'Date' y 'Sales'")
    parsed: list[tuple[date, str, float]] = []
    for row in tbl.rows:
        raw_date = "" if is_na(row.get("Date")) else str(row["Date"]).strip()
        try:
            dt = datetime.strptime(raw_date, "%d/%m/%Y").date()
        except ValueError as exc:
            raise ReferenceDomainError(f"fecha inválida en case_022 (esperado DD/MM/YYYY): {row.get('Date')!r}") from exc
        sales_val = _to_float_or_none(row.get("Sales"))
        if sales_val is None:
            raise ReferenceDomainError("Sales nulo no permitido en case_022")
        parsed.append((dt, raw_date, sales_val))

    parsed.sort(key=lambda x: x[0])
    out_rows: list[dict[str, Any]] = []
    for idx, (dt, _raw_date, sales) in enumerate(parsed):
        if idx < 6:
            mavg: float | None = None
        else:
            window = [parsed[j][2] for j in range(idx - 6, idx + 1)]
            mavg = round(sum(window) / 7.0, 2)
        out_rows.append({
            "Date": dt.strftime("%d/%m/%Y"),
            "Sales": sales,
            "Moving Avg Sales": mavg,
        })

    return TabularData(columns=("Date", "Sales", "Moving Avg Sales"), rows=tuple(out_rows))


def ref_case_032(inputs: dict[str, TabularData]) -> TabularData:
    """Referencia C0 independiente para case_032."""
    tbl = inputs["input_01.csv"]
    out_rows: list[dict[str, Any]] = []
    pairs = (("Product 1", "Sales"), ("Product 2", "Sales.1"))
    for prod_col, sales_col in pairs:
        for row in tbl.rows:
            raw_prod = row.get(prod_col)
            if is_na(raw_prod) or str(raw_prod).strip() == "":
                continue
            product = str(raw_prod).replace("-", " ")
            sales = _to_int(row[sales_col], sales_col)
            parts = [p.strip() for p in str(row["Address"]).split(",")]
            if len(parts) != 4:
                raise ReferenceDomainError(f"Address no tiene 4 componentes: {row['Address']!r}")
            prop_info, town, postal, country = parts
            digits = re.search(r"\d+", prop_info)
            if not digits:
                raise ReferenceDomainError(f"sin número de propiedad en: {prop_info!r}")
            prop_num = int(digits.group(0))
            out_rows.append({
                "Property Number": prop_num,
                "Town": town,
                "Postal Code": postal,
                "Country": country,
                "Customer": str(row["Customer"]),
                "Product": product,
                "Sales": sales,
            })

    cols = ("Property Number", "Town", "Postal Code", "Country", "Customer", "Product", "Sales")
    return TabularData(columns=cols, rows=tuple(out_rows))


REFERENCE_FUNCTIONS: dict[str, tuple[str, Callable[[dict[str, TabularData]], TabularData]]] = {
    "case_001": ("1.0.0", ref_case_001),
    "case_002": ("1.0.0", ref_case_002),
    "case_003": ("1.0.0", ref_case_003),
    "case_009": ("1.0.0", ref_case_009),
    "case_014": ("1.1.0", ref_case_014_v1_1_0),
    "case_019": ("1.0.0", ref_case_019),
    "case_022": ("1.0.0", ref_case_022),
    "case_032": ("1.0.0", ref_case_032),
}

REFERENCE_VERSIONS: dict[str, dict[str, Callable[[dict[str, TabularData]], TabularData]]] = {
    "case_001": {"1.0.0": ref_case_001},
    "case_002": {"1.0.0": ref_case_002},
    "case_003": {"1.0.0": ref_case_003},
    "case_009": {"1.0.0": ref_case_009},
    "case_014": {"1.0.0": ref_case_014, "1.1.0": ref_case_014_v1_1_0},
    "case_019": {"1.0.0": ref_case_019},
    "case_022": {"1.0.0": ref_case_022},
    "case_032": {"1.0.0": ref_case_032},
}


def _resolve_reference(
    task_id: str, version: str | None = None
) -> tuple[str, Callable[[dict[str, TabularData]], TabularData]]:
    if task_id not in REFERENCE_FUNCTIONS:
        raise KeyError(f"no existe referencia C0 registrada para {task_id!r}")
    if version is None:
        return REFERENCE_FUNCTIONS[task_id]
    versions = REFERENCE_VERSIONS.get(task_id, {})
    if version not in versions:
        raise KeyError(f"versión {version!r} no registrada para {task_id!r}")
    return version, versions[version]


def get_reference_metadata(task_id: str, *, version: str | None = None) -> ReferenceImplementation:
    resolved_version, fn = _resolve_reference(task_id, version)
    import inspect

    src_bytes = inspect.getsource(fn).encode("utf-8")
    if fn in (ref_case_014, ref_case_014_v1_1_0):
        src_bytes = src_bytes + b"\n" + inspect.getsource(_run_case_014).encode("utf-8")
    return ReferenceImplementation(
        reference_id=f"c0_{task_id}_v{resolved_version}",
        task_id=task_id,
        version=resolved_version,
        implementation_sha256=hashlib.sha256(src_bytes).hexdigest(),
    )


def run_reference(
    task_id: str,
    inputs: dict[str, TabularData],
    *,
    version: str | None = None,
) -> TabularData:
    _, fn = _resolve_reference(task_id, version)
    return fn(inputs)


def contrast_reference_with_gt(
    task_id: str,
    inputs: dict[str, TabularData],
    gt_table: TabularData,
    spec: FunctionalTaskSpec,
    *,
    version: str | None = None,
    contract_sha256: str | None = None,
    reference_files_sha256: dict[str, str] | None = None,
    alternatives_for_review: list[str] | None = None,
) -> ContrastReport:
    """Contrasta la referencia C0 ya fijada contra GT en el espacio de referencia."""
    meta = get_reference_metadata(task_id, version=version)
    c0_out = run_reference(task_id, inputs, version=version)
    sep = compare_content_and_order(c0_out, gt_table, spec)
    comp = sep.order_result
    status: Literal["CONFORME_CON_GT", "DISCORDANCIA_DOCUMENTADA"] = (
        "CONFORME_CON_GT" if comp.equivalent else "DISCORDANCIA_DOCUMENTADA"
    )
    resolved_contract_sha = contract_sha256 or hashlib.sha256(
        spec.model_dump_json().encode("utf-8")
    ).hexdigest()
    discrepancy_type = "NONE" if comp.equivalent else comp.mismatch_kind.value
    if comp.equivalent:
        witness_desc = f"Sin discrepancia: {len(c0_out.rows)} filas equivalentes con GT."
    else:
        witness_desc = (
            f"{comp.mismatch_kind.value}: rows_c0={len(c0_out.rows)}, "
            f"rows_gt={len(gt_table.rows)}; detalle={'; '.join(comp.details)}"
        )
    policy_used = {
        "order_sensitive": spec.equivalence.order_sensitive,
        "order_by": list(spec.equivalence.order_by),
        "preserve_duplicates": spec.equivalence.preserve_duplicates,
        "default_float_atol": spec.equivalence.default_float_atol,
        "default_float_rtol": spec.equivalence.default_float_rtol,
        "column_tolerances": dict(spec.equivalence.column_tolerances),
    }
    return ContrastReport(
        task_id=task_id,
        reference_id=meta.reference_id,
        reference_version=meta.version,
        contract_sha256=resolved_contract_sha,
        c0_implementation_sha256=meta.implementation_sha256,
        reference_files_sha256=reference_files_sha256 or {},
        contrast_status=status,
        discrepancy_type=discrepancy_type,
        comparison=comp,
        content_comparison=sep.content_result,
        order_comparison=sep.order_result if spec.equivalence.order_sensitive else None,
        witness_description=witness_desc,
        policy_used=policy_used,
        alternatives_for_review=alternatives_for_review or [],
        notes=comp.details,
    )
