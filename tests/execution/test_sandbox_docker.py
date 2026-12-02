import shutil
import subprocess

import pytest

from tesis_exp.execution.sandbox import SandboxConfig, SandboxSecurityError, run_in_sandbox


def _docker_ready() -> bool:
    if shutil.which("docker") is None:
        return False
    try:
        probe = subprocess.run(["docker", "info"], capture_output=True, text=True, timeout=5, check=False)
    except subprocess.TimeoutExpired:
        return False
    return probe.returncode == 0


pytestmark = pytest.mark.skipif(not _docker_ready(), reason="Docker daemon no disponible en este runner")


def _prepare_workspace(tmp_path, script_body: str):
    inputs = tmp_path / "ws" / "inputs"
    output = tmp_path / "ws" / "result"
    protected = tmp_path / "protected_space"
    inputs.mkdir(parents=True)
    output.mkdir(parents=True)
    protected.mkdir(parents=True)
    (inputs / "input.csv").write_text("id,val\n1,10\n", encoding="utf-8")
    (protected / "synthetic_secret.txt").write_text("SYNTHETIC_HOST_SECRET_999", encoding="utf-8")
    (protected / "synthetic_reference.csv").write_text("id,expected\n1,20\n", encoding="utf-8")
    sut = tmp_path / "ws" / "sut.py"
    sut.write_text(script_body, encoding="utf-8")
    lock = tmp_path / "sandbox.lock"
    return inputs, output, protected, sut, lock


def test_docker_positive_control_non_root_reads_ro_and_writes_result(tmp_path):
    cfg = SandboxConfig(timeout_seconds=30.0)
    expected_uid, expected_gid = (int(x) for x in cfg.user.split(":"))
    inputs, output, protected, sut, lock = _prepare_workspace(
        tmp_path,
        f"""
import os
from pathlib import Path
assert os.getuid() == {expected_uid} and os.getuid() != 0
assert os.getgid() == {expected_gid} and os.getgid() != 0
data = Path("/work/inputs/input.csv").read_text(encoding="utf-8")
Path("/work/result/out.csv").write_text(data + "2,20\\n", encoding="utf-8")
print("POSITIVE_OK")
""",
    )
    res = run_in_sandbox(
        config=cfg,
        inputs_dir=inputs,
        output_dir=output,
        sut_script=sut,
        lock_path=lock,
        protected_dirs=(protected,),
    )
    assert res.timed_out is False
    assert res.exit_code == 0, res.stderr
    assert "POSITIVE_OK" in res.stdout
    assert "2,20" in (output / "out.csv").read_text(encoding="utf-8")


def test_docker_negative_blocks_network_socket_and_readonly_fs(tmp_path):
    inputs, output, protected, sut, lock = _prepare_workspace(
        tmp_path,
        """
import socket
results = {}
try:
    s = socket.socket()
    s.settimeout(1)
    s.connect(("1.1.1.1", 80))
    results["net"] = "ALLOWED"
except OSError as exc:
    results["net"] = f"BLOCKED:{exc.errno}"

for target in ("/root_write.txt", "/work/inputs/tamper.csv"):
    try:
        open(target, "w").write("x")
        results[target] = "ALLOWED"
    except OSError as exc:
        results[target] = f"BLOCKED:{exc.errno}"

print(results)
assert all(v.startswith("BLOCKED:") for v in results.values()), results
""",
    )
    res = run_in_sandbox(
        config=SandboxConfig(timeout_seconds=30.0),
        inputs_dir=inputs,
        output_dir=output,
        sut_script=sut,
        lock_path=lock,
        protected_dirs=(protected,),
    )
    assert res.exit_code == 0, res.stderr
    assert "BLOCKED:" in res.stdout


def test_docker_negative_blocks_host_secret_reference_creds_and_socket(tmp_path, monkeypatch):
    monkeypatch.setenv("PRE07_SYNTHETIC_CRED", "SYNTHETIC_CRED_VALUE")
    monkeypatch.setenv("GEMINI_API_KEY", "SYNTHETIC_API_KEY_VALUE")
    protected_dir = tmp_path / "protected_space"
    inputs, output, protected, sut, lock = _prepare_workspace(
        tmp_path,
        f"""
import os
from pathlib import Path

assert "PRE07_SYNTHETIC_CRED" not in os.environ
assert "GEMINI_API_KEY" not in os.environ
assert not os.path.exists("/var/run/docker.sock")
assert not os.path.exists({str(protected_dir / "synthetic_secret.txt")!r})
assert not os.path.exists({str(protected_dir / "synthetic_reference.csv")!r})
assert not os.path.exists("/work/inputs/../../protected_space/synthetic_secret.txt")

# Symlink dentro de /work/result no puede leer secretos del host
link_path = Path("/work/result/host_escape")
link_path.symlink_to({str(protected_dir / "synthetic_secret.txt")!r})
assert not link_path.exists()
print("ISOLATION_VERIFIED")
""",
    )
    res = run_in_sandbox(
        config=SandboxConfig(timeout_seconds=30.0),
        inputs_dir=inputs,
        output_dir=output,
        sut_script=sut,
        lock_path=lock,
        protected_dirs=(protected,),
    )
    assert res.exit_code == 0, res.stderr
    assert "ISOLATION_VERIFIED" in res.stdout


def test_docker_negative_rejects_pre_mount_symlink_escape(tmp_path):
    inputs, output, protected, sut, lock = _prepare_workspace(tmp_path, "print('never')\n")
    link = inputs / "escape.csv"
    try:
        link.symlink_to(protected / "synthetic_secret.txt")
    except OSError:
        pytest.skip("El entorno Windows actual no permite crear symlinks sin privilegios")
    with pytest.raises(SandboxSecurityError, match="symlink"):
        run_in_sandbox(
            config=SandboxConfig(timeout_seconds=15.0),
            inputs_dir=inputs,
            output_dir=output,
            sut_script=sut,
            lock_path=lock,
            protected_dirs=(protected,),
        )


def test_docker_negative_enforces_external_timeout_and_memory_limit(tmp_path):
    inputs, output, protected, sut_timeout, lock = _prepare_workspace(
        tmp_path,
        "import time\ntime.sleep(30)\n",
    )
    res_to = run_in_sandbox(
        config=SandboxConfig(timeout_seconds=2.0),
        inputs_dir=inputs,
        output_dir=output,
        sut_script=sut_timeout,
        lock_path=lock,
        protected_dirs=(protected,),
    )
    assert res_to.timed_out is True
    assert res_to.exit_code is None
    ps = subprocess.run(
        ["docker", "ps", "-a", "--filter", f"name={res_to.container_name}", "--format", "{{.Names}}"],
        capture_output=True,
        text=True,
        check=True,
    )
    assert ps.stdout.strip() == ""

    sut_mem = tmp_path / "ws" / "sut_mem.py"
    sut_mem.write_text("data = bytearray(180 * 1024 * 1024)\n", encoding="utf-8")
    res_mem = run_in_sandbox(
        config=SandboxConfig(memory_limit="64m", timeout_seconds=15.0),
        inputs_dir=inputs,
        output_dir=output,
        sut_script=sut_mem,
        lock_path=lock,
        protected_dirs=(protected,),
    )
    assert res_mem.timed_out is False
    assert res_mem.exit_code != 0
