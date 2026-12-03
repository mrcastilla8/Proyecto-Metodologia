"""Pruebas unitarias con mocks para WP-02-T05 (GeminiClient) y WP-02-T06 (SUTRegistry)."""
from __future__ import annotations

from datetime import datetime, timezone
import json

import pytest

from tesis_exp.generation.gemini_client import (
    GeminiClient,
    GeminiErrorState,
    LiveInferenceNotAuthorizedError,
    TransportResponse,
    build_endpoint_url,
)
from tesis_exp.sut.registry import SUTRegistrationError, register_and_freeze_sut


def test_gemini_client_blocks_live_calls_by_default():
    client = GeminiClient()
    assert "aiplatform.googleapis.com" in build_endpoint_url(client.params)
    assert client.params.model == "gemini-3.8-flash"

    planned = client.plan_generation(generation_id="g0", task_id="case_001", prompt="Genera script")
    assert planned.status == "PLANIFICADO"
    assert planned.api_invocation_made is False

    with pytest.raises(LiveInferenceNotAuthorizedError):
        client.generate(generation_id="g1", task_id="case_001", prompt="Genera script")

    # Incluso con allow_live_calls=True, el transporte live está deshabilitado hasta WP-07-T03
    live_stub = GeminiClient(allow_live_calls=True)
    with pytest.raises(LiveInferenceNotAuthorizedError, match="WP-07-T03"):
        live_stub.generate(generation_id="g2", task_id="case_001", prompt="Genera script")


def test_gemini_client_mock_success_and_error_states_without_secret_leak():
    def ok_transport(url: str, payload: dict, token: str) -> TransportResponse:
        assert "gemini-3.8-flash:generateContent" in url
        assert payload["generationConfig"]["thinkingConfig"]["thinkingLevel"] == "LOW"
        body = {
            "modelVersion": "gemini-3.8-flash",
            "candidates": [{"finishReason": "STOP", "content": {"parts": [{"text": "print('ok')"}]}}],
            "usageMetadata": {"promptTokenCount": 10, "candidatesTokenCount": 5, "totalTokenCount": 15},
        }
        return TransportResponse(http_status=200, body_text=json.dumps(body))

    client = GeminiClient(transport=ok_transport, token_provider=lambda: "SECRET_OAUTH_TOKEN_XYZ")
    res = client.generate(generation_id="g_ok", task_id="case_001", prompt="Hola")
    assert res.is_mock_or_fixture is True
    assert res.record.api_invocation_made is False
    assert res.error_state == GeminiErrorState.NONE
    assert res.record.status == "EXITO"
    assert res.record.model_resolved == "gemini-3.8-flash"
    assert res.usage is not None and res.usage.total_token_count == 15

    # 2. Excepción del transporte (no filtra el token secreto y api_invocation_made=False)
    def crash_transport(url: str, payload: dict, token: str) -> TransportResponse:
        raise RuntimeError(f"fallo con Bearer {token}")

    err_client = GeminiClient(transport=crash_transport, token_provider=lambda: "SECRET_OAUTH_TOKEN_XYZ")
    err_res = err_client.generate(generation_id="g_err", task_id="case_001", prompt="Hola")
    assert err_res.is_mock_or_fixture is True
    assert err_res.error_state == GeminiErrorState.ERROR_TRANSPORTE
    assert err_res.record.status == "PLANIFICADO"
    assert err_res.record.api_invocation_made is False
    assert "SECRET_OAUTH_TOKEN_XYZ" not in (err_res.error_detail or "")

    # 3. Error HTTP 417
    http_err_client = GeminiClient(transport=lambda u, p, t: TransportResponse(http_status=417, body_text=""))
    http_res = http_err_client.generate(generation_id="g_417", task_id="case_001", prompt="Hola")
    assert http_res.is_mock_or_fixture is True
    assert http_res.error_state == GeminiErrorState.ERROR_HTTP
    assert http_res.http_status == 417
    assert http_res.record.status == "PLANIFICADO"
    assert http_res.record.api_invocation_made is False

    # 4. Respuesta JSON inválida / sin modelVersion
    bad_json_client = GeminiClient(
        transport=lambda u, p, t: TransportResponse(
            http_status=200,
            body_text=json.dumps({"candidates": [{"content": {"parts": [{"text": "x"}]}}]}),
        )
    )
    bad_res = bad_json_client.generate(generation_id="g_bad", task_id="case_001", prompt="Hola")
    assert bad_res.is_mock_or_fixture is True
    assert bad_res.error_state == GeminiErrorState.ERROR_RESPUESTA_INVALIDA
    assert bad_res.record.status == "PLANIFICADO"
    assert bad_res.record.api_invocation_made is False

    # 5. Fallo de autenticación simulado
    def failing_token() -> str:
        raise RuntimeError("gcloud sin sesión activa")

    auth_err_client = GeminiClient(
        transport=ok_transport,
        token_provider=failing_token,
    )
    auth_res = auth_err_client.generate(generation_id="g_auth", task_id="case_001", prompt="Hola")
    assert auth_res.is_mock_or_fixture is True
    assert auth_res.error_state == GeminiErrorState.ERROR_AUTH
    assert auth_res.record.status == "PLANIFICADO"
    assert auth_res.record.api_invocation_made is False


def test_sut_registry_accepts_io_adaptation_and_rejects_algorithm_change():
    now = datetime.now(timezone.utc)
    orig = "def run(df):\n    return df.groupby('A').sum()\n"
    adapted_ok = "def run(df):\n    # IO adapter\n    return df.groupby('A').sum()\n"

    frozen = register_and_freeze_sut(
        sut_id="sut_ctrl_01",
        task_id="case_001",
        provenance="C0",
        frozen_version="1.0.0",
        original_code=orig,
        adapted_code=adapted_ok,
        equivalence_verified=True,
        algorithm_untouched=True,
        frozen_at_utc=now,
    )
    assert frozen.freeze_status == "CONGELADO"
    manifest = frozen.to_sut_manifest()
    assert manifest.source_sha256 == frozen.original_sha256

    rejected_algo = register_and_freeze_sut(
        sut_id="sut_ctrl_02",
        task_id="case_001",
        provenance="C1",
        frozen_version="1.0.0",
        original_code=orig,
        adapted_code="def run(df):\n    return df.groupby('A').mean()\n",
        equivalence_verified=False,
        algorithm_untouched=False,
        frozen_at_utc=now,
    )
    assert rejected_algo.freeze_status == "RECHAZADO"
    assert len(rejected_algo.rejection_reasons) == 2
    with pytest.raises(SUTRegistrationError):
        rejected_algo.to_sut_manifest()
