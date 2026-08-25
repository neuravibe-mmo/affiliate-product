#!/usr/bin/env python3
"""
Chrome Profile Bridge — Central Chrome Interaction Layer

Profile-aware Chrome automation through AppleScript window targeting.
All Chrome interactions in the project route through this module to ensure:
1. Operations target the correct Chrome profile (default: "Ultra")
2. Session guard detects expired logins and guides re-authentication
3. Zero Playwright dependency — pure AppleScript + in-tab JS execution

Architecture:
    ProfileContext (singleton) → Window Discovery → Tab Operations → Session Guard
"""
import os
import sys
import json
import time
import functools
import subprocess
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

# ==============================================================================
# Constants & Defaults
# ==============================================================================

CHROME_LOCAL_STATE_PATH = os.path.expanduser(
    "~/Library/Application Support/Google/Chrome/Local State"
)
DEFAULT_PROFILE_NAME = "Ultra"
DEFAULT_CONFIG_FILENAME = "chrome_profile_config.json"

# Login redirect URL patterns per platform
DEFAULT_LOGIN_PATTERNS: Dict[str, Dict[str, Any]] = {
    "tiktok": {
        "login_url_patterns": [
            "login.tiktok.com",
            "passport.tiktok.com",
            "/login",
            "captcha",
        ],
        "valid_url_patterns": [
            "affiliate.tiktok.com",
            "shop.tiktok.com",
            "www.tiktok.com",
        ],
        "login_page_dom_signals": [
            "Đăng nhập",
            "Log in",
            "Sign in",
            "captcha-container",
        ],
    },
    "fastmoss": {
        "login_url_patterns": [
            "fastmoss.com/login",
            "fastmoss.com/signin",
        ],
        "valid_url_patterns": ["fastmoss.com"],
        "login_page_dom_signals": ["登录", "Sign In", "login-form"],
    },
    "shopee": {
        "login_url_patterns": [
            "shopee.vn/buyer/login",
            "shopee.vn/login",
            "banhang.shopee.vn/account/signin",
        ],
        "valid_url_patterns": ["shopee.vn"],
        "login_page_dom_signals": ["Đăng nhập", "Log In"],
    },
}

DEFAULT_RELOGIN_POLL_INTERVAL = 5   # seconds
DEFAULT_RELOGIN_MAX_WAIT = 300      # 5 minutes

# Platform login entry points (where to send user to re-login)
PLATFORM_LOGIN_URLS: Dict[str, str] = {
    "tiktok": "https://affiliate.tiktok.com",
    "fastmoss": "https://www.fastmoss.com",
    "shopee": "https://shopee.vn/buyer/login",
}


# ==============================================================================
# Error Classes
# ==============================================================================

class ChromeProfileError(Exception):
    """Raised when Chrome profile resolution or window targeting fails."""
    def __init__(self, message: str, suggestion: str = ""):
        super().__init__(message)
        self.message = message
        self.suggestion = suggestion or (
            "Ensure Google Chrome is running with the target profile open. "
            "Check 'data/chrome_profile_config.json' for the default profile setting."
        )


class SessionExpiredError(Exception):
    """Raised when TikTok/FastMoss session expires and user does not re-login in time."""
    def __init__(self, platform: str, profile_name: str):
        msg = (
            f"Session {platform} hết hạn và không được login lại trong thời gian chờ. "
            f"Mở Chrome profile '{profile_name}', đăng nhập {platform}, rồi chạy lại lệnh."
        )
        super().__init__(msg)
        self.platform = platform
        self.profile_name = profile_name


# ==============================================================================
# Profile Context (Singleton)
# ==============================================================================

@dataclass
class ProfileContext:
    """Stores resolved Chrome profile state for the current session."""
    profile_name: str = DEFAULT_PROFILE_NAME
    profile_dir: Optional[str] = None       # e.g., "Profile 3"
    window_id: Optional[int] = None         # Chrome window integer ID
    last_verified: Optional[float] = None   # timestamp of last window verification
    config: Dict[str, Any] = field(default_factory=dict)

    @property
    def is_stale(self) -> bool:
        """Window ID considered stale after 5 minutes."""
        if self.last_verified is None:
            return True
        return (time.time() - self.last_verified) > 300


_current_context: Optional[ProfileContext] = None


def get_profile_context(profile_name: Optional[str] = None) -> ProfileContext:
    """
    Get or create the singleton ProfileContext.

    On first call:
      1. Load config from data/chrome_profile_config.json
      2. Resolve profile name → directory via Chrome Local State
      3. Find the profile's Chrome window
      4. Cache everything

    Subsequent calls return cached context (re-finds window if stale).

    Args:
        profile_name: Override profile name. None = use config default.
    """
    global _current_context

    config = _load_config()
    target_name = profile_name or config.get("default_profile", DEFAULT_PROFILE_NAME)

    if _current_context is not None and _current_context.profile_name == target_name:
        # Refresh window if stale
        if _current_context.is_stale:
            _current_context.window_id = find_profile_window(target_name)
            _current_context.last_verified = time.time()
        return _current_context

    # Fresh initialization
    profile_dir = resolve_profile_directory(target_name)
    window_id = find_profile_window(target_name)

    _current_context = ProfileContext(
        profile_name=target_name,
        profile_dir=profile_dir,
        window_id=window_id,
        last_verified=time.time(),
        config=config,
    )
    return _current_context


def reset_profile_context():
    """Reset the singleton context (useful for testing or profile switch)."""
    global _current_context
    _current_context = None


# ==============================================================================
# Config Loading
# ==============================================================================

def _get_config_path() -> str:
    """Returns path to chrome_profile_config.json in the project data/ dir."""
    # Try project root data/ first
    project_root = Path(__file__).resolve().parent.parent
    return str(project_root / "data" / DEFAULT_CONFIG_FILENAME)


def _load_config() -> Dict[str, Any]:
    """Load config from JSON file, falling back to defaults."""
    config_path = _get_config_path()
    defaults = {
        "default_profile": DEFAULT_PROFILE_NAME,
        "session_guard_enabled": True,
        "login_check_patterns": DEFAULT_LOGIN_PATTERNS,
        "relogin_poll_interval_sec": DEFAULT_RELOGIN_POLL_INTERVAL,
        "relogin_max_wait_sec": DEFAULT_RELOGIN_MAX_WAIT,
    }
    if os.path.isfile(config_path):
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                user_config = json.load(f)
            # Merge: user overrides defaults
            merged = {**defaults, **user_config}
            # Deep-merge login_check_patterns
            if "login_check_patterns" in user_config:
                merged["login_check_patterns"] = {
                    **defaults["login_check_patterns"],
                    **user_config["login_check_patterns"],
                }
            return merged
        except (json.JSONDecodeError, OSError) as e:
            print(f"⚠️  [Chrome Profile Bridge] Config error: {e}. Using defaults.", file=sys.stderr)
    return defaults


# ==============================================================================
# Profile Resolution
# ==============================================================================

def resolve_profile_directory(profile_name: str = DEFAULT_PROFILE_NAME) -> Optional[str]:
    """
    Map a human-readable Chrome profile name (e.g., "Ultra") to its directory
    name (e.g., "Profile 3") by reading Chrome's Local State JSON or config override.

    Returns:
        Directory name string (e.g., "Default", "Profile 1", "Profile 3"),
        or None if the profile name is not found or not accessible.
    """
    config = _load_config()

    # 1. Check if explicitly defined in config
    if config.get("profile_directory"):
        return config["profile_directory"]

    dir_map = config.get("profile_directory_map", {})
    if profile_name in dir_map:
        return dir_map[profile_name]

    # 2. If profile_name is already a directory name
    p_lower = profile_name.strip().lower()
    if p_lower in ("default", "system") or (p_lower.startswith("profile ") and p_lower[8:].isdigit()):
        return profile_name.strip()

    # 3. Read Chrome Local State if readable
    try:
        if not os.path.isfile(CHROME_LOCAL_STATE_PATH):
            return None

        with open(CHROME_LOCAL_STATE_PATH, "r", encoding="utf-8") as f:
            local_state = json.load(f)

        info_cache = local_state.get("profile", {}).get("info_cache", {})
        for dir_name, info in info_cache.items():
            if info.get("name", "").strip().lower() == profile_name.strip().lower():
                return dir_name

        return None
    except (PermissionError, OSError):
        # macOS sandbox/TCC prevents direct file read; AppleScript window targeting is used instead
        return None
    except (json.JSONDecodeError, KeyError):
        return None


# ==============================================================================
# AppleScript Helpers
# ==============================================================================

def _run_applescript(script: str, timeout: int = 15) -> str:
    """Execute AppleScript and return stdout. Returns empty string on error."""
    try:
        proc = subprocess.run(
            ["osascript", "-e", script],
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        return proc.stdout.strip()
    except subprocess.TimeoutExpired:
        print("⚠️  [Chrome Profile Bridge] AppleScript timeout.", file=sys.stderr)
        return ""
    except Exception as e:
        print(f"⚠️  [Chrome Profile Bridge] AppleScript error: {e}", file=sys.stderr)
        return ""


def is_chrome_running() -> bool:
    """Check if Google Chrome process is running."""
    result = _run_applescript('''
    tell application "System Events"
        set isRunning to (name of processes) contains "Google Chrome"
    end tell
    return isRunning
    ''')
    return "true" in result.lower()


# ==============================================================================
# Window Discovery
# ==============================================================================

def find_profile_window(profile_name: str = DEFAULT_PROFILE_NAME) -> Optional[int]:
    """
    Find the Chrome window ID belonging to the specified profile.

    Strategy (3-step fallback):
    1. Multi-profile mode: Find window whose title ends with " - <profile_name>"
    2. Single-profile mode: If only one window group exists, use it
    3. Fallback: Find window containing a TikTok/FastMoss tab

    Returns:
        Chrome window ID (integer) for use with `window id <N>` in AppleScript,
        or None if no matching window is found.
    """
    if not is_chrome_running():
        return None

    # Step 1: Try title-based detection (multi-profile mode)
    # When multiple profiles are open, Chrome appends " - ProfileName" to window titles
    script_multi = f'''
    tell application "Google Chrome"
        set matchedIds to {{}}
        repeat with w in windows
            set wTitle to title of w
            if wTitle ends with " - {profile_name}" then
                set end of matchedIds to id of w
            end if
        end repeat
        if (count of matchedIds) > 0 then
            return item 1 of matchedIds
        end if
        return "NOT_FOUND"
    end tell
    '''
    result = _run_applescript(script_multi)
    if result and result != "NOT_FOUND":
        try:
            return int(result)
        except ValueError:
            pass

    # Step 2: Single-profile mode — count distinct title suffixes
    # If all windows share the same profile (or only one window), use front window
    script_single = '''
    tell application "Google Chrome"
        set winCount to count of windows
        if winCount is 0 then
            return "NO_WINDOWS"
        end if
        -- Return the id of the first window
        return id of front window
    end tell
    '''
    result = _run_applescript(script_single)
    if result and result not in ("NO_WINDOWS", ""):
        try:
            window_id = int(result)
            # Verify this isn't a different profile's window by checking
            # if any window has a profile suffix at all
            has_suffix = _run_applescript(f'''
            tell application "Google Chrome"
                repeat with w in windows
                    set wTitle to title of w
                    if wTitle contains " - Google Chrome - " then
                        return "MULTI_PROFILE"
                    end if
                end repeat
                return "SINGLE_PROFILE"
            end tell
            ''')
            if "SINGLE_PROFILE" in has_suffix:
                return window_id
            # Multi-profile but our name didn't match title suffix —
            # fall through to step 3
        except ValueError:
            pass

    # Step 3: Fallback — find window with TikTok or FastMoss tab
    script_fallback = '''
    tell application "Google Chrome"
        repeat with w in windows
            repeat with t in tabs of w
                set tURL to URL of t
                if tURL contains "affiliate.tiktok.com" or tURL contains "tiktok.com" or tURL contains "fastmoss.com" then
                    return id of w
                end if
            end repeat
        end repeat
        return "NOT_FOUND"
    end tell
    '''
    result = _run_applescript(script_fallback)
    if result and result != "NOT_FOUND":
        try:
            return int(result)
        except ValueError:
            pass

    return None


def _get_window_clause(window_id: Optional[int] = None) -> str:
    """
    Return the AppleScript clause to target a specific window.
    If window_id is provided: 'first window whose id is <N>'
    Otherwise: 'front window'
    """
    if window_id is not None:
        return f"(first window whose id is {window_id})"
    return "front window"


# ==============================================================================
# Profile-Aware Tab Operations
# ==============================================================================

def activate_tab_in_profile(
    url_pattern: str,
    navigate_url: Optional[str] = None,
    profile_name: Optional[str] = None,
) -> bool:
    """
    Find a tab matching url_pattern WITHIN the profile's window.
    If not found, create a new tab in that window.
    Never creates tabs in other profiles' windows.

    Args:
        url_pattern: Substring to match against tab URLs.
        navigate_url: If provided, navigate the matched/new tab to this URL.
        profile_name: Target profile (None = use default from config).

    Returns:
        True if a tab was found or created successfully.
    """
    ctx = get_profile_context(profile_name)
    wc = _get_window_clause(ctx.window_id)

    nav_url = navigate_url or ""
    script = f'''
    tell application "Google Chrome"
        set targetW to {wc}
        set found to false
        set tList to tabs of targetW
        repeat with i from 1 to count of tList
            set t to item i of tList
            if (URL of t) contains "{url_pattern}" then
                set active tab index of targetW to i
                set index of targetW to 1
                set found to true
                if "{nav_url}" is not "" then
                    set URL of t to "{nav_url}"
                end if
                exit repeat
            end if
        end repeat
        if not found and "{nav_url}" is not "" then
            tell targetW
                make new tab with properties {{URL:"{nav_url}"}}
            end tell
        end if
        activate
        return found
    end tell
    '''
    result = _run_applescript(script)
    return True


def execute_js_in_profile(
    js_code: str,
    profile_name: Optional[str] = None,
) -> str:
    """
    Execute JavaScript in the active tab of the profile's window.

    Args:
        js_code: JavaScript code to execute. Should return a string (use JSON.stringify).
        profile_name: Target profile (None = use default from config).

    Returns:
        String result from JavaScript execution, or empty string on error.
    """
    ctx = get_profile_context(profile_name)
    wc = _get_window_clause(ctx.window_id)

    # Escape JS for AppleScript embedding
    escaped_js = js_code.replace("\\", "\\\\").replace('"', '\\"')

    script = f'''
    tell application "Google Chrome"
        set targetW to {wc}
        set activeT to active tab of targetW
        set jsResult to execute activeT javascript "{escaped_js}"
        return jsResult
    end tell
    '''
    res = _run_applescript(script, timeout=30)
    if "Executing JavaScript through AppleScript is turned off" in res or "Allow JavaScript from Apple Events" in res:
        print(
            "\n⚠️  [Chrome Permission] Cần bật quyền chạy JavaScript qua AppleScript:\n"
            "   👉 Trên thanh Menu của Chrome, chọn: View (Xem) > Developer (Nhà phát triển) > Allow JavaScript from Apple Events (Cho phép JavaScript từ Apple Events)\n",
            file=sys.stderr,
        )
        return ""
    return res


def get_tab_url_in_profile(profile_name: Optional[str] = None) -> str:
    """
    Read the current URL of the active tab in the profile's window.

    Returns:
        URL string, or empty string if unavailable.
    """
    ctx = get_profile_context(profile_name)
    wc = _get_window_clause(ctx.window_id)

    script = f'''
    tell application "Google Chrome"
        set targetW to {wc}
        return URL of active tab of targetW
    end tell
    '''
    return _run_applescript(script)


def get_tab_title_in_profile(profile_name: Optional[str] = None) -> str:
    """Read the title of the active tab in the profile's window."""
    ctx = get_profile_context(profile_name)
    wc = _get_window_clause(ctx.window_id)

    script = f'''
    tell application "Google Chrome"
        set targetW to {wc}
        return title of active tab of targetW
    end tell
    '''
    return _run_applescript(script)


def navigate_in_profile(
    url: str,
    profile_name: Optional[str] = None,
) -> bool:
    """
    Navigate the active tab in the profile's window to the given URL.

    Returns:
        True if navigation was initiated.
    """
    ctx = get_profile_context(profile_name)
    wc = _get_window_clause(ctx.window_id)

    script = f'''
    tell application "Google Chrome"
        set targetW to {wc}
        set URL of active tab of targetW to "{url}"
        activate
    end tell
    '''
    _run_applescript(script)
    return True


def scroll_in_profile(
    direction: str = "down",
    profile_name: Optional[str] = None,
) -> None:
    """
    Send scroll keystroke to the profile's Chrome window.

    Args:
        direction: "down" (Page Down) or "up" (Up Arrow)
    """
    ctx = get_profile_context(profile_name)

    # Activate the correct window first
    if ctx.window_id:
        _run_applescript(f'''
        tell application "Google Chrome"
            set index of (first window whose id is {ctx.window_id}) to 1
        end tell
        ''')

    key_code = 121 if direction == "down" else 126  # Page Down or Up Arrow
    script = f'''
    tell application "Google Chrome" to activate
    tell application "System Events"
        key code {key_code}
    end tell
    '''
    _run_applescript(script)


# ==============================================================================
# Session Guard
# ==============================================================================

def _is_login_redirect(url: str, platform: str = "tiktok") -> bool:
    """
    Check if the URL indicates a login/authentication redirect.

    Returns True if the URL matches any login patterns for the platform.
    """
    if not url:
        return True  # Empty URL is suspicious

    url_lower = url.lower()
    config = _load_config()
    patterns = config.get("login_check_patterns", DEFAULT_LOGIN_PATTERNS)
    platform_patterns = patterns.get(platform, {})

    login_url_patterns = platform_patterns.get(
        "login_url_patterns",
        DEFAULT_LOGIN_PATTERNS.get(platform, {}).get("login_url_patterns", []),
    )

    for pattern in login_url_patterns:
        if pattern.lower() in url_lower:
            return True

    return False


def _handle_session_expired(platform: str, ctx: ProfileContext) -> bool:
    """
    Recovery flow when session expiry is detected.

    1. PAUSE: Stop operations
    2. NOTIFY: Print clear terminal message
    3. OPEN: Navigate to login page in profile window
    4. POLL: Check every N seconds if user has logged back in
    5. CONFIRM: Resume on success
    6. TIMEOUT: Raise error after max wait

    Returns:
        True if session was restored, raises SessionExpiredError on timeout.
    """
    config = ctx.config or _load_config()
    poll_interval = config.get("relogin_poll_interval_sec", DEFAULT_RELOGIN_POLL_INTERVAL)
    max_wait = config.get("relogin_max_wait_sec", DEFAULT_RELOGIN_MAX_WAIT)
    login_url = PLATFORM_LOGIN_URLS.get(platform, "")

    print("\n" + "=" * 65)
    print("⚠️  SESSION HẾT HẠN — Cần đăng nhập lại!")
    print("=" * 65)
    print(f"   Platform : {platform}")
    print(f"   Profile  : {ctx.profile_name}")
    print(f"\n   👉 Đang mở trang đăng nhập trong Chrome profile '{ctx.profile_name}'...")
    print(f"   👉 Vui lòng đăng nhập trong trình duyệt rồi quay lại terminal.")
    print(f"   ⏳ Hệ thống sẽ tự detect khi bạn login xong (tối đa {max_wait // 60} phút).")
    print("=" * 65 + "\n")

    # Open login page in the correct profile window
    if login_url:
        navigate_in_profile(login_url, ctx.profile_name)

    waited = 0
    while waited < max_wait:
        time.sleep(poll_interval)
        waited += poll_interval

        current_url = get_tab_url_in_profile(ctx.profile_name)
        if current_url and not _is_login_redirect(current_url, platform):
            print(f"\n✅ Đăng nhập {platform} thành công! Tiếp tục xử lý...\n")
            return True

        if waited % 30 == 0:
            remaining = (max_wait - waited) // 60
            print(f"   ⏳ Vẫn đang chờ đăng nhập... (còn {remaining} phút)")

    raise SessionExpiredError(platform, ctx.profile_name)


def session_guard(platform: str = "tiktok"):
    """
    Decorator that wraps Chrome operations with session validation.

    Before execution: checks if active tab URL is a login redirect.
    After execution: re-checks and triggers recovery if needed.

    Usage:
        @session_guard(platform="tiktok")
        def crawl_something():
            ...
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            ctx = get_profile_context()

            if not ctx.config.get("session_guard_enabled", True):
                return func(*args, **kwargs)

            # Pre-check
            current_url = get_tab_url_in_profile()
            if _is_login_redirect(current_url, platform):
                _handle_session_expired(platform, ctx)

            # Execute the wrapped function
            result = func(*args, **kwargs)

            # Post-check
            post_url = get_tab_url_in_profile()
            if _is_login_redirect(post_url, platform):
                _handle_session_expired(platform, ctx)
                # Retry once after successful re-login
                result = func(*args, **kwargs)

            return result
        return wrapper
    return decorator


# ==============================================================================
# Diagnostic Utilities
# ==============================================================================

def get_bridge_status(profile_name: Optional[str] = None) -> Dict[str, Any]:
    """
    Comprehensive status check for the Chrome Profile Bridge.
    Used by `afflite status` and `tikaff_status` MCP tool.

    Returns dict with:
        - profile_name, profile_dir
        - chrome_running, window_id, window_detected
        - tiktok_tab_detected, tiktok_login_valid
        - fastmoss_tab_detected
    """
    config = _load_config()
    target_name = profile_name or config.get("default_profile", DEFAULT_PROFILE_NAME)

    # AppleScript check
    as_test = _run_applescript('return "OK"')
    applescript_ok = "OK" in as_test

    # Chrome running
    chrome_running = is_chrome_running()

    # Profile resolution
    profile_dir = resolve_profile_directory(target_name)

    # Window detection
    window_id = None
    if chrome_running and applescript_ok:
        window_id = find_profile_window(target_name)

    # Tab detection within profile window
    tiktok_tab = False
    tiktok_login_valid = False
    fastmoss_tab = False
    fastmoss_login_valid = False
    shopee_tab = False
    shopee_login_valid = False

    if window_id:
        wc = _get_window_clause(window_id)

        # Check for TikTok tab
        tiktok_check = _run_applescript(f'''
        tell application "Google Chrome"
            set targetW to {wc}
            repeat with t in tabs of targetW
                if (URL of t) contains "tiktok.com" then
                    return URL of t
                end if
            end repeat
            return "NOT_FOUND"
        end tell
        ''')
        if tiktok_check and tiktok_check != "NOT_FOUND":
            tiktok_tab = True
            tiktok_login_valid = not _is_login_redirect(tiktok_check, "tiktok")

        # Check for FastMoss tab
        fastmoss_check = _run_applescript(f'''
        tell application "Google Chrome"
            set targetW to {wc}
            repeat with t in tabs of targetW
                if (URL of t) contains "fastmoss.com" then
                    return URL of t
                end if
            end repeat
            return "NOT_FOUND"
        end tell
        ''')
        if fastmoss_check and fastmoss_check != "NOT_FOUND":
            fastmoss_tab = True
            fastmoss_login_valid = not _is_login_redirect(fastmoss_check, "fastmoss")

        # Check for Shopee tab
        shopee_check = _run_applescript(f'''
        tell application "Google Chrome"
            set targetW to {wc}
            repeat with t in tabs of targetW
                if (URL of t) contains "shopee.vn" then
                    return URL of t
                end if
            end repeat
            return "NOT_FOUND"
        end tell
        ''')
        if shopee_check and shopee_check != "NOT_FOUND":
            shopee_tab = True
            shopee_login_valid = not _is_login_redirect(shopee_check, "shopee")

    status = "HEALTHY"
    if not applescript_ok:
        status = "OFFLINE"
    elif not chrome_running:
        status = "CHROME_NOT_RUNNING"
    elif window_id is None:
        status = "PROFILE_WINDOW_NOT_FOUND"
    elif tiktok_tab and not tiktok_login_valid:
        status = "SESSION_EXPIRED"

    return {
        "status": status,
        "profile_name": target_name,
        "profile_dir": profile_dir,
        "applescript_available": applescript_ok,
        "chrome_running": chrome_running,
        "window_id": window_id,
        "window_detected": window_id is not None,
        "tiktok_tab_detected": tiktok_tab,
        "tiktok_login_valid": tiktok_login_valid,
        "fastmoss_tab_detected": fastmoss_tab,
        "fastmoss_login_valid": fastmoss_login_valid,
        "shopee_tab_detected": shopee_tab,
        "shopee_login_valid": shopee_login_valid,
    }


def print_bridge_status(profile_name: Optional[str] = None) -> Dict[str, Any]:
    """Pretty-print the bridge status to terminal. Returns the status dict."""
    s = get_bridge_status(profile_name)

    icon = {"HEALTHY": "🟢", "OFFLINE": "🔴", "CHROME_NOT_RUNNING": "🔴",
            "PROFILE_WINDOW_NOT_FOUND": "🟡", "SESSION_EXPIRED": "🟡"}.get(s["status"], "⚪")

    print(f"\n{'=' * 55}")
    print(f"   {icon} Chrome Profile Bridge Status: {s['status']}")
    print(f"{'=' * 55}")
    print(f"   Profile Name   : {s['profile_name']}")
    if s['profile_dir']:
        print(f"   Profile Dir    : {s['profile_dir']}")
    else:
        print(f"   Profile Attach : {'✅ Active via AppleScript' if s['window_detected'] else '❌ Not Attached'}")
    print(f"   AppleScript    : {'✅' if s['applescript_available'] else '❌'}")
    print(f"   Chrome Running : {'✅' if s['chrome_running'] else '❌'}")
    print(f"   Window ID      : {s['window_id'] or 'Not Found'}")
    print(f"   TikTok Tab     : {'✅' if s['tiktok_tab_detected'] else '⚪ Standby (will open on task)'}")
    if s['tiktok_tab_detected']:
        print(f"   TikTok Login   : {'✅ Active' if s['tiktok_login_valid'] else '❌ Expired / Needs Login'}")
    else:
        print(f"   TikTok Login   : ⚪ Standby")
    print(f"   FastMoss Tab   : {'✅ Active' if s['fastmoss_tab_detected'] else '⚪ Standby'}")
    if s['fastmoss_tab_detected']:
        print(f"   FastMoss Login : {'✅ Active' if s['fastmoss_login_valid'] else '❌ Expired / Needs Login'}")
    else:
        print(f"   FastMoss Login : ⚪ Standby")
    print(f"   Shopee Tab     : {'✅ Active' if s['shopee_tab_detected'] else '⚪ Standby'}")
    if s['shopee_tab_detected']:
        print(f"   Shopee Login   : {'✅ Active' if s['shopee_login_valid'] else '❌ Expired / Needs Login'}")
    else:
        print(f"   Shopee Login   : ⚪ Standby")
    print(f"{'=' * 55}\n")
    return s


def run_login_flow(
    platform: str = "all",
    profile_name: Optional[str] = None,
    timeout: int = 300,
    no_wait: bool = False,
) -> Dict[str, Any]:
    """
    Interactive or automated login session orchestrator for e-commerce platforms.
    Opens target login pages in designated Chrome profile window, checks
    authentication state, and polls until user completes login.
    """
    config = _load_config()
    target_name = profile_name or config.get("default_profile", DEFAULT_PROFILE_NAME)
    platforms = ["tiktok", "fastmoss", "shopee"] if platform in ("all", None) else [platform]

    print("\n" + "=" * 65)
    print("🔑 AFFILIATE CONNECTOR — BROWSER SESSION & LOGIN MANAGER")
    print("=" * 65)
    print(f"   Target Profile : {target_name}")
    print(f"   Platforms      : {', '.join(p.upper() for p in platforms)}")
    print("=" * 65 + "\n")

    if not is_chrome_running():
        print("⚠️ Google Chrome hiện chưa chạy. Đang mở Google Chrome...")
        subprocess.run(["open", "-a", "Google Chrome"])
        time.sleep(2)

    results = {}
    for plat in platforms:
        login_url = PLATFORM_LOGIN_URLS.get(plat, "https://www.google.com")
        domain_sub = "tiktok.com" if plat == "tiktok" else ("fastmoss.com" if plat == "fastmoss" else "shopee.vn")

        print(f"👉 Kiểm tra phiên đăng nhập [{plat.upper()}]...")
        try:
            switch_to_tab(domain_sub, nav_url=login_url, profile_name=target_name)
            time.sleep(1)
            curr_url = get_tab_url_in_profile(target_name)
            is_redirect = _is_login_redirect(curr_url, plat) if curr_url else True

            if curr_url and not is_redirect and domain_sub in curr_url:
                print(f"   ✅ {plat.upper()}: Phiên đã đăng nhập hợp lệ! (URL: {curr_url[:60]})")
                results[plat] = "LOGGED_IN"
                print()
                continue

            print(f"   ⚠️ {plat.upper()}: Chưa đăng nhập hoặc phiên đã hết hạn.")
            print(f"   👉 URL đăng nhập: {login_url}")
            print(f"   👉 Vui lòng hoàn tất đăng nhập / giải CAPTCHA trong cửa sổ Chrome profile '{target_name}'.")

            if no_wait:
                print(f"   ℹ️ Đã mở tab đăng nhập (--no-wait bật).")
                results[plat] = "WAIT_SKIPPED"
                print()
                continue

            print(f"   ⏳ Đang chờ bạn hoàn tất đăng nhập (tối đa {timeout}s)... (Nhấn Ctrl+C để bỏ qua)")
            waited = 0
            poll_interval = 3
            logged_in = False
            while waited < timeout:
                time.sleep(poll_interval)
                waited += poll_interval
                chk_url = get_tab_url_in_profile(target_name)
                if chk_url and domain_sub in chk_url and not _is_login_redirect(chk_url, plat):
                    logged_in = True
                    print(f"\n   🎉 {plat.upper()}: Đăng nhập thành công! Phiên hoạt động bình thường.")
                    results[plat] = "SUCCESS"
                    break
                if waited % 15 == 0:
                    remaining = timeout - waited
                    print(f"   ⏳ Vẫn đang chờ đăng nhập {plat.upper()}... (còn {remaining}s)")

            if not logged_in:
                print(f"   ⚠️ {plat.upper()}: Hết thời gian chờ ({timeout}s). Chạy lại 'affiliate login {plat}' sau.")
                results[plat] = "TIMEOUT"

        except KeyboardInterrupt:
            print(f"\n   ⚠️ Đã dừng chờ đăng nhập cho [{plat.upper()}].")
            results[plat] = "INTERRUPTED"
            break
        except Exception as e:
            print(f"   ❌ Lỗi kết nối profile Chrome: {e}")
            results[plat] = f"ERROR: {e}"
        print()

    print("=" * 65)
    print("✨ Hoàn tất kiểm tra phiên đăng nhập! Chạy 'affiliate status' để xem tổng quan.")
    print("=" * 65 + "\n")
    return results


# ==============================================================================
# Module Entry Point (for quick testing)
# ==============================================================================

if __name__ == "__main__":
    print_bridge_status()

