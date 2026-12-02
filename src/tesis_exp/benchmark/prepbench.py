"""Modelos, constructor y validador del manifiesto PrepBench (PRE-03)."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import shutil
from typing import Literal

from pydantic import Field, field_validator, model_validator

from tesis_exp.contracts.models import GIT_COMMIT_RE, SHA256_RE, StrictRecord, require_sha256

CASE_ID_RE = re.compile(r"^case_(\d{3,})$")
YEAR_RE = re.compile(r"preppindata\.blogspot\.com/(\d{4})/")

RELEASE_FILES_TO_HASH = (
    "LICENSE",
    "NOTICE.md",
    "CITATION.cff",
    "pyproject.toml",
    "README.md",
    "docs/DATASET.md",
    "data/case_links.txt",
    "scripts/validate_dataset.py",
    "scripts/prepare_run.py",
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _case_sort_key(case_id: str) -> tuple[int, str]:
    match = CASE_ID_RE.fullmatch(case_id)
    return (int(match.group(1)) if match else 10**9, case_id)


class InputFileRecord(StrictRecord):
    relative_path: str = Field(min_length=1)
    sha256: str
    size_bytes: int = Field(ge=0)

    @field_validator("sha256")
    @classmethod
    def valid_sha(cls, value: str) -> str:
        require_sha256(value)
        return value


class PrepBenchCaseRecord(StrictRecord):
    case_id: str
    table_count: int = Field(ge=0)
    input_files: list[InputFileRecord]
    query_clarified_available: bool
    query_clarified_sha256: str | None = None
    query_original_available: bool
    has_gt_dir: bool
    has_reference_solution: bool
    has_amb_kb: bool
    source_link: str | None = None
    source_year: int | None = None
    inspection_status: Literal["INSPECCIONADO_OK", "CON_LIMITACIONES", "EXCLUIDO"]
    technical_limitations: list[str] = Field(default_factory=list)

    @field_validator("case_id")
    @classmethod
    def valid_case_id(cls, value: str) -> str:
        if not CASE_ID_RE.fullmatch(value):
            raise ValueError(f"case_id inválido: {value!r}")
        return value

    @field_validator("query_clarified_sha256")
    @classmethod
    def valid_query_sha(cls, value: str | None) -> str | None:
        return require_sha256(value)

    @model_validator(mode="after")
    def consistent_case_record(self) -> "PrepBenchCaseRecord":
        if self.table_count != len(self.input_files):
            raise ValueError(f"{self.case_id}: table_count no coincide con input_files")
        if self.query_clarified_available and not self.query_clarified_sha256:
            raise ValueError(f"{self.case_id}: query_clarified_available requiere sha256")
        if self.inspection_status == "INSPECCIONADO_OK" and (
            not self.query_clarified_available or self.table_count == 0 or not self.has_gt_dir
        ):
            raise ValueError(f"{self.case_id}: INSPECCIONADO_OK requiere query, tablas y GT")
        if self.inspection_status in ("CON_LIMITACIONES", "EXCLUIDO") and not self.technical_limitations:
            raise ValueError(f"{self.case_id}: requiere describir limitaciones técnicas")
        return self


class PrepBenchManifest(StrictRecord):
    benchmark_name: Literal["PrepBench"] = "PrepBench"
    repository_url: str = Field(min_length=1)
    git_branch: Literal["main"] = "main"
    commit_sha: str
    commit_date_iso: str = Field(min_length=1)
    release_version: str = Field(min_length=1)
    release_date: str = Field(min_length=1)
    experimental_mode: Literal["clarified"] = "clarified"
    mode_note: str = Field(min_length=1)
    release_files: dict[str, str]
    counts: dict[str, int]
    licenses: dict[str, object]
    gt_separation: dict[str, object]
    cases: list[PrepBenchCaseRecord] = Field(min_length=1)
    preliminary_candidate_queue: list[str]
    scientific_eligibility_declared: Literal[False] = False
    pilot_tasks_selected: Literal[False] = False

    @field_validator("commit_sha")
    @classmethod
    def valid_commit(cls, value: str) -> str:
        if not GIT_COMMIT_RE.fullmatch(value):
            raise ValueError("commit_sha debe ser hash completo Git (40 o 64 hex)")
        return value

    @field_validator("release_files")
    @classmethod
    def valid_release_hashes(cls, value: dict[str, str]) -> dict[str, str]:
        if not value:
            raise ValueError("release_files no puede estar vacío")
        for rel, digest in value.items():
            if not SHA256_RE.fullmatch(digest):
                raise ValueError(f"hash inválido para release_file {rel}")
        return value

    @model_validator(mode="after")
    def validate_manifest_consistency(self) -> "PrepBenchManifest":
        ids = [c.case_id for c in self.cases]
        if len(ids) != len(set(ids)):
            raise ValueError("case_id duplicado en inventario")
        if self.licenses.get("allow_public_csv_or_gt_redistribution") is not False:
            raise ValueError("no se autoriza redistribución pública de CSV/GT sin verificación")
        ok_ids = [c.case_id for c in self.cases if c.inspection_status == "INSPECCIONADO_OK"]
        if set(self.preliminary_candidate_queue) - set(ok_ids):
            raise ValueError("la cola preliminar contiene casos no inspeccionados OK")
        if self.counts.get("cases") != len(self.cases):
            raise ValueError("counts.cases no coincide con len(cases)")
        total_tables = sum(c.table_count for c in self.cases)
        if self.counts.get("input_tables") != total_tables:
            raise ValueError("counts.input_tables no coincide con la suma real de tablas")
        return self


def build_prepbench_manifest(
    repo_path: Path,
    *,
    commit_sha: str,
    commit_date_iso: str,
    release_version: str = "v0.1.0",
    release_date: str = "2026-07-03",
) -> PrepBenchManifest:
    """Inspecciona un checkout local de PrepBench y construye el manifiesto reproducible."""
    root = Path(repo_path).resolve()
    release_files: dict[str, str] = {}
    for rel in RELEASE_FILES_TO_HASH:
        target = root / rel
        if not target.is_file():
            raise FileNotFoundError(f"falta archivo de release requerido: {rel}")
        release_files[rel] = sha256_file(target)

    links_raw = (root / "data/case_links.txt").read_text(encoding="utf-8").splitlines()
    links = [line.strip().strip('"') for line in links_raw if line.strip()]

    case_dirs = sorted(
        (p for p in (root / "data").glob("case_*") if p.is_dir()),
        key=lambda p: _case_sort_key(p.name),
    )

    records: list[PrepBenchCaseRecord] = []
    for idx, case_dir in enumerate(case_dirs):
        case_id = case_dir.name
        limitations: list[str] = []

        inputs_dir = case_dir / "inputs"
        input_records: list[InputFileRecord] = []
        if inputs_dir.is_dir():
            for file_path in sorted(inputs_dir.rglob("*")):
                if file_path.is_dir():
                    continue
                if file_path.is_symlink():
                    limitations.append(f"symlink_en_inputs:{file_path.name}")
                    continue
                if file_path.is_file():
                    size = file_path.stat().st_size
                    if size == 0:
                        limitations.append(f"archivo_input_vacio:{file_path.name}")
                    input_records.append(
                        InputFileRecord(
                            relative_path=file_path.relative_to(inputs_dir).as_posix(),
                            sha256=sha256_file(file_path),
                            size_bytes=size,
                        )
                    )
        else:
            limitations.append("sin_directorio_inputs")

        if not input_records:
            limitations.append("sin_tablas_de_entrada")

        qf = case_dir / "query_full.md"
        q_orig = case_dir / "query.md"
        qf_ok = qf.is_file() and qf.stat().st_size > 0
        qf_sha = sha256_file(qf) if qf_ok else None
        if not qf_ok:
            limitations.append("sin_query_full_clarified")

        gt_dir = root / "src/evaluate/gt" / case_id
        sol_dir = root / "reference/solutions" / case_id
        has_gt = gt_dir.is_dir()
        has_sol = sol_dir.is_dir()
        has_amb = (case_dir / "amb_kb.json").is_file()
        if not has_gt:
            limitations.append("sin_directorio_gt")

        link = links[idx] if idx < len(links) else None
        year_match = YEAR_RE.search(link) if link else None
        source_year = int(year_match.group(1)) if year_match else None

        if limitations:
            status: Literal["INSPECCIONADO_OK", "CON_LIMITACIONES", "EXCLUIDO"] = (
                "EXCLUIDO" if (not qf_ok or not input_records) else "CON_LIMITACIONES"
            )
        else:
            status = "INSPECCIONADO_OK"

        records.append(
            PrepBenchCaseRecord(
                case_id=case_id,
                table_count=len(input_records),
                input_files=input_records,
                query_clarified_available=qf_ok,
                query_clarified_sha256=qf_sha,
                query_original_available=q_orig.is_file() and q_orig.stat().st_size > 0,
                has_gt_dir=has_gt,
                has_reference_solution=has_sol,
                has_amb_kb=has_amb,
                source_link=link,
                source_year=source_year,
                inspection_status=status,
                technical_limitations=limitations,
            )
        )

    queue = [
        c.case_id
        for c in sorted(records, key=lambda r: (r.table_count, _case_sort_key(r.case_id)))
        if c.inspection_status == "INSPECCIONADO_OK"
    ]

    counts = {
        "cases": len(records),
        "input_tables": sum(c.table_count for c in records),
        "gt_cases": sum(1 for c in records if c.has_gt_dir),
        "solution_cases": sum(1 for c in records if c.has_reference_solution),
        "case_links": len(links),
        "inspected_ok": sum(1 for c in records if c.inspection_status == "INSPECCIONADO_OK"),
        "with_limitations": sum(1 for c in records if c.inspection_status == "CON_LIMITACIONES"),
        "excluded": sum(1 for c in records if c.inspection_status == "EXCLUIDO"),
    }

    return PrepBenchManifest(
        repository_url="https://github.com/TsinghuaDatabaseGroup/prepbench",
        commit_sha=commit_sha,
        commit_date_iso=commit_date_iso,
        release_version=release_version,
        release_date=release_date,
        mode_note="clarified es un modo de workspace de PrepBench (usa query_full.md como query.md), no una rama Git.",
        release_files=release_files,
        counts=counts,
        licenses={
            "code_license": "MIT",
            "license_file": "LICENSE",
            "notice_file": "NOTICE.md",
            "dataset_source": "Preppin' Data challenge materials (data/case_links.txt)",
            "redistribution_policy": (
                "Código bajo MIT; los casos y tablas derivan de Preppin' Data y requieren conservar "
                "atribución y verificar términos upstream antes de redistribuir materiales originales."
            ),
            "allow_public_csv_or_gt_redistribution": False,
        },
        gt_separation={
            "spaces": {
                "generador": ["workspace/query.md (desde query_full.md en modo clarified)", "workspace/inputs/*.csv"],
                "sut": ["workspace/inputs/ (solo lectura, archivos regularizados sin symlinks)", "workspace/result/ (salida controlada)"],
                "referencia": ["reference/solutions/", "implementación independiente C0"],
                "adjudicacion": ["src/evaluate/gt/", "data/case_xxx/amb_kb.json", "testigos independientes"],
            },
            "forbidden_in_generator_and_sut": [
                "src/evaluate/gt/",
                "reference/solutions/",
                "amb_kb.json",
                "data/case_xxx/ (directorio padre completo)",
            ],
            "symlink_policy": "MATERIALIZE_REGULAR_FILES_NO_SYMLINKS",
        },
        cases=records,
        preliminary_candidate_queue=queue,
    )


FORBIDDEN_WORKSPACE_SEGMENTS = frozenset(
    {"gt", "reference", "adjudication", "adjudicacion", "referencia", "secrets", ".git"}
)


def write_manifest_file(manifest: PrepBenchManifest, path: Path) -> None:
    """Escribe el manifiesto en UTF-8 sin BOM con saltos de línea LF deterministas."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(manifest.model_dump_json(indent=2) + "\n")


def validate_manifest_file(path: Path) -> PrepBenchManifest:
    """Carga y valida estrictamente un manifiesto PrepBench desde disco."""
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    return PrepBenchManifest.model_validate(raw)


def materialize_clarified_workspace(
    case_dir: Path,
    dest_dir: Path,
    *,
    protected_roots: tuple[Path, ...] = (),
) -> Path:
    """Prepara un workspace `clarified` seguro copiando archivos regulares sin symlinks ni GT/amb_kb."""
    raw_case = Path(case_dir)
    if raw_case.is_symlink():
        raise ValueError(f"case_dir no puede ser symlink: {raw_case}")
    src_case = raw_case.resolve()
    query_full = src_case / "query_full.md"
    inputs_dir = src_case / "inputs"

    if query_full.is_symlink():
        raise ValueError(f"query_full.md no puede ser symlink: {query_full}")
    if not query_full.is_file():
        raise FileNotFoundError(f"falta query_full.md en {src_case}")
    if not query_full.resolve().is_relative_to(src_case):
        raise ValueError(f"query_full.md escapa de {src_case}")

    if inputs_dir.is_symlink():
        raise ValueError(f"inputs/ no puede ser symlink: {inputs_dir}")
    if not inputs_dir.is_dir():
        raise FileNotFoundError(f"falta inputs/ en {src_case}")

    raw_dest = Path(dest_dir)
    if raw_dest.is_symlink():
        raise ValueError(f"dest_dir no puede ser symlink: {raw_dest}")
    dest = raw_dest.resolve()

    if FORBIDDEN_WORKSPACE_SEGMENTS & {part.lower() for part in dest.parts}:
        raise ValueError(f"dest_dir contiene segmento protegido prohibido: {dest}")

    for root in (src_case, *(Path(p).resolve() for p in protected_roots)):
        if dest == root or dest.is_relative_to(root) or root.is_relative_to(dest):
            raise ValueError(f"dest_dir se solapa con ruta fuente o protegida: {root}")

    if dest.exists():
        if not dest.is_dir():
            raise ValueError(f"dest_dir existe y no es un directorio: {dest}")
        if any(dest.iterdir()):
            raise ValueError(f"dest_dir preexistente no está vacío; podría contener archivos ajenos o symlinks: {dest}")

    dest_inputs = dest / "inputs"
    dest_result = dest / "result"
    dest_inputs.mkdir(parents=True, exist_ok=True)
    dest_result.mkdir(parents=True, exist_ok=True)

    shutil.copy2(query_full, dest / "query.md")
    for item in sorted(inputs_dir.rglob("*")):
        if item.is_symlink():
            raise ValueError(f"se prohíbe symlink en inputs del workspace aislado: {item}")
        resolved = item.resolve()
        if not resolved.is_relative_to(inputs_dir.resolve()):
            raise ValueError(f"ruta escapa de inputs/: {item}")
        if item.is_file():
            rel = item.relative_to(inputs_dir)
            target = dest_inputs / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, target)
    return dest
