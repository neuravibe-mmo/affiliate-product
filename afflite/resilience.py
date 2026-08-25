#!/usr/bin/env python3
"""
AffLite Marketplace Resilience, Diagnostics (Doctor) & Auto-Healing Engine
"""
import os
import sys
import json
import time
import sqlite3
import subprocess
import urllib.request
import functools
from datetime import datetime, timezone
from pathlib import Path
from .db import get_default_db_path
from .chrome_profile_bridge import get_bridge_status, resolve_profile_directory, _load_config as _load_bridge_config

DEFAULT_DB_PATH = get_default_db_path()
VIDEOFACTORY_DIR = os.environ.get("VIDEOFACTORY_DIR", "/Volumes/Agency/VideoFactory")

# --- 1. STRUCTURED EXCEPTION CLASSES ---
class MarketplaceError(Exception):
    def __init__(self, message: str, error_code: str = "MARKETPLACE_ERROR", suggestion: str = ""):
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.suggestion = suggestion or "Please run 'afflite doctor' or 'afflite repair' to diagnose and fix issues."

    def to_dict(self):
        return {
            "status": "error",
            "error_code": self.error_code,
            "message": self.message,
            "suggestion": self.suggestion,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }

class DatabaseError(MarketplaceError):
    def __init__(self, message: str, suggestion: str = "Check database file permissions or run 'afflite repair'"):
        super().__init__(message, error_code="DATABASE_ERROR", suggestion=suggestion)

class BrowserExtractionError(MarketplaceError):
    def __init__(self, message: str, suggestion: str = "Ensure Google Chrome is running and Accessibility permissions are granted in macOS Settings."):
        super().__init__(message, error_code="BROWSER_EXTRACTION_ERROR", suggestion=suggestion)

class VideoFactoryBridgeError(MarketplaceError):
    def __init__(self, message: str, suggestion: str = "Ensure /Volumes/Agency/VideoFactory exists and is writable."):
        super().__init__(message, error_code="VIDEOFACTORY_BRIDGE_ERROR", suggestion=suggestion)

class NetworkTimeoutError(MarketplaceError):
    def __init__(self, message: str, suggestion: str = "Check your internet connection or proxy settings."):
        super().__init__(message, error_code="NETWORK_TIMEOUT_ERROR", suggestion=suggestion)

# --- 2. RETRY WITH EXPONENTIAL BACKOFF ---
def retry_with_backoff(max_retries: int = 3, initial_delay: float = 1.0, backoff_factor: float = 2.0):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            delay = initial_delay
            last_err = None
            for attempt in range(1, max_retries + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_err = e
                    if attempt == max_retries:
                        break
                    time.sleep(delay)
                    delay *= backoff_factor
            if isinstance(last_err, MarketplaceError):
                raise last_err
            raise MarketplaceError(f"Operation failed after {max_retries} attempts: {last_err}")
        return wrapper
    return decorator

# --- 3. SAFE DATABASE RE-CONNECTOR ---
def get_safe_connection(db_path: str = DEFAULT_DB_PATH, timeout: float = 10.0):
    os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
    conn = sqlite3.connect(db_path, timeout=timeout)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout = 5000;")
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;")
    return conn

# --- 4. MARKETPLACE DOCTOR DIAGNOSTIC SUITE ---
def run_marketplace_doctor(db_path: str = DEFAULT_DB_PATH, vf_dir: str = VIDEOFACTORY_DIR) -> dict:
    checks = []
    has_error = False
    has_warning = False

    # Check 1: Native E-Commerce Database Health (products.db)
    db_status = {"name": "Native Database Integrity & WAL (products.db)", "status": "PASS", "details": "", "latency_ms": 0}
    t0 = time.time()
    try:
        if not os.path.exists(db_path):
            db_status["status"] = "WARN"
            db_status["details"] = f"Native database file not found at {db_path}. Will be initialized on first run."
            has_warning = True
        else:
            conn = get_safe_connection(db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tables = [r[0] for r in cursor.fetchall() if not r[0].startswith("sqlite_")]
            cursor.execute("SELECT COUNT(*) FROM products;")
            p_count = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM product_reviews;")
            r_count = cursor.fetchone()[0]
            conn.close()
            db_status["details"] = f"Healthy & Clean ({len(tables)} tables, {p_count} native products, {r_count} seed reviews). WAL active."
    except Exception as e:
        db_status["status"] = "FAIL"
        db_status["details"] = f"Native database error: {e}"
        has_error = True
    db_status["latency_ms"] = round((time.time() - t0) * 1000, 1)
    checks.append(db_status)

    # Check 1b: FastMoss Dedicated Intelligence Databases Health
    fm_status = {"name": "FastMoss Intelligence Databases (fastmoss_*.db)", "status": "PASS", "details": "", "latency_ms": 0}
    t0 = time.time()
    try:
        fm_db_path = os.path.join(os.path.dirname(db_path), "fastmoss_products.db")
        if os.path.exists(fm_db_path):
            conn = get_safe_connection(fm_db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM fastmoss_products;")
            fm_p_cnt = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM fastmoss_hotlist_snapshots;")
            fm_h_cnt = cursor.fetchone()[0]
            conn.close()
            fm_status["details"] = f"Ready ({fm_p_cnt} FastMoss products, {fm_h_cnt} hotlist snapshots). WAL active."
        else:
            fm_status["status"] = "INFO"
            fm_status["details"] = "FastMoss dedicated database not initialized or absent (Optional module)."
    except Exception as e:
        fm_status["status"] = "WARN"
        fm_status["details"] = f"FastMoss database warning: {e}"
        has_warning = True
    fm_status["latency_ms"] = round((time.time() - t0) * 1000, 1)
    checks.append(fm_status)

    # Check 2: VideoFactory Engine & Projects
    vf_status = {"name": "VideoFactory Engine (AIEV)", "status": "PASS", "details": "", "latency_ms": 0}
    t0 = time.time()
    try:
        vf_proj_dir = os.path.join(vf_dir, "video-projects")
        if not os.path.exists(vf_proj_dir):
            vf_status["status"] = "WARN"
            vf_status["details"] = f"Video projects folder '{vf_proj_dir}' does not exist yet."
            has_warning = True
        else:
            projs = [d for d in os.listdir(vf_proj_dir) if os.path.isdir(os.path.join(vf_proj_dir, d))]
            vf_status["details"] = f"Ready ({len(projs)} video projects detected). Dashboard: http://video.localhost:8989"
    except Exception as e:
        vf_status["status"] = "FAIL"
        vf_status["details"] = f"VideoFactory error: {e}"
        has_error = True
    vf_status["latency_ms"] = round((time.time() - t0) * 1000, 1)
    checks.append(vf_status)

    # Check 3: Chrome Browser & AppleScript Permissions
    chrome_status = {"name": "Chrome Automation & UI Stream", "status": "PASS", "details": "", "latency_ms": 0}
    t0 = time.time()
    try:
        p = subprocess.run(
            ["osascript", "-e", 'tell application "Google Chrome" to return (count of windows)'],
            capture_output=True, text=True, timeout=3.0
        )
        if p.returncode == 0:
            win_count = p.stdout.strip()
            chrome_status["details"] = f"Active ({win_count} windows open in Google Chrome). AppleScript granted."
        else:
            chrome_status["status"] = "WARN"
            chrome_status["details"] = "Google Chrome is not running or AppleScript permission not granted."
            has_warning = True
    except Exception as e:
        chrome_status["status"] = "WARN"
        chrome_status["details"] = f"Browser probe warning: {e}"
        has_warning = True
    chrome_status["latency_ms"] = round((time.time() - t0) * 1000, 1)
    checks.append(chrome_status)

    # Check 4: Multi-Agent MCP Registries
    mcp_status = {"name": "Multi-Agent MCP Registries", "status": "PASS", "details": "", "latency_ms": 0}
    t0 = time.time()
    registered_platforms = []
    config_paths = [
        ("Antigravity", os.path.expanduser("~/.gemini/config/mcp_config.json")),
        ("Claude Desktop", os.path.expanduser("~/Library/Application Support/Claude/claude_desktop_config.json")),
        ("Claude Code", os.path.expanduser("~/.claude/mcp.json")),
        ("OpenAI Codex", os.path.expanduser("~/.codex/mcp.json")),
        ("Cursor", os.path.expanduser("~/.cursor/mcp.json"))
    ]
    for plat_name, c_path in config_paths:
        if os.path.exists(c_path):
            try:
                with open(c_path, "r", encoding="utf-8") as f:
                    c_data = json.load(f)
                    if "affiliate-marketplace" in c_data.get("mcpServers", {}):
                        registered_platforms.append(plat_name)
            except Exception:
                pass
    if len(registered_platforms) >= 3:
        mcp_status["details"] = f"Active in {len(registered_platforms)} clients: {', '.join(registered_platforms)}"
    else:
        mcp_status["status"] = "WARN"
        mcp_status["details"] = f"Registered in {len(registered_platforms)} clients. Run 'afflite repair' to sync all."
        has_warning = True
    mcp_status["latency_ms"] = round((time.time() - t0) * 1000, 1)
    checks.append(mcp_status)

    # Check 5: Chrome Profile Bridge Diagnostics
    bridge_status = {"name": "Chrome Profile Bridge", "status": "PASS", "details": "", "latency_ms": 0}
    t0 = time.time()
    try:
        bridge_cfg = _load_bridge_config()
        default_profile = bridge_cfg.get("default_profile", "Ultra")
        config_file = "chrome_profile_config.json"

        detail_lines = [f"Config: data/{config_file} (default_profile={default_profile})"]

        # Profile resolution
        profile_dir = resolve_profile_directory(default_profile)
        if profile_dir:
            detail_lines.append(f"Profile resolved: {default_profile} → {profile_dir}")
        else:
            bridge_status["status"] = "WARN"
            detail_lines.append(f"Profile not resolved: \"{default_profile}\" not found in Chrome Local State")
            has_warning = True

        # Full bridge status (Chrome running, window, session)
        if profile_dir:
            bs = get_bridge_status(default_profile)
            if bs.get("chrome_running") and bs.get("window_detected"):
                detail_lines.append(f"Chrome running, window_id={bs.get('window_id')}")
                if bs.get("tiktok_login_valid"):
                    detail_lines.append("TikTok login: Active")
                elif bs.get("tiktok_tab_detected"):
                    bridge_status["status"] = "WARN"
                    detail_lines.append("TikTok login: Session expired")
                    has_warning = True
                else:
                    detail_lines.append("TikTok tab: Not open (optional)")
            elif bs.get("chrome_running"):
                bridge_status["status"] = "WARN"
                detail_lines.append(f"Chrome running but profile window \"{default_profile}\" not detected")
                has_warning = True
            else:
                bridge_status["status"] = "WARN"
                detail_lines.append("Chrome not running")
                has_warning = True

        bridge_status["details"] = " | ".join(detail_lines)
    except Exception as e:
        bridge_status["status"] = "WARN"
        bridge_status["details"] = f"Chrome Profile Bridge probe warning: {e}"
        has_warning = True
    bridge_status["latency_ms"] = round((time.time() - t0) * 1000, 1)
    checks.append(bridge_status)

    # Overall Status Evaluation
    if has_error:
        overall = "ERROR"
    elif has_warning:
        overall = "HEALTHY_WITH_WARNINGS"
    else:
        overall = "OPTIMAL_HEALTH"

    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "overall_status": overall,
        "checks_passed": sum(1 for c in checks if c["status"] == "PASS"),
        "total_checks": len(checks),
        "checklist": checks,
        "recommendations": [
            "Everything is operating optimally." if overall == "OPTIMAL_HEALTH" else "Run 'afflite repair' to automatically fix any warnings."
        ]
    }

# --- 5. MARKETPLACE AUTO-REPAIR ENGINE ---
def run_marketplace_repair(db_path: str = DEFAULT_DB_PATH, vf_dir: str = VIDEOFACTORY_DIR) -> dict:
    actions_taken = []

    # 1. Repair / Initialize Database Tables
    try:
        from .db import init_db
        from .fastmoss_products_db import init_fastmoss_products_db
        init_db(db_path)
        init_fastmoss_products_db()
        actions_taken.append("Verified and initialized all Native & FastMoss SQLite database tables.")
    except Exception as e:
        actions_taken.append(f"DB Init Warning: {e}")

    # 2. Repair VideoFactory Directories
    try:
        vf_proj_dir = os.path.join(vf_dir, "video-projects")
        os.makedirs(vf_proj_dir, exist_ok=True)
        actions_taken.append(f"Ensured VideoFactory project directory at {vf_proj_dir}")
    except Exception as e:
        actions_taken.append(f"VideoFactory dir error: {e}")

    # 3. Ensure Global Binary Executables
    bin_paths = [
        os.path.expanduser("~/.local/bin/afflite"),
        os.path.expanduser("~/.local/bin/affiliate-marketplace-mcp")
    ]
    for b in bin_paths:
        if os.path.exists(b):
            os.chmod(b, 0o755)
            actions_taken.append(f"Verified executable permissions (0755) on {os.path.basename(b)}")

    # 4. Sync MCP Configurations
    mcp_entry = {
        "command": "/Users/todyle/.local/bin/affiliate-marketplace-mcp",
        "args": [],
        "env": {"PYTHONPATH": "/Volumes/Agency/Products"}
    }
    configs = [
        os.path.expanduser("~/.gemini/config/mcp_config.json"),
        os.path.expanduser("~/Library/Application Support/Claude/claude_desktop_config.json"),
        os.path.expanduser("~/.claude/mcp.json"),
        os.path.expanduser("~/.codex/mcp.json"),
        os.path.expanduser("~/.cursor/mcp.json")
    ]
    for c in configs:
        try:
            os.makedirs(os.path.dirname(c), exist_ok=True)
            try:
                with open(c, "r", encoding="utf-8") as f:
                    c_data = json.load(f)
            except Exception:
                c_data = {}
            c_data.setdefault("mcpServers", {})["affiliate-marketplace"] = mcp_entry
            with open(c, "w", encoding="utf-8") as f:
                json.dump(c_data, f, indent=2, ensure_ascii=False)
            actions_taken.append(f"Synced MCP configuration to {os.path.basename(c)}")
        except Exception as e:
            actions_taken.append(f"Config sync warning for {c}: {e}")

    return {
        "status": "repaired",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "actions_taken": actions_taken,
        "message": "Marketplace repair routine completed successfully."
    }

if __name__ == "__main__":
    doc = run_marketplace_doctor()
    print("Doctor Report:\n", json.dumps(doc, indent=2, ensure_ascii=False))
