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
from tesis_exp.sut.registry import (
    SUTRegistrationError,
    build_equivalence_evidence,
    register_and_freeze_sut,
    verify_mechanical_io_adaptation,
)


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
    manifest_sha = "1" * 64
    out_sha = "2" * 64

    # 0. Código original sin adaptación -> CONGELADO conforme al contrato vigente
    frozen_orig = register_and_freeze_sut(
        sut_id="sut_orig_01",
        task_id="case_001",
        provenance="C0",
        frozen_version="1.0.0",
        original_code=orig,
        adapted_code=None,
        frozen_at_utc=now,
    )
    assert frozen_orig.freeze_status == "CONGELADO"
    assert frozen_orig.adaptation_kind == "NONE"
    manifest = frozen_orig.to_sut_manifest()
    assert manifest.source_sha256 == frozen_orig.original_sha256

    # P1-01: Pruebas positivas de política AST para cambios legítimos de ruta
    assert verify_mechanical_io_adaptation(
        "def run(pd):\n    return pd.read_csv('orig.csv', ',')\n",
        "def run(pd):\n    return pd.read_csv('sandbox/in.csv', ',')\n",
    )[0] is True
    assert verify_mechanical_io_adaptation(
        "def run(df):\n    df.to_csv(path_or_buf='out.csv', sep=',')\n",
        "def run(df):\n    df.to_csv(path_or_buf='sandbox/out.csv', sep=',')\n",
    )[0] is True
    assert verify_mechanical_io_adaptation(
        "def run():\n    return open('in.csv', 'r')\n",
        "def run():\n    return open('sandbox/in.csv', 'r')\n",
    )[0] is True

    # P1-01: Pruebas negativas — no normalizar modos de apertura ni separadores
    assert verify_mechanical_io_adaptation(
        'f = open("input.csv", "r")\n',
        'f = open("input.csv", "w")\n',
    )[0] is False
    assert verify_mechanical_io_adaptation(
        'df = pd.read_csv("in.csv", ",")\n',
        'df = pd.read_csv("in.csv", ";")\n',
    )[0] is False
    assert verify_mechanical_io_adaptation(
        'df.to_csv("out.csv", ",")\n',
        'df.to_csv("out.csv", ";")\n',
    )[0] is False

    # P1-02: Política de fallo seguro — incluso con AST mecánico y TRUSTED_EXECUTOR coherente,
    # no se autoriza congelamiento mientras no exista verificador real conectado (WP-05-T03)
    orig_io = "def run(pd):\n    df = pd.read_csv('orig.csv')\n    return df.groupby('A').sum()\n"
    adap_io = "def run(pd):\n    df = pd.read_csv('sandbox/in.csv')\n    return df.groupby('A').sum()\n"
    ev_io = build_equivalence_evidence(
        original_code=orig_io,
        adapted_code=adap_io,
        fixture_manifest_sha256=manifest_sha,
        cases_total=2,
        cases_passed=2,
        original_outputs_sha256=out_sha,
        adapted_outputs_sha256=out_sha,
        verifier_kind="TRUSTED_EXECUTOR",
    )
    blocked_io = register_and_freeze_sut(
        sut_id="sut_io_path",
        task_id="case_001",
        provenance="C0",
        frozen_version="1.0.0",
        original_code=orig_io,
        adapted_code=adap_io,
        equivalence_verified=True,
        algorithm_untouched=True,
        equivalence_evidence=ev_io,
        frozen_at_utc=now,
    )
    assert blocked_io.freeze_status == "RECHAZADO"
    assert any("WP-05-T03" in r for r in blocked_io.rejection_reasons)
    with pytest.raises(SUTRegistrationError):
        blocked_io.to_sut_manifest()

    # Evidencia autodeclarada por llamador (CALLER_DECLARED) debe bloquearse
    ev_caller = build_equivalence_evidence(
        original_code=orig,
        adapted_code=adapted_ok,
        fixture_manifest_sha256=manifest_sha,
        cases_total=3,
        cases_passed=3,
        original_outputs_sha256=out_sha,
        adapted_outputs_sha256=out_sha,
    )
    caller_blocked = register_and_freeze_sut(
        sut_id="sut_caller_declared",
        task_id="case_001",
        provenance="C0",
        frozen_version="1.0.0",
        original_code=orig,
        adapted_code=adapted_ok,
        equivalence_verified=True,
        algorithm_untouched=True,
        equivalence_evidence=ev_caller,
        frozen_at_utc=now,
    )
    assert caller_blocked.freeze_status == "RECHAZADO"
    assert any("CALLER_DECLARED" in r for r in caller_blocked.rejection_reasons)

    ev_ok = build_equivalence_evidence(
        original_code=orig,
        adapted_code=adapted_ok,
        fixture_manifest_sha256=manifest_sha,
        cases_total=3,
        cases_passed=3,
        original_outputs_sha256=out_sha,
        adapted_outputs_sha256=out_sha,
        verifier_kind="TRUSTED_EXECUTOR",
    )

    # 1. Prohibida auto-certificación booleana sin evidencia
    no_ev = register_and_freeze_sut(
        sut_id="sut_no_ev",
        task_id="case_001",
        provenance="C0",
        frozen_version="1.0.0",
        original_code=orig,
        adapted_code=adapted_ok,
        equivalence_verified=True,
        algorithm_untouched=True,
        frozen_at_utc=now,
    )
    assert no_ev.freeze_status == "RECHAZADO"
    assert any("falta evidencia verificable" in r for r in no_ev.rejection_reasons)

    # 2. Hash ajeno (evidencia generada para otro código)
    ev_foreign = build_equivalence_evidence(
        original_code="def run(df):\n    return df\n",
        adapted_code=adapted_ok,
        fixture_manifest_sha256=manifest_sha,
        cases_total=3,
        cases_passed=3,
        original_outputs_sha256=out_sha,
        adapted_outputs_sha256=out_sha,
    )
    foreign_res = register_and_freeze_sut(
        sut_id="sut_foreign",
        task_id="case_001",
        provenance="C0",
        frozen_version="1.0.0",
        original_code=orig,
        adapted_code=adapted_ok,
        equivalence_verified=True,
        algorithm_untouched=True,
        equivalence_evidence=ev_foreign,
        frozen_at_utc=now,
    )
    assert foreign_res.freeze_status == "RECHAZADO"
    assert any("ajeno" in r for r in foreign_res.rejection_reasons)

    # 3. Diff falsificado
    fake_diff = register_and_freeze_sut(
        sut_id="sut_fake_diff",
        task_id="case_001",
        provenance="C0",
        frozen_version="1.0.0",
        original_code=orig,
        adapted_code=adapted_ok,
        equivalence_verified=True,
        algorithm_untouched=True,
        equivalence_evidence=ev_ok,
        declared_diff_sha256="f" * 64,
        frozen_at_utc=now,
    )
    assert fake_diff.freeze_status == "RECHAZADO"
    assert any("diff falsificado" in r for r in fake_diff.rejection_reasons)

    # 4. Equivalencia fallida sobre fixtures
    ev_fail = build_equivalence_evidence(
        original_code=orig,
        adapted_code=adapted_ok,
        fixture_manifest_sha256=manifest_sha,
        cases_total=3,
        cases_passed=2,
        original_outputs_sha256=out_sha,
        adapted_outputs_sha256="3" * 64,
    )
    fail_res = register_and_freeze_sut(
        sut_id="sut_fail_eq",
        task_id="case_001",
        provenance="C0",
        frozen_version="1.0.0",
        original_code=orig,
        adapted_code=adapted_ok,
        equivalence_verified=True,
        algorithm_untouched=True,
        equivalence_evidence=ev_fail,
        frozen_at_utc=now,
    )
    assert fail_res.freeze_status == "RECHAZADO"
    assert any("fallida" in r for r in fail_res.rejection_reasons)

    # 5. Cambio algorítmico sum -> mean rechazado incluso con banderas True y evidencia fabricada coherente
    adapted_mean = "def run(df):\n    return df.groupby('A').mean()\n"
    ev_fabricated = build_equivalence_evidence(
        original_code=orig,
        adapted_code=adapted_mean,
        fixture_manifest_sha256=manifest_sha,
        cases_total=3,
        cases_passed=3,
        original_outputs_sha256=out_sha,
        adapted_outputs_sha256=out_sha,
        verifier_kind="TRUSTED_EXECUTOR",
    )
    rejected_algo_spoofed = register_and_freeze_sut(
        sut_id="sut_ctrl_02_spoofed",
        task_id="case_001",
        provenance="C1",
        frozen_version="1.0.0",
        original_code=orig,
        adapted_code=adapted_mean,
        equivalence_verified=True,
        algorithm_untouched=True,
        equivalence_evidence=ev_fabricated,
        frozen_at_utc=now,
    )
    assert rejected_algo_spoofed.freeze_status == "RECHAZADO"
    assert any("AST" in r for r in rejected_algo_spoofed.rejection_reasons)
    with pytest.raises(SUTRegistrationError):
        rejected_algo_spoofed.to_sut_manifest()
