import os
import sys
import subprocess
import pytest

PYTHON_EXE = sys.executable
WORKSPACE_ROOT = "/Volumes/Agency/Products"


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


def test_cli_creator_rankings():
    """Test 'afflite creator-rankings' subcommand."""
    res = run_cli_cmd([
        "creator-rankings",
        "--type", "best-selling",
        "--industry", "beauty",
        "--period", "day",
        "--limit", "5",
        "--report-only",
    ])
    assert res.returncode == 0, f"Error: {res.stderr}"
    assert "BẢNG XẾP HẠNG CREATOR" in res.stdout or "CREATOR RANKINGS" in res.stdout
    assert "beautyqueen.vn" in res.stdout or "Trang Skincare" in res.stdout


def test_cli_creator_search():
    """Test 'afflite creator-search' subcommand."""
    res = run_cli_cmd([
        "creator-search",
        "mỹ phẩm",
        "--industry", "beauty",
        "--limit", "5",
        "--report-only",
    ])
    assert res.returncode == 0, f"Error: {res.stderr}"
    assert "KẾT QUẢ TÌM KIẾM TIKTOK CREATOR" in res.stdout or "CREATOR SEARCH" in res.stdout
    assert "beautyqueen.vn" in res.stdout or "Linh Review" in res.stdout


def test_cli_creator_detail():
    """Test 'afflite creator-detail' subcommand with CID and handle."""
    res = run_cli_cmd([
        "creator-detail",
        "cid_vn_cr_001",
        "--report-only",
    ])
    assert res.returncode == 0, f"Error: {res.stderr}"
    assert "HỒ SƠ CHI TIẾT TIKTOK CREATOR" in res.stdout or "CREATOR PROFILE" in res.stdout
    assert "beautyqueen.vn" in res.stdout
    assert "Diamond" in res.stdout

    # Test with @handle
    res_handle = run_cli_cmd([
        "creator-detail",
        "@techzone_vietnam",
        "--report-only",
    ])
    assert res_handle.returncode == 0, f"Error: {res_handle.stderr}"
    assert "techzone_vietnam" in res_handle.stdout


def test_cli_creator_videos():
    """Test 'afflite creator-videos' subcommand."""
    res = run_cli_cmd([
        "creator-videos",
        "cid_vn_cr_001",
        "--limit", "3",
        "--report-only",
    ])
    assert res.returncode == 0, f"Error: {res.stderr}"
    assert "VIDEO GẮN GIỎ HÀNG" in res.stdout or "CREATOR VIDEOS" in res.stdout
    assert "Serum B5" in res.stdout or "Cushion" in res.stdout


def test_cli_creator_doctor():
    """Test 'afflite creator-doctor' subcommand."""
    res = run_cli_cmd(["creator-doctor"])
    assert res.returncode == 0, f"Error: {res.stderr}"
    assert "DOCTOR" in res.stdout
    assert "TIKTOK CREATOR" in res.stdout or "Creator" in res.stdout
    assert "Database" in res.stdout or "Indexed" in res.stdout or "HEALTH" in res.stdout


def test_cli_creator_storyboard():
    """Test 'afflite creator-storyboard' subcommand."""
    res = run_cli_cmd([
        "creator-storyboard",
        "cid_vn_cr_001",
        "--product", "Serum Centella B5 Phục Hồi",
    ])
    assert res.returncode == 0, f"Error: {res.stderr}"
    assert "KỊCH BẢN VIDEO AFFILIATE" in res.stdout or "STORYBOARD" in res.stdout
    assert "beautyqueen.vn" in res.stdout
    assert "CẢNH 1" in res.stdout or "Scene 1" in res.stdout or "Scene" in res.stdout
