import os
import sys
import subprocess
import pytest

from pathlib import Path

PYTHON_EXE = sys.executable
WORKSPACE_ROOT = str(Path(__file__).resolve().parent.parent)


def run_cli_cmd(args, env=None):
    """Helper to run afflite CLI subprocess."""
    cli_env = os.environ.copy()
    cli_env["PYTHONPATH"] = f"{WORKSPACE_ROOT}:{cli_env.get('PYTHONPATH', '')}"
    if env:
        cli_env.update(env)

    cmd = [PYTHON_EXE, "-m", "afflite.cli"] + args
    res = subprocess.run(
        cmd,
        cwd=WORKSPACE_ROOT,
        env=cli_env,
        capture_output=True,
        text=True,
    )
    return res


def test_cli_help():
    """Test affiliate and afflite help menu output."""
    res = run_cli_cmd(["--help"])
    assert res.returncode == 0
    assert "login" in res.stdout
    assert "status" in res.stdout
    assert "doctor" in res.stdout
    assert "win-engine" in res.stdout


def test_cli_login_help():
    """Test login subcommand options."""
    res = run_cli_cmd(["login", "--help"])
    assert res.returncode == 0
    assert "--timeout" in res.stdout
    assert "--no-wait" in res.stdout
    assert "shopee" in res.stdout
    assert "tiktok" in res.stdout
    assert "fastmoss" in res.stdout


def test_cli_status():
    """Test status subcommand output."""
    res = run_cli_cmd(["status"])
    assert res.returncode == 0
    assert "Chrome Profile Bridge Status" in res.stdout
    assert "TikTok Tab" in res.stdout
    assert "FastMoss Tab" in res.stdout
    assert "Shopee Tab" in res.stdout


def test_cli_doctor():
    """Test doctor subcommand output."""
    res = run_cli_cmd(["doctor"])
    assert res.returncode == 0
    assert "MARKETPLACE DOCTOR" in res.stdout
    assert "Overall Health" in res.stdout


def test_cli_binaries():
    """Test that bin/affiliate and bin/afflite wrappers exist and execute."""
    for bin_path in ["bin/affiliate", "bin/afflite"]:
        full_path = os.path.join(WORKSPACE_ROOT, bin_path)
        assert os.path.exists(full_path), f"Missing {bin_path}"
        res = subprocess.run([full_path, "--help"], capture_output=True, text=True)
        assert res.returncode == 0
        assert "login" in res.stdout
