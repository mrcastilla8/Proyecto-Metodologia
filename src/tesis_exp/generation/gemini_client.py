"""Cliente Gemini desacoplado y verificable para Agent Platform (WP-02-T05).

Reutiliza el contexto verificado en PRE-04:
- Plataforma: Gemini Enterprise Agent Platform (`aiplatform.googleapis.com`)
- Modelo fijado: `gemini-3.8-flash` (ubicación `global`)
- Autenticación prevista: OAuth vía Google Cloud CLI (`stdin` / sin exponer tokens)
- Política por defecto: `allow_live_calls=False` para impedir inferencias no autorizadas.
"""
from __future__ import annotations

from datetime import datetime, timezone
from enum import StrEnum
import hashlib
import json
import subprocess
from typing import Any, Callable, Literal

from pydantic import BaseModel, ConfigDict, Field

from tesis_exp.contracts.models import GenerationRecord

DEFAULT_PROJECT_ID = "gen-lang-client-0412898182"
DEFAULT_LOCATION = "global"
DEFAULT_MODEL_ID = "gemini-3.8-flash"
PLATFORM_HOST = "aiplatform.googleapis.com"


class LiveInferenceNotAuthorizedError(RuntimeError):
    """Bloqueo de seguridad cuando se intenta una llamada real sin autorización explícita."""


class GeminiErrorState(StrEnum):
    NONE = "NONE"
    ERROR_AUTH = "ERROR_AUTH"
    ERROR_TRANSPORTE = "ERROR_TRANSPORTE"
    ERROR_HTTP = "ERROR_HTTP"
    ERROR_RESPUESTA_INVALIDA = "ERROR_RESPUESTA_INVALIDA"
    ERROR_POLITICA_SIN_AUTORIZACION = "ERROR_POLITICA_SIN_AUTORIZACION"


class GeminiGenerationParams(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: str = "1.0"
    parameter_version: str = "1.0.0"
    project_id: str = DEFAULT_PROJECT_ID
    location: str = DEFAULT_LOCATION
    model: Literal["gemini-3.8-flash"] = DEFAULT_MODEL_ID
    thinking_level: Literal["LOW", "MEDIUM", "HIGH"] = "LOW"
    max_output_tokens: int = Field(default=2048, ge=1, le=8192)
    temperature: float = Field(default=0.0, ge=0.0, le=2.0)


class RetryPolicy(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    max_attempts: int = Field(default=1, ge=1, le=3)
    allow_selective_retries: Literal[False] = False


class TokenUsageMetadata(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    prompt_token_count: int = Field(ge=0)
    candidates_token_count: int = Field(ge=0)
    total_token_count: int = Field(ge=0)


class TransportResponse(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    http_status: int
    body_text: str


class GeminiClientOutput(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: str = "1.0"
    record: GenerationRecord
    is_mock_or_fixture: bool = True
    error_state: GeminiErrorState = GeminiErrorState.NONE
    generated_text: str | None = None
    finish_reason: str | None = None
    usage: TokenUsageMetadata | None = None
    http_status: int | None = None
    error_detail: str | None = None


TransportCallable = Callable[[str, dict[str, Any], str], TransportResponse]
TokenProviderCallable = Callable[[], str]


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def build_endpoint_url(params: GeminiGenerationParams) -> str:
    return (
        f"https://{PLATFORM_HOST}/v1/projects/{params.project_id}"
        f"/locations/{params.location}/publishers/google/models/{params.model}:generateContent"
    )


def build_generate_content_request(prompt: str, params: GeminiGenerationParams) -> dict[str, Any]:
    if not prompt.strip():
        raise ValueError("el prompt no puede estar vacío")
    return {
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": params.temperature,
            "maxOutputTokens": params.max_output_tokens,
            "thinkingConfig": {"thinkingLevel": params.thinking_level},
        },
    }


def redact_secrets(message: str, token: str | None = None) -> str:
    """Elimina cualquier rastro de tokens Bearer antes de registrar mensajes o errores."""
    cleaned = message
    if token:
        cleaned = cleaned.replace(token, "[REDACTED_TOKEN]")
    if "Bearer " in cleaned:
        parts = cleaned.split("Bearer ")
        cleaned = parts[0] + "Bearer [REDACTED]"
    return cleaned


def gcloud_access_token_provider() -> str:
    """Obtiene token OAuth efímero desde Google Cloud CLI sin persistirlo en disco."""
    proc = subprocess.run(
        ["gcloud", "auth", "print-access-token"],
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )
    if proc.returncode != 0 or not proc.stdout.strip():
        raise RuntimeError("no se pudo obtener token OAuth desde gcloud")
    return proc.stdout.strip()


def curl_stdin_transport(url: str, payload: dict[str, Any], token: str) -> TransportResponse:
    """Stub de transporte live: deshabilitado en WP-02-T05.

    WP-07 (WP-07-T03) deberá implementar y habilitar el transporte real mediante
    curl.exe -K - (UTF-8 sin BOM, Expect suprimido, sin redirecciones) bajo proceso
    autorizado y verificación previa de cuotas/Spend Cap.
    """
    _ = (url, payload, token)
    raise LiveInferenceNotAuthorizedError(
        "El transporte live está deshabilitado en WP-02-T05; WP-07-T03 debe habilitarlo mediante proceso autorizado"
    )


def parse_generate_content_response(raw_body: str) -> tuple[str, str, str | None, TokenUsageMetadata]:
    """Valida estructura mínima de respuesta Agent Platform y extrae modelVersion y uso."""
    try:
        data = json.loads(raw_body)
    except ValueError as exc:
        raise ValueError(f"JSON inválido en respuesta Gemini: {exc}") from exc

    model_version = data.get("modelVersion")
    if not isinstance(model_version, str) or not model_version.strip():
        raise ValueError("respuesta sin modelVersion identificable")

    candidates = data.get("candidates")
    if not isinstance(candidates, list) or not candidates:
        raise ValueError("respuesta sin candidates")

    first = candidates[0]
    finish_reason = first.get("finishReason")
    parts = first.get("content", {}).get("parts", [])
    texts = [p.get("text", "") for p in parts if isinstance(p, dict) and isinstance(p.get("text"), str)]
    combined_text = "".join(texts)
    if not combined_text:
        raise ValueError("respuesta sin texto generado en candidates[0]")

    usage_raw = data.get("usageMetadata", {})
    usage = TokenUsageMetadata(
        prompt_token_count=int(usage_raw.get("promptTokenCount", 0)),
        candidates_token_count=int(usage_raw.get("candidatesTokenCount", 0)),
        total_token_count=int(usage_raw.get("totalTokenCount", 0)),
    )
    return model_version, combined_text, finish_reason, usage


class GeminiClient:
    """Cliente desacoplado con inyección de transporte y política explícita sin llamadas por defecto."""

    def __init__(
        self,
        *,
        params: GeminiGenerationParams | None = None,
        retry_policy: RetryPolicy | None = None,
        allow_live_calls: bool = False,
        transport: TransportCallable | None = None,
        token_provider: TokenProviderCallable | None = None,
    ) -> None:
        self.params = params or GeminiGenerationParams()
        self.retry_policy = retry_policy or RetryPolicy()
        self.allow_live_calls = allow_live_calls
        self._transport = transport
        self._token_provider = token_provider

    def plan_generation(self, *, generation_id: str, task_id: str, prompt: str, attempt_index: int = 1) -> GenerationRecord:
        """Registra una generación PLANIFICADO sin realizar llamada API."""
        _ = build_generate_content_request(prompt, self.params)
        return GenerationRecord(
            generation_id=generation_id,
            task_id=task_id,
            model_requested=self.params.model,
            model_resolved=None,
            prompt_sha256=sha256_text(prompt),
            response_sha256=None,
            timestamp_utc=datetime.now(timezone.utc),
            attempt_index=attempt_index,
            status="PLANIFICADO",
            api_invocation_made=False,
        )

    def _build_error_output(
        self,
        *,
        generation_id: str,
        task_id: str,
        prompt_sha: str,
        timestamp_utc: datetime,
        attempt_index: int,
        is_mock: bool,
        error_state: GeminiErrorState,
        error_detail: str,
        http_status: int | None = None,
    ) -> GeminiClientOutput:
        # En ejecuciones con transporte mock/fixture nunca se realizó una llamada real a la API:
        # GenerationRecord exige status="PLANIFICADO" cuando api_invocation_made=False.
        record_status: Literal["PLANIFICADO", "ERROR"] = "PLANIFICADO" if is_mock else "ERROR"
        return GeminiClientOutput(
            record=GenerationRecord(
                generation_id=generation_id,
                task_id=task_id,
                model_requested=self.params.model,
                prompt_sha256=prompt_sha,
                timestamp_utc=timestamp_utc,
                attempt_index=attempt_index,
                status=record_status,
                api_invocation_made=not is_mock,
            ),
            is_mock_or_fixture=is_mock,
            error_state=error_state,
            http_status=http_status,
            error_detail=error_detail,
        )

    def generate(
        self,
        *,
        generation_id: str,
        task_id: str,
        prompt: str,
        attempt_index: int = 1,
    ) -> GeminiClientOutput:
        """Ejecuta una invocación usando transporte inyectado (mocks/fixtures) o bloquea si no hay autorización."""
        if attempt_index > self.retry_policy.max_attempts:
            raise ValueError("attempt_index excede max_attempts de RetryPolicy")

        if self._transport is None and not self.allow_live_calls:
            raise LiveInferenceNotAuthorizedError(
                "Llamada real a Gemini bloqueada: allow_live_calls=False (WP-02-T05 no genera C2)"
            )

        url = build_endpoint_url(self.params)
        payload = build_generate_content_request(prompt, self.params)
        prompt_sha = sha256_text(prompt)
        now = datetime.now(timezone.utc)

        is_mock = self._transport is not None
        token = ""
        if self._token_provider is not None:
            try:
                token = self._token_provider()
            except Exception as exc:
                return self._build_error_output(
                    generation_id=generation_id,
                    task_id=task_id,
                    prompt_sha=prompt_sha,
                    timestamp_utc=now,
                    attempt_index=attempt_index,
                    is_mock=is_mock,
                    error_state=GeminiErrorState.ERROR_AUTH,
                    error_detail=redact_secrets(str(exc)),
                )

        transport = self._transport or curl_stdin_transport
        try:
            resp = transport(url, payload, token)
        except LiveInferenceNotAuthorizedError:
            raise
        except Exception as exc:
            return self._build_error_output(
                generation_id=generation_id,
                task_id=task_id,
                prompt_sha=prompt_sha,
                timestamp_utc=now,
                attempt_index=attempt_index,
                is_mock=is_mock,
                error_state=GeminiErrorState.ERROR_TRANSPORTE,
                error_detail=redact_secrets(str(exc), token),
            )

        if resp.http_status != 200:
            return self._build_error_output(
                generation_id=generation_id,
                task_id=task_id,
                prompt_sha=prompt_sha,
                timestamp_utc=now,
                attempt_index=attempt_index,
                is_mock=is_mock,
                error_state=GeminiErrorState.ERROR_HTTP,
                http_status=resp.http_status,
                error_detail=f"HTTP {resp.http_status}",
            )

        try:
            model_resolved, text, finish_reason, usage = parse_generate_content_response(resp.body_text)
        except ValueError as exc:
            return self._build_error_output(
                generation_id=generation_id,
                task_id=task_id,
                prompt_sha=prompt_sha,
                timestamp_utc=now,
                attempt_index=attempt_index,
                is_mock=is_mock,
                error_state=GeminiErrorState.ERROR_RESPUESTA_INVALIDA,
                http_status=resp.http_status,
                error_detail=str(exc),
            )

        record = GenerationRecord(
            generation_id=generation_id,
            task_id=task_id,
            model_requested=self.params.model,
            model_resolved=model_resolved,
            prompt_sha256=prompt_sha,
            response_sha256=sha256_text(text),
            timestamp_utc=now,
            attempt_index=attempt_index,
            status="EXITO",
            api_invocation_made=not is_mock,
        )
        return GeminiClientOutput(
            record=record,
            is_mock_or_fixture=is_mock,
            error_state=GeminiErrorState.NONE,
            generated_text=text,
            finish_reason=finish_reason,
            usage=usage,
            http_status=200,
        )
