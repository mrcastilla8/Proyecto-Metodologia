"""Esquema versionado y validación pre-SUT de contratos funcionales (WP-01-T02)."""
from __future__ import annotations

from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from tesis_exp.contracts.models import (
    GIT_COMMIT_RE,
    ReviewState,
    TaskSpec as BaseTaskSpec,
    require_sha256,
)


class TaskSpecValidationError(ValueError):
    """Error de validación estructural o de esquema previo a la ejecución del SUT."""


class ColumnDType(StrEnum):
    INT = "int"
    FLOAT = "float"
    STR = "str"
    BOOL = "bool"
    DATE = "date"
    DATETIME = "datetime"


class ColumnSpec(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    name: str = Field(min_length=1)
    dtype: ColumnDType
    nullable: bool = False
    date_format: str | None = None
    float_atol: float | None = Field(default=None, ge=0.0)
    float_rtol: float | None = Field(default=None, ge=0.0)

    @model_validator(mode="after")
    def validate_column_consistency(self) -> "ColumnSpec":
        if self.dtype in (ColumnDType.DATE, ColumnDType.DATETIME) and self.date_format is not None:
            if not self.date_format.strip():
                raise ValueError(f"columna {self.name!r}: date_format no puede ser vacío")
        if self.dtype not in (ColumnDType.FLOAT, ColumnDType.INT) and (
            self.float_atol is not None or self.float_rtol is not None
        ):
            raise ValueError(f"columna {self.name!r}: tolerancias float solo aplican a columnas numéricas")
        return self


class InputTableSpec(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    filename: str = Field(min_length=1)
    sha256: str | None = None
    columns: list[ColumnSpec] = Field(min_length=1)
    min_rows: int = Field(default=0, ge=0)

    @field_validator("sha256")
    @classmethod
    def valid_optional_sha256(cls, value: str | None) -> str | None:
        return require_sha256(value)

    @model_validator(mode="after")
    def unique_columns(self) -> "InputTableSpec":
        names = [col.name for col in self.columns]
        if len(names) != len(set(names)):
            raise ValueError(f"entrada {self.filename!r} contiene columnas duplicadas")
        return self


class EquivalencePolicy(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    order_sensitive: bool = False
    order_by: list[str] = Field(default_factory=list)
    preserve_duplicates: bool = True
    allow_extra_columns: bool = False
    check_column_order: bool = True
    check_index: bool = False
    null_equivalence: Literal["NA_EQUIVALENT", "STRICT_TYPED"] = "NA_EQUIVALENT"
    default_float_atol: float = Field(default=0.0, ge=0.0)
    default_float_rtol: float = Field(default=0.0, ge=0.0)
    column_tolerances: dict[str, float] = Field(default_factory=dict)

    @model_validator(mode="after")
    def validate_policy(self) -> "EquivalencePolicy":
        if self.order_sensitive and not self.order_by and not self.check_index:
            raise ValueError("equivalencia sensible al orden requiere order_by o check_index=True")
        for col, tol in self.column_tolerances.items():
            if tol < 0.0:
                raise ValueError(f"tolerancia negativa para columna {col!r}")
        return self


class FunctionalTaskSpec(BaseModel):
    """Contrato funcional tipado y versionado para validación previa a cualquier SUT."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: Literal["2.0"] = "2.0"
    contract_version: str = Field(default="1.0.0", min_length=1)
    task_id: str = Field(min_length=1)
    benchmark_name: Literal["PrepBench"] = "PrepBench"
    benchmark_version: str = Field(default="v0.1.0", min_length=1)
    benchmark_commit: str
    benchmark_manifest_sha256: str
    query_source_sha256: str
    inputs: list[InputTableSpec] = Field(min_length=1)
    output_columns: list[ColumnSpec] = Field(min_length=1)
    equivalence: EquivalencePolicy
    domain: str = Field(min_length=1)
    invariants: list[str] = Field(default_factory=list)
    edge_cases: list[str] = Field(default_factory=list)
    ambiguities: list[str] = Field(default_factory=list)
    human_review: ReviewState = ReviewState.PENDIENTE

    @field_validator("benchmark_commit")
    @classmethod
    def valid_git_commit(cls, value: str) -> str:
        if not GIT_COMMIT_RE.fullmatch(value):
            raise ValueError("se requiere hash completo de commit Git (40 o 64 hex)")
        return value

    @field_validator("benchmark_manifest_sha256", "query_source_sha256")
    @classmethod
    def valid_sha256(cls, value: str) -> str:
        require_sha256(value)
        return value

    @model_validator(mode="after")
    def validate_cross_fields(self) -> "FunctionalTaskSpec":
        input_names = [tbl.filename for tbl in self.inputs]
        if len(input_names) != len(set(input_names)):
            raise ValueError("archivos de entrada duplicados en TaskSpec")

        out_names = [col.name for col in self.output_columns]
        if len(out_names) != len(set(out_names)):
            raise ValueError("columnas de salida duplicadas en TaskSpec")

        out_set = set(out_names)
        missing_order_cols = set(self.equivalence.order_by) - out_set
        if missing_order_cols:
            raise ValueError(f"order_by referencia columnas inexistentes en salida: {sorted(missing_order_cols)}")

        missing_tol_cols = set(self.equivalence.column_tolerances) - out_set
        if missing_tol_cols:
            raise ValueError(f"column_tolerances referencia columnas inexistentes: {sorted(missing_tol_cols)}")

        return self

    def validate_inputs_before_sut(self, available_tables: dict[str, list[str]]) -> None:
        """Valida que las tablas de entrada disponibles cumplan el esquema antes de ejecutar un SUT."""
        for spec in self.inputs:
            if spec.filename not in available_tables:
                raise TaskSpecValidationError(
                    f"{self.task_id}: falta archivo de entrada requerido {spec.filename!r}"
                )
            actual_cols = set(available_tables[spec.filename])
            required_cols = {col.name for col in spec.columns}
            missing = required_cols - actual_cols
            if missing:
                raise TaskSpecValidationError(
                    f"{self.task_id}/{spec.filename}: faltan columnas requeridas {sorted(missing)}"
                )

    def to_base_task_spec(self) -> BaseTaskSpec:
        """Convierte a contrato base v1.0 de PRE-05 manteniendo trazabilidad."""
        return BaseTaskSpec(
            task_id=self.task_id,
            benchmark_commit=self.benchmark_commit,
            benchmark_manifest_sha256=self.benchmark_manifest_sha256,
            query_source_sha256=self.query_source_sha256,
            inputs=[tbl.filename for tbl in self.inputs],
            output_policy={
                "columns": [col.name for col in self.output_columns],
                "order_sensitive": self.equivalence.order_sensitive,
                "preserve_duplicates": self.equivalence.preserve_duplicates,
                "allow_extra_columns": self.equivalence.allow_extra_columns,
            },
            domain=self.domain,
            human_review=self.human_review,
        )
