"""Pruebas unitarias para WP-02-T02, T03, T04, T07 y T08."""
from __future__ import annotations

from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from tesis_exp.adjudication.review import (
    BlindAdjudicationSubmission,
    BlindLeakageError,
    build_blind_review_item,
    build_blind_review_package,
    hash_evidence_payload,
)
from tesis_exp.adjudication.statuses import (
    DefectTag,
    SUTAdjudicationStatus,
    SUTStatusSignals,
    adjudicate_sut_status,
)
from tesis_exp.contracts.models import ReviewState
from tesis_exp.contracts.task_spec import FunctionalTaskSpec
from tesis_exp.controls.c0.bank import EXACT_COVERED_ASPECTS, build_dev_task_specs, evaluate_c0_bank, get_c0_control_fixtures
from tesis_exp.controls.c1.mutants import (
    evaluate_c1_mutants,
    evaluate_single_mutant,
    mut_case_003_strict_less_than_filter,
)
from tesis_exp.oracle.comparators import TabularData, compare_against_spec
from tesis_exp.oracle.reference import run_reference
from tesis_exp.reporting.oe1 import OE1UnitRecord, build_oe1_report

SHA_A = "a" * 64
SHA_B = "b" * 64
SHA_C = "c" * 64
SHA_D = "d" * 64


def test_wp02_t02_status_precedence_never_confuses_failures_with_silent_defects():
    # Error de sintaxis prevalece incluso si hay señales de discrepancia
    dec_syntax = adjudicate_sut_status(
        SUTStatusSignals(
            syntax_error=True,
            timed_out=True,
            raised_exception=True,
            semantic_discrepancy=True,
            has_independent_witness=True,
            defect_tags=[DefectTag.DEF_AGG],
        )
    )
    assert dec_syntax.status == SUTAdjudicationStatus.ERROR_SINTAXIS
    assert dec_syntax.is_silent_defect is False
    assert dec_syntax.is_technical_failure is True

    # Timeout prevalece sobre excepción y salida inválida
    dec_to = adjudicate_sut_status(SUTStatusSignals(timed_out=True, raised_exception=True, structural_valid=False))
    assert dec_to.status == SUTAdjudicationStatus.TIMEOUT
    assert dec_to.is_silent_defect is False

    # Discrepancia sin testigo o sin etiqueta taxonómica -> INDETERMINADO
    dec_no_wit = adjudicate_sut_status(
        SUTStatusSignals(semantic_discrepancy=True, has_independent_witness=False, defect_tags=[DefectTag.DEF_FILT])
    )
    assert dec_no_wit.status == SUTAdjudicationStatus.INDETERMINADO

    # Defecto silencioso confirmado válido con múltiples etiquetas ordenadas
    dec_ok = adjudicate_sut_status(
        SUTStatusSignals(
            semantic_discrepancy=True,
            has_independent_witness=True,
            defect_tags=[DefectTag.DEF_ORD, DefectTag.DEF_AGG],
        )
    )
    assert dec_ok.status == SUTAdjudicationStatus.DEFECTO_SEMANTICO_CONFIRMADO
    assert dec_ok.is_silent_defect is True
    assert dec_ok.defect_tags == [DefectTag.DEF_AGG, DefectTag.DEF_ORD]


def test_wp02_t03_c0_bank_reproducible_and_no_universal_claim():
    controls = evaluate_c0_bank()
    assert len(controls) == 8
    assert {c.task_id for c in controls} == {
        "case_001", "case_002", "case_003", "case_009",
        "case_014", "case_019", "case_022", "case_032",
    }
    for ctrl in controls:
        assert ctrl.corpus == "C0"
        assert ctrl.development_candidates_covered == "8_of_8"
        assert ctrl.positive_verified is True
        assert ctrl.boundary_verified is True
        assert ctrl.negative_control_verified is True
        assert ctrl.covered_aspects == EXACT_COVERED_ASPECTS[ctrl.task_id]
        assert ctrl.universal_correctness_claimed is False
        assert ctrl.human_review == ReviewState.RESTRINGIDO
        assert len(ctrl.input_sha256) == 64
        assert len(ctrl.expected_output_sha256) == 64
        assert len(ctrl.boundary_input_sha256) == 64
        assert len(ctrl.witness_sha256) == 64
        assert len(ctrl.declared_limitations) >= 1


def test_wp02_t04_c1_mutants_separate_silent_positives_from_equivalent_and_failures():
    mutants = evaluate_c1_mutants()
    by_id = {m.mutant_id: m for m in mutants}

    # 3 mutantes silenciosos positivos válidos con testigo real y confirmación humana separada
    for mid in ("c1_001_omit_blue", "c1_002_last_dup", "c1_003_lt_filter"):
        m = by_id[mid]
        assert m.disposition == "VALID_SILENT_MUTANT"
        assert m.auto_verification == "AUTO_DISCREPANCIA_SILENCIOSA"
        assert m.human_confirmation == ReviewState.PENDIENTE
        assert m.adjudicated_status == SUTAdjudicationStatus.DEFECTO_SEMANTICO_CONFIRMADO
        assert m.witness is not None
        assert m.witness_sha256 == m.witness.witness_sha256
        assert m.witness.discrepancy_detail
        assert m.is_llm_c2 is False

    # c1_001_order_desc NO se cuenta como DEF-ORD confirmado mientras el orden de case_001 esté disputado
    m_ord = by_id["c1_001_order_desc"]
    assert m_ord.disposition == "INDETERMINADO_ASPECTO_DISPUTADO"
    assert m_ord.auto_verification == "AUTO_ASPECTO_DISPUTADO"
    assert m_ord.adjudicated_status == SUTAdjudicationStatus.INDETERMINADO
    assert m_ord.defect_tags == []

    # Mutante equivalente excluido de positivos
    assert by_id["c1_001_equiv_noop"].disposition == "EQUIVALENT_EXCLUDED"
    assert by_id["c1_001_equiv_noop"].auto_verification == "AUTO_EQUIVALENTE"
    assert by_id["c1_001_equiv_noop"].witness is None

    # Mutantes con crash o esquema inválido excluidos de positivos silenciosos
    assert by_id["c1_001_crash"].disposition == "TECHNICAL_FAILURE_EXCLUDED"
    assert by_id["c1_001_crash"].adjudicated_status == SUTAdjudicationStatus.EXCEPCION
    assert by_id["c1_001_extra_col"].disposition == "TECHNICAL_FAILURE_EXCLUDED"
    assert by_id["c1_001_extra_col"].adjudicated_status == SUTAdjudicationStatus.SALIDA_INVALIDA


def test_wp02_t04_c1_003_lt_filter_only_mutates_boundary_and_preserves_dates():
    specs = build_dev_task_specs()
    spec_003 = specs["case_003"]
    valid_in, _ = get_c0_control_fixtures()["case_003"]
    c0_out = run_reference("case_003", valid_in)
    mut_out = mut_case_003_strict_less_than_filter(valid_in)

    # Salida estructuralmente admisible
    comp = compare_against_spec(mut_out, c0_out, spec_003)
    assert comp.structural_valid is True
    assert comp.equivalent is False

    # Comportamiento idéntico en filas no afectadas (idx=0..clen-2, aquí mes 1 y 2 para Ana/Luis)
    # Solo falta la fila frontera donde Length == Contract Length (Ana mes 2: 10/02/2019 y Luis mes 1: 05/01/2019)
    assert len(mut_out.rows) == 1
    assert mut_out.rows[0] == {
        "Payment Date": "10/01/2019",
        "Name": "Ana",
        "Monthly Cost": 15,
        "Contract Length (months)": 2,
        "Start Date": "10/01/2019",
    }

    # Prueba con contrato de 3 meses para comprobar que el desplazamiento de mes (+1 mes) NO está mutado
    three_month_in = {
        "input_01.csv": TabularData(
            columns=("Name", "Monthly Cost", "Contract Length (months)", "Start Date"),
            rows=({"Name": "Carla", "Monthly Cost": 30, "Contract Length (months)": 3, "Start Date": "2019-01-15"},),
        ),
        "input_02.csv": TabularData(columns=("Length",), rows=({"Length": 1}, {"Length": 2}, {"Length": 3})),
    }
    c0_3m = run_reference("case_003", three_month_in)
    mut_3m = mut_case_003_strict_less_than_filter(three_month_in)
    assert mut_3m.rows == c0_3m.rows[:2]  # Mes 1 (15/01/2019) y Mes 2 (15/02/2019) exactos; solo falta Mes 3


def test_wp02_t04_mutant_without_concrete_witness_is_indeterminate(monkeypatch):
    from tesis_exp.oracle import comparators

    specs = build_dev_task_specs()
    valid_in, _ = get_c0_control_fixtures()["case_001"]
    orig_compare = comparators.compare_against_spec

    def _no_witness_compare(actual, expected, spec: FunctionalTaskSpec):
        res = orig_compare(actual, expected, spec)
        return res.model_copy(update={"first_witness": None})

    from tesis_exp.controls.c1.mutants import mut_case_001_wrong_agg_omit_blue

    monkeypatch.setattr("tesis_exp.oracle.classification.compare_against_spec", _no_witness_compare)
    res = evaluate_single_mutant(
        mutant_id="c1_no_wit",
        task_id="case_001",
        category="derivada_agregacion",
        diff_summary="Sin testigo",
        tags=[DefectTag.DEF_DERIV],
        fn=mut_case_001_wrong_agg_omit_blue,
        valid_in=valid_in,
        spec=specs["case_001"],
    )
    assert res.disposition == "INDETERMINADO_EVIDENCIA_INSUFICIENTE"
    assert res.auto_verification == "AUTO_EVIDENCIA_INSUFICIENTE"
    assert res.witness is None


def test_wp02_t07_blind_adjudication_hides_arm_and_validates_tags():
    pkg = build_blind_review_package(
        adjudication_id="adj_001",
        task_id="case_001",
        sut_id="c1_001_omit_blue",
        corpus="C1",
        sut_sha256=SHA_A,
        reference_id="c0_case_001_v1.0.0",
        reference_sha256=SHA_B,
        witness_input={"row": 0, "Blue Cars": 4},
        sut_output={"Total Cars Sold": 3},
        reference_output={"Total Cars Sold": 7},
        discrepancy_facts={"column": "Total Cars Sold", "expected": 7, "actual": 3},
        discrepancy_summary="Omite Blue Cars en el cálculo de Total Cars Sold (Average preservado)",
        source_arm="A+B",
    )
    dumped = pkg.reviewer_prompt.model_dump()
    assert pkg.reviewer_prompt.blind_id.startswith("blind_")
    for forbidden in ("arm", "source_arm", "sut_id", "corpus", "reference_id", "adjudication_id"):
        assert forbidden not in dumped
    assert pkg.audit_mapping.blind_id == pkg.reviewer_prompt.blind_id
    assert pkg.audit_mapping.sut_id == "c1_001_omit_blue"
    assert pkg.audit_mapping.source_arm == "A+B"

    # Datos legítimos con letras A/B y palabras técnicas se conservan sin falsos positivos
    legit_pkg = build_blind_review_package(
        adjudication_id="adj_002",
        task_id="case_001",
        sut_id="c2_001_cand_01",
        corpus="C2",
        sut_sha256=SHA_A,
        reference_id="c0_case_001_v1.0.0",
        reference_sha256=SHA_B,
        witness_input={"Dealership": "A", "Product": "B", "Group": "Wholesale"},
        sut_output={"Total Cars Sold": 3},
        reference_output={"Total Cars Sold": 7},
        discrepancy_facts={"dealership": "A", "product": "B"},
        discrepancy_summary="Diferencia en Dealership A y Producto B para Total Cars Sold",
        source_arm="B",
    )
    assert legit_pkg.reviewer_prompt.witness_input_summary["Dealership"] == "A"
    assert "Dealership A" in legit_pkg.reviewer_prompt.discrepancy_summary

    # Filtración directa o indirecta debe rechazarse (texto libre y metadatos anidados)
    for bad_kw in (
        {"discrepancy_summary": "Detectado en brazo A+B sobre c1_001_omit_blue"},
        {"discrepancy_summary": "Hallazgo mediante estrategia A en evaluación"},
        {"discrepancy_summary": "Alerta reportada por método B"},
        {"discrepancy_summary": "Diferencia observada en grupo A+B"},
        {"discrepancy_summary": "Violación de MR-02 en prueba metamórfica"},
        {"witness_input": {"nested": {"strategy": "A"}}},
        {"witness_input": {"nested": {"grupo": "A+B"}}},
        {"discrepancy_facts": {"meta": {"método": "B"}}},
        {"discrepancy_facts": {"note": "origen de alerta A"}},
    ):
        kwargs = {
            "adjudication_id": "adj_001",
            "task_id": "case_001",
            "sut_id": "c1_001_omit_blue",
            "corpus": "C1",
            "sut_sha256": SHA_A,
            "reference_id": "c0_case_001_v1.0.0",
            "reference_sha256": SHA_B,
            "witness_input": {"row": 0},
            "sut_output": {"Total Cars Sold": 3},
            "reference_output": {"Total Cars Sold": 7},
            "discrepancy_summary": "Diferencia en Total Cars Sold",
            "discrepancy_facts": {},
        }
        kwargs.update(bad_kw)
        with pytest.raises(BlindLeakageError):
            build_blind_review_item(**kwargs)  # type: ignore[arg-type]

    with pytest.raises(ValidationError, match="al menos una etiqueta"):
        BlindAdjudicationSubmission(
            adjudication_id="adj_001",
            task_id="case_001",
            sut_id="c1_001_omit_blue",
            corpus="C1",
            sut_sha256=SHA_A,
            reference_sha256=SHA_B,
            witness_sha256=SHA_C,
            functional_evidence_sha256=hash_evidence_payload({"w": 1}),
            status=SUTAdjudicationStatus.DEFECTO_SEMANTICO_CONFIRMADO,
            defect_tags=[],
            justification="Sin etiqueta debe fallar",
            reviewer_id="mrcastilla8",
            reviewed_at_utc=datetime.now(timezone.utc),
        )

    sub = BlindAdjudicationSubmission(
        adjudication_id="adj_001",
        task_id="case_001",
        sut_id="c1_001_omit_blue",
        corpus="C1",
        sut_sha256=SHA_A,
        reference_sha256=SHA_B,
        witness_sha256=SHA_C,
        functional_evidence_sha256=SHA_D,
        status=SUTAdjudicationStatus.DEFECTO_SEMANTICO_CONFIRMADO,
        defect_tags=[DefectTag.DEF_DERIV, DefectTag.DEF_AGG],
        justification="Testigo sintético C1",
        reviewer_id="mrcastilla8",
        reviewed_at_utc=datetime.now(timezone.utc),
        review_state=ReviewState.APROBADO,
    )
    rec = sub.to_adjudication_record(review_act_sha256=SHA_A)
    assert rec.label == "DEFECTO_CONFIRMADO"


def test_wp02_t08_oe1_report_separates_corpora_and_avoids_double_counting():
    records = [
        OE1UnitRecord(task_id="case_001", sut_id="c0_001", corpus="C0", status=SUTAdjudicationStatus.CONFORME_EN_DOMINIO),
        OE1UnitRecord(
            task_id="case_001",
            sut_id="c1_001_omit_blue",
            corpus="C1",
            status=SUTAdjudicationStatus.DEFECTO_SEMANTICO_CONFIRMADO,
            defect_tags=[DefectTag.DEF_DERIV, DefectTag.DEF_AGG],
        ),
        OE1UnitRecord(task_id="case_001", sut_id="c1_001_crash", corpus="C1", status=SUTAdjudicationStatus.EXCEPCION),
    ]
    report = build_oe1_report(records)
    assert report.by_corpus["C0"].total_programs == 1
    assert report.by_corpus["C0"].silent_defect_count == 0
    assert report.by_corpus["C1"].total_programs == 2
    assert report.by_corpus["C1"].silent_defect_count == 1
    assert report.by_corpus["C1"].multilabel_programs == 1
    assert report.by_corpus["C1"].defect_category_counts == {"DEF-AGG": 1, "DEF-DERIV": 1}
    # C2 vacío -> NO_ESTIMABLE, nunca 0 %
    assert report.by_corpus["C2"].total_programs == 0
    assert report.by_corpus["C2"].silent_defect_rate == "NO_ESTIMABLE"

    # Unidad primaria duplicada debe rechazarse
    with pytest.raises(ValueError, match="unidad primaria duplicada"):
        build_oe1_report([records[0], records[0]])
