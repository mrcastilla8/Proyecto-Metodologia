"""Pruebas unitarias para referencias independientes C0 sobre fixtures sintéticos (WP-01-T04)."""
from __future__ import annotations

import pytest

from tesis_exp.contracts.task_spec import (
    ColumnDType,
    ColumnSpec,
    EquivalencePolicy,
    FunctionalTaskSpec,
    InputTableSpec,
)
from tesis_exp.oracle.comparators import TabularData
from tesis_exp.oracle.reference import (
    ReferenceDomainError,
    contrast_reference_with_gt,
    get_reference_metadata,
    run_reference,
)

VALID_COMMIT = "993a3139da932e144d588f7b775d092827fc89c8"
VALID_SHA = "c" * 64


def test_c0_case_001_synthetic_and_domain_rejection():
    inputs = {
        "input_01.csv": TabularData(
            columns=("When Sold Year", "When Sold Month", "Dealership", "Red Cars", "Silver Cars", "Black Cars", "Blue Cars"),
            rows=(
                {"When Sold Year": 2019, "When Sold Month": 2, "Dealership": "B", "Red Cars": 1, "Silver Cars": 2, "Black Cars": 3, "Blue Cars": 4},
                {"When Sold Year": 2019, "When Sold Month": 2, "Dealership": "B", "Red Cars": 1, "Silver Cars": 0, "Black Cars": 0, "Blue Cars": 0},
                {"When Sold Year": 2019, "When Sold Month": 1, "Dealership": "A", "Red Cars": 2, "Silver Cars": 2, "Black Cars": 2, "Blue Cars": 2},
            ),
        )
    }
    out = run_reference("case_001", inputs)
    assert len(out.rows) == 2
    assert out.rows[0]["Date"] == "01/01/2019"
    assert out.rows[0]["Total Cars Sold"] == 8
    assert out.rows[1]["Date"] == "01/02/2019"
    assert out.rows[1]["Total Cars Sold"] == 11

    bad_inputs = {
        "input_01.csv": TabularData(
            columns=("When Sold Year", "When Sold Month", "Dealership", "Red Cars", "Silver Cars", "Black Cars", "Blue Cars"),
            rows=({"When Sold Year": 2019, "When Sold Month": 13, "Dealership": "A", "Red Cars": 1, "Silver Cars": 1, "Black Cars": 1, "Blue Cars": 1},),
        )
    }
    with pytest.raises(ReferenceDomainError, match="mes fuera de rango"):
        run_reference("case_001", bad_inputs)


def test_c0_case_003_and_case_009_and_case_032_synthetic():
    out_003 = run_reference(
        "case_003",
        {
            "input_01.csv": TabularData(
                columns=("Name", "Monthly Cost", "Contract Length (months)", "Start Date"),
                rows=(
                    {"Name": "Ana", "Monthly Cost": 10, "Contract Length (months)": 2, "Start Date": "2019-01-15"},
                    {"Name": "Bob", "Monthly Cost": 20, "Contract Length (months)": 1, "Start Date": "2019-01-10"},
                ),
            ),
            "input_02.csv": TabularData(columns=("Length",), rows=({"Length": 1}, {"Length": 2})),
        },
    )
    assert len(out_003.rows) == 3
    # En idx=0, orden inverso de aparición: Bob primero, luego Ana
    assert [r["Name"] for r in out_003.rows] == ["Bob", "Ana", "Ana"]

    out_009 = run_reference(
        "case_009",
        {
            "input_01.csv": TabularData(columns=("Tweet",), rows=({"Tweet": "@C&BSudsCo Great soap, great SOAP!"},)),
            "input_02.csv": TabularData(columns=("Rank", "Word"), rows=({"Rank": 1, "Word": "the"},)),
        },
    )
    assert [(r["Words"], r["Tweet"]) for r in out_009.rows] == [
        ("Great", " Great soap, great SOAP!"),
        ("soap", " Great soap, great SOAP!"),
        ("great", " Great soap, great SOAP!"),
        ("SOAP", " Great soap, great SOAP!"),
    ]

    out_032 = run_reference(
        "case_032",
        {
            "input_01.csv": TabularData(
                columns=("Customer", "Address", "Product 1", "Sales", "Product 2", "Sales.1"),
                rows=({"Customer": "Ana", "Address": "10 Main St, Leeds, LS1, UK", "Product 1": "Soap-Bar", "Sales": 5, "Product 2": "", "Sales.1": 0},),
            )
        },
    )
    assert len(out_032.rows) == 1
    assert out_032.rows[0]["Property Number"] == 10
    assert out_032.rows[0]["Product"] == "Soap Bar"


def test_c0_case_014_case_019_case_022_and_contrast_report():
    out_014 = run_reference(
        "case_014",
        {
            "input_01.csv": TabularData(
                columns=("TicketID", "Date", "MemberID", "Desc", "Price", "Type"),
                rows=(
                    {"TicketID": 1, "Date": "01/01/2019", "MemberID": "", "Desc": "A", "Price": "", "Type": "Drink"},
                    {"TicketID": 1, "Date": "01/01/2019", "MemberID": "", "Desc": "B", "Price": 4.0, "Type": "Main"},
                    {"TicketID": 1, "Date": "01/01/2019", "MemberID": "", "Desc": "C", "Price": 1.0, "Type": "Snack"},
                ),
            )
        },
    )
    assert len(out_014.rows) == 1
    assert out_014.rows[0]["MemberID"] == 0
    assert out_014.rows[0]["Total Ticket Price"] == 6.5
    assert out_014.rows[0]["Total Meal Deal Earnings"] == 5.0

    out_019 = run_reference(
        "case_019",
        {
            "input_01.csv": TabularData(
                columns=("Rank", "Rider", "Rider No.", "Team", "Times", "Gap"),
                rows=tuple(
                    {"Rank": i, "Rider": f"R{i}", "Rider No.": i, "Team": "SKY", "Times": "10h", "Gap": "-" if i == 1 else "+ 00h 02' 00''"}
                    for i in range(1, 8)
                ),
            )
        },
    )
    assert len(out_019.rows) == 1
    assert out_019.rows[0]["Team Avg Gap in Mins"] == 1  # floor(12/7) = 1

    out_022 = run_reference(
        "case_022",
        {
            "input_01.csv": TabularData(
                columns=("Date", "Sales"),
                rows=tuple({"Date": f"0{i}/01/2019", "Sales": float(i * 10)} for i in range(7, 0, -1)),
            )
        },
    )
    assert out_022.rows[0]["Date"] == "01/01/2019"
    assert all(r["Moving Avg Sales"] is None for r in out_022.rows[:6])
    assert out_022.rows[6]["Moving Avg Sales"] == 40.0

    spec = FunctionalTaskSpec(
        task_id="case_022",
        benchmark_commit=VALID_COMMIT,
        benchmark_manifest_sha256=VALID_SHA,
        query_source_sha256=VALID_SHA,
        inputs=[InputTableSpec(filename="input_01.csv", columns=[ColumnSpec(name="Date", dtype=ColumnDType.STR)])],
        output_columns=[
            ColumnSpec(name="Date", dtype=ColumnDType.STR),
            ColumnSpec(name="Sales", dtype=ColumnDType.FLOAT),
            ColumnSpec(name="Moving Avg Sales", dtype=ColumnDType.FLOAT, nullable=True),
        ],
        equivalence=EquivalencePolicy(order_sensitive=True, order_by=["Date"]),
        domain="Fechas DD/MM/YYYY",
    )
    # Simula un GT con orden distinto para probar que contrast_reference_with_gt reporta DISCORDANCIA_DOCUMENTADA
    gt_wrong_order = TabularData(columns=out_022.columns, rows=tuple(reversed(out_022.rows)))
    report = contrast_reference_with_gt(
        "case_022",
        {"input_01.csv": TabularData(columns=("Date", "Sales"), rows=tuple({"Date": f"0{i}/01/2019", "Sales": float(i * 10)} for i in range(1, 8)))},
        gt_wrong_order,
        spec,
    )
    assert report.contrast_status == "DISCORDANCIA_DOCUMENTADA"
    assert get_reference_metadata("case_022").reference_id == "c0_case_022_v1.0.0"
