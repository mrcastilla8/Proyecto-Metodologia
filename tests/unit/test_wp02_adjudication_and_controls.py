"""Pruebas unitarias para WP-02-T02, T03, T04, T07 y T08."""
from __future__ import annotations

from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from tesis_exp.adjudication.review import (
    BlindAdjudicationSubmission,
    build_blind_review_item,
    hash_evidence_payload,
)
from tesis_exp.adjudication.statuses import (
    DefectTag,
    SUTAdjudicationStatus,
    SUTStatusSignals,
    adjudicate_sut_status,
)
from tesis_exp.contracts.models import ReviewState
from tesis_exp.controls.c0.bank import evaluate_c0_bank
from tesis_exp.controls.c1.mutants import evaluate_c1_mutants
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
    assert len(controls) == 3
    for ctrl in controls:
        assert ctrl.corpus == "C0"
        assert ctrl.universal_correctness_claimed is False
        assert ctrl.human_review == ReviewState.PENDIENTE


def test_wp02_t04_c1_mutants_separate_silent_positives_from_equivalent_and_failures():
    mutants = evaluate_c1_mutants()
    by_id = {m.mutant_id: m for m in mutants}

    # 4 mutantes silenciosos positivos con testigo independiente
    for mid in ("c1_001_omit_blue", "c1_001_order_desc", "c1_002_last_dup", "c1_003_lt_filter"):
        assert by_id[mid].disposition == "VALID_SILENT_MUTANT"
        assert by_id[mid].adjudicated_status == SUTAdjudicationStatus.DEFECTO_SEMANTICO_CONFIRMADO
        assert by_id[mid].witness_sha256 is not None
        assert by_id[mid].is_llm_c2 is False

    # Mutante equivalente excluido de positivos
    assert by_id["c1_001_equiv_noop"].disposition == "EQUIVALENT_EXCLUDED"
    assert by_id["c1_001_equiv_noop"].witness_sha256 is None

    # Mutantes con crash o esquema inválido excluidos de positivos silenciosos
    assert by_id["c1_001_crash"].disposition == "TECHNICAL_FAILURE_EXCLUDED"
    assert by_id["c1_001_crash"].adjudicated_status == SUTAdjudicationStatus.EXCEPCION
    assert by_id["c1_001_extra_col"].disposition == "TECHNICAL_FAILURE_EXCLUDED"
    assert by_id["c1_001_extra_col"].adjudicated_status == SUTAdjudicationStatus.SALIDA_INVALIDA


def test_wp02_t07_blind_adjudication_hides_arm_and_validates_tags():
    item = build_blind_review_item(
        adjudication_id="adj_001",
        task_id="case_001",
        sut_id="c1_001_omit_blue",
        corpus="C1",
        sut_sha256=SHA_A,
        reference_id="c0_case_001_v1.0.0",
        reference_sha256=SHA_B,
        witness_input={"row": 0},
        sut_output={"Total Cars Sold": 3},
        reference_output={"Total Cars Sold": 7},
        discrepancy_summary="Omite Blue Cars",
    )
    assert "arm" not in item.model_dump()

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
