import pytest
from pydantic import ValidationError

from tesis_exp.execution.sandbox import (
    SandboxConfig,
    SandboxSecurityError,
    build_docker_command,
)


def _setup_dirs(tmp_path):
    inputs = tmp_path / "ws" / "inputs"
    output = tmp_path / "ws" / "result"
    inputs.mkdir(parents=True)
    output.mkdir(parents=True)
    sut = tmp_path / "ws" / "sut.py"
    sut.write_text("print('ok')\n", encoding="utf-8")
    return inputs, output, sut


def test_sandbox_config_rejects_root_and_relaxed_flags():
    with pytest.raises(ValidationError, match="root"):
        SandboxConfig(user="0:0")
    with pytest.raises(ValidationError, match="root"):
        SandboxConfig(user="1000:0")
    with pytest.raises(ValidationError):
        SandboxConfig(network="bridge")  # type: ignore[arg-type]
    with pytest.raises(ValidationError):
        SandboxConfig(read_only_root=False)  # type: ignore[arg-type]


def test_build_docker_command_enforces_hardened_flags(tmp_path):
    inputs, output, sut = _setup_dirs(tmp_path)
    cfg = SandboxConfig()
    cmd = build_docker_command(
        config=cfg,
        inputs_dir=inputs,
        output_dir=output,
        sut_script=sut,
        container_name="c-test",
    )
    joined = " ".join(cmd)
    assert "--network none" in joined
    assert "--read-only" in joined
    assert "--cap-drop ALL" in joined
    assert "--security-opt no-new-privileges" in joined
    assert f"--user {cfg.user}" in joined
    assert not cfg.user.startswith("0:")
    assert f"{inputs.resolve()}:/work/inputs:ro" in cmd
    assert f"{output.resolve()}:/work/result:rw" in cmd


def test_build_docker_command_rejects_forbidden_segments_and_files(tmp_path):
    inputs, output, sut = _setup_dirs(tmp_path)
    bad_gt = tmp_path / "gt" / "inputs"
    bad_gt.mkdir(parents=True)
    with pytest.raises(SandboxSecurityError, match="segmento prohibido"):
        build_docker_command(
            config=SandboxConfig(),
            inputs_dir=bad_gt,
            output_dir=output,
            sut_script=sut,
            container_name="c-bad",
        )

    (inputs / "amb_kb.json").write_text("{}", encoding="utf-8")
    with pytest.raises(SandboxSecurityError, match="archivo prohibido"):
        build_docker_command(
            config=SandboxConfig(),
            inputs_dir=inputs,
            output_dir=output,
            sut_script=sut,
            container_name="c-bad2",
        )


def test_build_docker_command_rejects_protected_overlap_and_forbidden_env(tmp_path):
    inputs, output, sut = _setup_dirs(tmp_path)
    protected = tmp_path / "protected_ref"
    protected.mkdir()
    with pytest.raises(SandboxSecurityError, match="solapa"):
        build_docker_command(
            config=SandboxConfig(),
            inputs_dir=inputs,
            output_dir=output,
            sut_script=sut,
            container_name="c-overlap",
            protected_dirs=(inputs.parent,),
        )

    with pytest.raises(SandboxSecurityError, match="variable de entorno prohibida"):
        build_docker_command(
            config=SandboxConfig(),
            inputs_dir=inputs,
            output_dir=output,
            sut_script=sut,
            container_name="c-env",
            extra_env={"GEMINI_API_KEY": "fake"},
        )


def test_build_docker_command_rejects_symlink_in_inputs(tmp_path):
    inputs, output, sut = _setup_dirs(tmp_path)
    secret = tmp_path / "secret.txt"
    secret.write_text("top-secret", encoding="utf-8")
    link = inputs / "leak.csv"
    try:
        link.symlink_to(secret)
    except OSError:
        pytest.skip("El entorno actual no permite crear symlinks sin privilegios")
    with pytest.raises(SandboxSecurityError, match="symlink"):
        build_docker_command(
            config=SandboxConfig(),
            inputs_dir=inputs,
            output_dir=output,
            sut_script=sut,
            container_name="c-sym",
        )
