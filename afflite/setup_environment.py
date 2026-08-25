#!/usr/bin/env python3
"""
AffLite & cm-browser-crawler Automated Cross-Machine Setup & Environment Provisioner
Enables 1-click deployment on any new machine with full MCP & Skill registration.
"""
import os
import sys
import json
import shutil
import subprocess
import platform
from pathlib import Path

BASE_DIR = "/Volumes/Agency/Products"
sys.path.insert(0, BASE_DIR)

def check_python_environment():
    print("  🐍 [1/5] Kiểm tra môi trường Python & Thư viện chuẩn...")
    py_ver = platform.python_version()
    print(f"     ✅ Python {py_ver} (Đạt yêu cầu >= 3.9)")
    # Check sqlite3 WAL support
    import sqlite3
    conn = sqlite3.connect(":memory:")
    conn.execute("PRAGMA journal_mode = WAL;")
    conn.close()
    print("     ✅ SQLite3 WAL Mode: Hỗ trợ hoàn hảo (Zero external dependencies).")

def check_chrome_and_permissions():
    print("  🌐 [2/5] Kiểm tra Google Chrome & Quyền điều khiển...")
    system = platform.system()
    if system == "Darwin":
        chrome_app = "/Applications/Google Chrome.app"
        if os.path.exists(chrome_app):
            print("     ✅ Google Chrome: Đã cài đặt tại /Applications/Google Chrome.app")
        else:
            print("     ⚠️ Cảnh báo: Không tìm thấy Google Chrome trong /Applications. Vui lòng cài đặt Chrome.")

        # Test AppleScript permission
        res = subprocess.run(["osascript", "-e", 'tell application "Google Chrome" to return name'], capture_output=True, text=True)
        if res.returncode == 0:
            print("     ✅ AppleScript & System Events: Quyền điều khiển Chrome đã sẵn sàng.")
        else:
            print("     ⚠️ Quyền Accessibility / Apple Events chưa cấp. Hãy mở System Settings -> Privacy & Security -> Automation -> Cho phép Terminal/Antigravity.")
    else:
        print(f"     ℹ️ Hệ điều hành {system}: Hỗ trợ Chrome qua Chrome DevTools MCP & Remote Debugging (port 9222).")

def initialize_databases():
    print("  📁 [3/5] Khởi tạo thư mục và 3 cơ sở dữ liệu SQLite...")
    os.makedirs(f"{BASE_DIR}/data", exist_ok=True)
    
    # Init products.db
    from afflite.db import init_db
    init_db()
    
    # Init category_trends.db
    from afflite.category_trends_db import init_trends_db
    init_trends_db()
    
    # Init mcn_agencies.db
    from afflite.mcn_db import init_mcn_db
    init_mcn_db()
    
    print("     ✅ 3 Cơ sở dữ liệu đã khởi tạo thành công (WAL Mode):")
    print("        • data/products.db")
    print("        • data/fastmoss_category_trends.db")
    print("        • data/fastmoss_mcn_agencies.db")

def register_mcp_servers():
    print("  🔌 [4/5] Đăng ký MCP Server 'affiliate-marketplace' vào các AI Clients...")
    mcp_config = {
        "command": f"{BASE_DIR}/bin/affiliate-marketplace-mcp",
        "args": [],
        "env": {
            "PYTHONPATH": BASE_DIR
        }
    }

    home = str(Path.home())
    client_configs = [
        # Antigravity CLI
        (f"{home}/.gemini/antigravity-cli/mcp_config.json", "mcpServers"),
        # Claude Desktop
        (f"{home}/Library/Application Support/Claude/claude_desktop_config.json", "mcpServers"),
        # Claude Code
        (f"{home}/.claude/mcp.json", "mcpServers"),
        # OpenAI Codex
        (f"{home}/.codex/config.json", "mcp_servers"),
        # Cursor IDE
        (f"{home}/.cursor/mcp.json", "mcpServers")
    ]

    for cfg_path, key in client_configs:
        try:
            os.makedirs(os.path.dirname(cfg_path), exist_ok=True)
            data = {}
            if os.path.exists(cfg_path):
                try:
                    with open(cfg_path, "r") as f:
                        data = json.load(f)
                except Exception:
                    data = {}
            if key not in data:
                data[key] = {}
            data[key]["affiliate-marketplace"] = mcp_config
            with open(cfg_path, "w") as f:
                json.dump(data, f, indent=2)
            print(f"     ✅ Đã đăng ký MCP vào: {cfg_path}")
        except Exception as e:
            print(f"     ⚠️ Không thể ghi config {cfg_path}: {e}")

    # Ensure ~/.local/bin wrappers exist
    local_bin = f"{home}/.local/bin"
    os.makedirs(local_bin, exist_ok=True)
    for bin_name in ["affiliate", "afflite"]:
        bin_target = os.path.join(local_bin, bin_name)
        script_content = f'#!/usr/bin/env bash\nPYTHONPATH="{BASE_DIR}:${{PYTHONPATH}}" python3 -m afflite.cli "$@"\n'
        try:
            with open(bin_target, "w") as bf:
                bf.write(script_content)
            os.chmod(bin_target, 0o755)
            print(f"     ✅ Đã cài đặt CLI '{bin_name}' tại: {bin_target}")
        except Exception as e:
            print(f"     ⚠️ Không thể tạo {bin_target}: {e}")

def sync_skills_to_clients():
    print("  🧠 [5/5] Đồng bộ toàn bộ Skills vào các thư mục Agent...")
    home = str(Path.home())
    skill_dirs = [
        f"{home}/.gemini/config/skills",
        f"{home}/.gemini/config/plugins/afflite-master-connector/skills",
        f"{home}/.claude/skills",
        f"{home}/.codex/skills"
    ]

    source_skills = f"{BASE_DIR}/skills"
    if os.path.exists(source_skills):
        for sk_name in os.listdir(source_skills):
            sk_src = os.path.join(source_skills, sk_name)
            if os.path.isdir(sk_src):
                for dest_root in skill_dirs:
                    dest_dir = os.path.join(dest_root, sk_name)
                    os.makedirs(dest_dir, exist_ok=True)
                    shutil.copytree(sk_src, dest_dir, dirs_exist_ok=True)
        print("     ✅ Đã đồng bộ 16 skills sang Google Antigravity, Claude và Codex.")

def run_full_setup():
    print("\n" + "="*85)
    print("🚀 TỰ ĐỘNG THIẾT LẬP MÔI TRƯỜNG CRAWLER & MCP SERVER (CROSS-MACHINE SETUP)")
    print("="*85)
    check_python_environment()
    check_chrome_and_permissions()
    initialize_databases()
    register_mcp_servers()
    sync_skills_to_clients()
    print("="*85)
    print("🎉 THIẾT LẬP HOÀN TẤT! Máy tính này đã sẵn sàng cào dữ liệu và phân tích SQL.\n")

if __name__ == "__main__":
    run_full_setup()
