import hashlib
from pathlib import Path
import json

import pytest
from pydantic import ValidationError

from tesis_exp.benchmark.prepbench import (
    build_prepbench_manifest,
    materialize_clarified_workspace,
    validate_manifest_file,
    write_manifest_file,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
MANIFEST_PATH = REPO_ROOT / "datasets" / "manifests" / "prepbench.json"


def test_committed_prepbench_manifest_is_valid_and_complete():
    manifest = validate_manifest_file(MANIFEST_PATH)
    assert manifest.commit_sha == "993a3139da932e144d588f7b775d092827fc89c8"
    assert manifest.experimental_mode == "clarified"
    assert manifest.git_branch == "main"
    assert manifest.counts["cases"] == 306
    assert manifest.counts["input_tables"] == 829
    assert manifest.counts["inspected_ok"] == 306
    assert len(manifest.preliminary_candidate_queue) == 306
    assert manifest.scientific_eligibility_declared is False
    assert manifest.pilot_tasks_selected is False
    assert manifest.licenses["allow_public_csv_or_gt_redistribution"] is False


def test_manifest_rejects_public_redistribution_or_eligibility_claim(tmp_path):
    raw = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    raw["licenses"]["allow_public_csv_or_gt_redistribution"] = True
    bad_path = tmp_path / "bad_lic.json"
    bad_path.write_text(json.dumps(raw), encoding="utf-8")
    with pytest.raises(ValidationError, match="redistribución"):
        validate_manifest_file(bad_path)

    raw2 = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    raw2["scientific_eligibility_declared"] = True
    bad_path2 = tmp_path / "bad_elig.json"
    bad_path2.write_text(json.dumps(raw2), encoding="utf-8")
    with pytest.raises(ValidationError):
        validate_manifest_file(bad_path2)


def test_build_manifest_records_limitations_for_incomplete_case(tmp_path):
    for rel in (
        "LICENSE",
        "NOTICE.md",
        "CITATION.cff",
        "pyproject.toml",
        "README.md",
        "docs/DATASET.md",
        "scripts/validate_dataset.py",
        "scripts/prepare_run.py",
    ):
        p = tmp_path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("stub\n", encoding="utf-8")
    (tmp_path / "data").mkdir(parents=True, exist_ok=True)
    (tmp_path / "data/case_links.txt").write_text(
        '"https://preppindata.blogspot.com/2019/02/2019-week-1.html"\n',
        encoding="utf-8",
    )

    c1 = tmp_path / "data/case_001"
    (c1 / "inputs").mkdir(parents=True)
    (c1 / "inputs/a.csv").write_text("x\n1\n", encoding="utf-8")
    (c1 / "query_full.md").write_text("Clarified query\n", encoding="utf-8")
    (c1 / "query.md").write_text("Orig query\n", encoding="utf-8")
    (tmp_path / "src/evaluate/gt/case_001").mkdir(parents=True)

    c2 = tmp_path / "data/case_002"
    (c2 / "inputs").mkdir(parents=True)

    manifest = build_prepbench_manifest(
        tmp_path,
        commit_sha="a" * 40,
        commit_date_iso="2026-07-14T00:00:00Z",
    )
    assert manifest.counts["inspected_ok"] == 1
    assert manifest.counts["excluded"] == 1
    assert manifest.preliminary_candidate_queue == ["case_001"]
    assert manifest.cases[1].inspection_status == "EXCLUIDO"
    assert "sin_tablas_de_entrada" in manifest.cases[1].technical_limitations


def test_materialize_clarified_workspace_excludes_amb_kb_and_rejects_symlinks(tmp_path):
    case_dir = tmp_path / "data/case_001"
    (case_dir / "inputs").mkdir(parents=True)
    (case_dir / "inputs/t1.csv").write_text("a,b\n1,2\n", encoding="utf-8")
    (case_dir / "query_full.md").write_text("Full clarified request\n", encoding="utf-8")
    (case_dir / "amb_kb.json").write_text('{"secret_qa": true}\n', encoding="utf-8")

    dest = tmp_path / "ws/case_001"
    materialize_clarified_workspace(case_dir, dest)
    assert (dest / "query.md").read_text(encoding="utf-8") == "Full clarified request\n"
    assert (dest / "inputs/t1.csv").read_text(encoding="utf-8") == "a,b\n1,2\n"
    assert not (dest / "amb_kb.json").exists()

    outside = tmp_path / "secret.csv"
    outside.write_text("secret\n", encoding="utf-8")
    link = case_dir / "inputs/escape.csv"
    try:
        link.symlink_to(outside)
    except OSError:
        pytest.skip("El entorno Windows actual no permite crear symlinks sin privilegios")
    with pytest.raises(ValueError, match="symlink"):
        materialize_clarified_workspace(case_dir, tmp_path / "ws/bad")


def test_materialize_clarified_workspace_rejects_query_symlink_overlap_and_dirty_dest(tmp_path):
    case_dir = tmp_path / "data/case_001"
    (case_dir / "inputs").mkdir(parents=True)
    (case_dir / "inputs/t1.csv").write_text("a,b\n1,2\n", encoding="utf-8")
    (case_dir / "query_full.md").write_text("Full clarified request\n", encoding="utf-8")
    gt_dir = tmp_path / "protected_gt"
    gt_dir.mkdir(parents=True)
    gt_file = gt_dir / "secret_gt.md"
    gt_file.write_text("GT", encoding="utf-8")

    # Solapamiento con fuente, segmento prohibido y ruta protegida
    with pytest.raises(ValueError, match="solapa"):
        materialize_clarified_workspace(case_dir, case_dir / "sub")
    with pytest.raises(ValueError, match="segmento protegido"):
        materialize_clarified_workspace(case_dir, tmp_path / "gt/ws")
    with pytest.raises(ValueError, match="solapa"):
        materialize_clarified_workspace(case_dir, gt_dir / "ws", protected_roots=(gt_dir,))

    # Destino preexistente con archivo ajeno
    dirty = tmp_path / "ws/dirty"
    dirty.mkdir(parents=True)
    (dirty / "ajeno.txt").write_text("x", encoding="utf-8")
    with pytest.raises(ValueError, match="no está vacío"):
        materialize_clarified_workspace(case_dir, dirty)

    # query_full.md como symlink hacia material protegido
    case_sym = tmp_path / "data/case_002"
    (case_sym / "inputs").mkdir(parents=True)
    (case_sym / "inputs/t1.csv").write_text("a\n1\n", encoding="utf-8")
    try:
        (case_sym / "query_full.md").symlink_to(gt_file)
    except OSError:
        pytest.skip("El entorno Windows actual no permite crear symlinks sin privilegios")
    with pytest.raises(ValueError, match="symlink"):
        materialize_clarified_workspace(case_sym, tmp_path / "ws/sym_q")


def test_manifest_and_sha256sums_use_deterministic_lf_and_match_bytes(tmp_path):
    manifest_bytes = MANIFEST_PATH.read_bytes()
    assert b"\r\n" not in manifest_bytes, "prepbench.json debe conservar LF determinista sin CRLF"

    sums_path = REPO_ROOT / "SHA256SUMS.txt"
    sums_bytes = sums_path.read_bytes()
    assert b"\r\n" not in sums_bytes, "SHA256SUMS.txt debe conservar LF determinista sin CRLF"

    entries = dict(
        line.split("  ", 1)[::-1]
        for line in sums_bytes.decode("utf-8").splitlines()
        if line.strip()
    )
    assert entries["datasets/manifests/prepbench.json"] == hashlib.sha256(manifest_bytes).hexdigest()

    # write_manifest_file garantiza LF incluso en Windows
    manifest = validate_manifest_file(MANIFEST_PATH)
    out = tmp_path / "re_manifest.json"
    write_manifest_file(manifest, out)
    assert b"\r\n" not in out.read_bytes()
