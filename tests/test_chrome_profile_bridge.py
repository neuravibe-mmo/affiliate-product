#!/usr/bin/env python3
"""
Unit tests for Chrome Profile Bridge module.
Tests profile resolution, window discovery, session guard patterns, and config loading.
"""
import json
import os
import sys
import pytest
from unittest.mock import patch, MagicMock
from pathlib import Path

# Ensure project root is on path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from afflite.chrome_profile_bridge import (
    resolve_profile_directory,
    _load_config,
    _is_login_redirect,
    get_profile_context,
    reset_profile_context,
    ProfileContext,
    find_profile_window,
    _get_window_clause,
    DEFAULT_PROFILE_NAME,
    DEFAULT_LOGIN_PATTERNS,
    CHROME_LOCAL_STATE_PATH,
)


# ==============================================================================
# Profile Resolution Tests
# ==============================================================================

class TestResolveProfileDirectory:
    """Tests for resolve_profile_directory()."""

    def test_resolve_found(self, tmp_path):
        """Profile name exists in Local State → returns correct directory."""
        local_state = {
            "profile": {
                "info_cache": {
                    "Default": {"name": "Personal", "user_name": "a@b.com"},
                    "Profile 1": {"name": "Work", "user_name": "w@b.com"},
                    "Profile 3": {"name": "Ultra", "user_name": "u@b.com"},
                }
            }
        }
        state_file = tmp_path / "Local State"
        state_file.write_text(json.dumps(local_state), encoding="utf-8")

        with patch("afflite.chrome_profile_bridge.CHROME_LOCAL_STATE_PATH", str(state_file)):
            result = resolve_profile_directory("Ultra")
            assert result == "Profile 3"

    def test_resolve_case_insensitive(self, tmp_path):
        """Profile name matching should be case-insensitive."""
        local_state = {
            "profile": {
                "info_cache": {
                    "Profile 2": {"name": "Ultra", "user_name": "u@b.com"},
                }
            }
        }
        state_file = tmp_path / "Local State"
        state_file.write_text(json.dumps(local_state), encoding="utf-8")

        with patch("afflite.chrome_profile_bridge.CHROME_LOCAL_STATE_PATH", str(state_file)):
            result = resolve_profile_directory("ultra")
            assert result == "Profile 2"

    def test_resolve_not_found(self, tmp_path):
        """Profile name not in Local State → returns None."""
        local_state = {
            "profile": {
                "info_cache": {
                    "Default": {"name": "Personal", "user_name": "a@b.com"},
                }
            }
        }
        state_file = tmp_path / "Local State"
        state_file.write_text(json.dumps(local_state), encoding="utf-8")

        with patch("afflite.chrome_profile_bridge.CHROME_LOCAL_STATE_PATH", str(state_file)):
            result = resolve_profile_directory("Ultra")
            assert result is None

    def test_resolve_no_file(self):
        """Local State file doesn't exist → returns None gracefully."""
        with patch("afflite.chrome_profile_bridge.CHROME_LOCAL_STATE_PATH", "/nonexistent/path"):
            result = resolve_profile_directory("Ultra")
            assert result is None

    def test_resolve_invalid_json(self, tmp_path):
        """Corrupted Local State → returns None gracefully."""
        state_file = tmp_path / "Local State"
        state_file.write_text("not valid json {{{", encoding="utf-8")

        with patch("afflite.chrome_profile_bridge.CHROME_LOCAL_STATE_PATH", str(state_file)):
            result = resolve_profile_directory("Ultra")
            assert result is None

    def test_resolve_missing_info_cache(self, tmp_path):
        """Local State exists but missing info_cache → returns None."""
        local_state = {"profile": {}}
        state_file = tmp_path / "Local State"
        state_file.write_text(json.dumps(local_state), encoding="utf-8")

        with patch("afflite.chrome_profile_bridge.CHROME_LOCAL_STATE_PATH", str(state_file)):
            result = resolve_profile_directory("Ultra")
            assert result is None


# ==============================================================================
# Config Loading Tests
# ==============================================================================

class TestConfigLoading:
    """Tests for _load_config()."""

    def test_load_defaults_no_file(self, tmp_path):
        """No config file → returns full defaults."""
        with patch("afflite.chrome_profile_bridge._get_config_path", return_value=str(tmp_path / "nonexistent.json")):
            config = _load_config()
            assert config["default_profile"] == DEFAULT_PROFILE_NAME
            assert config["session_guard_enabled"] is True
            assert config["relogin_poll_interval_sec"] == 5
            assert "tiktok" in config["login_check_patterns"]
            assert "fastmoss" in config["login_check_patterns"]

    def test_load_custom_config(self, tmp_path):
        """Custom config merges over defaults."""
        custom = {"default_profile": "Work", "relogin_max_wait_sec": 600}
        config_file = tmp_path / "config.json"
        config_file.write_text(json.dumps(custom), encoding="utf-8")

        with patch("afflite.chrome_profile_bridge._get_config_path", return_value=str(config_file)):
            config = _load_config()
            assert config["default_profile"] == "Work"
            assert config["relogin_max_wait_sec"] == 600
            # Defaults still present
            assert config["session_guard_enabled"] is True
            assert "tiktok" in config["login_check_patterns"]

    def test_load_corrupted_config_fallback(self, tmp_path):
        """Corrupted config file → falls back to defaults."""
        config_file = tmp_path / "config.json"
        config_file.write_text("{bad json", encoding="utf-8")

        with patch("afflite.chrome_profile_bridge._get_config_path", return_value=str(config_file)):
            config = _load_config()
            assert config["default_profile"] == DEFAULT_PROFILE_NAME


# ==============================================================================
# Session Guard Pattern Tests
# ==============================================================================

class TestLoginRedirectDetection:
    """Tests for _is_login_redirect()."""

    def test_tiktok_login_url_detected(self):
        """TikTok login URLs are flagged as redirects."""
        assert _is_login_redirect("https://login.tiktok.com/auth?redirect=...", "tiktok") is True
        assert _is_login_redirect("https://passport.tiktok.com/sso/login", "tiktok") is True

    def test_tiktok_valid_session_url(self):
        """Normal TikTok URLs pass through."""
        assert _is_login_redirect("https://affiliate.tiktok.com/connection/creator", "tiktok") is False
        assert _is_login_redirect("https://shop.tiktok.com/vn/product/123", "tiktok") is False
        assert _is_login_redirect("https://www.tiktok.com/@creator/video/123", "tiktok") is False

    def test_fastmoss_login_detected(self):
        """FastMoss login URLs are flagged."""
        assert _is_login_redirect("https://www.fastmoss.com/login", "fastmoss") is True
        assert _is_login_redirect("https://fastmoss.com/signin?next=...", "fastmoss") is True

    def test_fastmoss_valid_session(self):
        """Normal FastMoss URLs pass through."""
        assert _is_login_redirect("https://www.fastmoss.com/analytics/hot-products", "fastmoss") is False

    def test_empty_url_suspicious(self):
        """Empty URL treated as login redirect (suspicious)."""
        assert _is_login_redirect("", "tiktok") is True
        assert _is_login_redirect("", "fastmoss") is True

    def test_unknown_platform_no_patterns(self):
        """Unknown platform with no patterns → no false positives."""
        assert _is_login_redirect("https://example.com", "shopee") is False

    def test_captcha_url_detected(self):
        """URLs containing 'captcha' are flagged for TikTok."""
        assert _is_login_redirect("https://www.tiktok.com/captcha/verify", "tiktok") is True


# ==============================================================================
# Window Clause Tests
# ==============================================================================

class TestWindowClause:
    """Tests for _get_window_clause()."""

    def test_with_window_id(self):
        """Provides specific window targeting."""
        clause = _get_window_clause(1847)
        assert "1847" in clause
        assert "first window whose id is" in clause

    def test_without_window_id(self):
        """Falls back to front window."""
        clause = _get_window_clause(None)
        assert clause == "front window"


# ==============================================================================
# Profile Context Tests
# ==============================================================================

class TestProfileContext:
    """Tests for ProfileContext and get_profile_context()."""

    def setup_method(self):
        """Reset singleton before each test."""
        reset_profile_context()

    def test_context_is_stale_initially(self):
        """New context with no verification timestamp is stale."""
        ctx = ProfileContext()
        assert ctx.is_stale is True

    def test_context_is_fresh_after_verify(self):
        """Context with recent timestamp is not stale."""
        import time
        ctx = ProfileContext(last_verified=time.time())
        assert ctx.is_stale is False

    def test_context_becomes_stale(self):
        """Context becomes stale after 5 minutes."""
        import time
        ctx = ProfileContext(last_verified=time.time() - 301)
        assert ctx.is_stale is True

    def test_reset_clears_singleton(self):
        """reset_profile_context() clears the global singleton."""
        from afflite.chrome_profile_bridge import _current_context
        reset_profile_context()
        # After reset, module-level _current_context should be None
        from afflite import chrome_profile_bridge
        assert chrome_profile_bridge._current_context is None


# ==============================================================================
# Window Discovery Tests (mocked AppleScript)
# ==============================================================================

class TestFindProfileWindow:
    """Tests for find_profile_window() with mocked AppleScript."""

    @patch("afflite.chrome_profile_bridge.is_chrome_running", return_value=False)
    def test_chrome_not_running(self, mock_running):
        """Returns None when Chrome isn't running."""
        result = find_profile_window("Ultra")
        assert result is None

    @patch("afflite.chrome_profile_bridge._run_applescript")
    @patch("afflite.chrome_profile_bridge.is_chrome_running", return_value=True)
    def test_multi_profile_title_match(self, mock_running, mock_as):
        """Finds window by title suffix in multi-profile mode."""
        mock_as.return_value = "1847"
        result = find_profile_window("Ultra")
        assert result == 1847

    @patch("afflite.chrome_profile_bridge._run_applescript")
    @patch("afflite.chrome_profile_bridge.is_chrome_running", return_value=True)
    def test_single_profile_fallback(self, mock_running, mock_as):
        """Falls back to front window in single-profile mode."""
        # First call (multi-profile): NOT_FOUND
        # Second call (single-profile): window id
        # Third call (suffix check): SINGLE_PROFILE
        mock_as.side_effect = ["NOT_FOUND", "2001", "SINGLE_PROFILE"]
        result = find_profile_window("Ultra")
        assert result == 2001

    @patch("afflite.chrome_profile_bridge._run_applescript")
    @patch("afflite.chrome_profile_bridge.is_chrome_running", return_value=True)
    def test_tiktok_tab_fallback(self, mock_running, mock_as):
        """Falls back to window with TikTok tab."""
        # First: NOT_FOUND (multi-profile)
        # Second: 3001 (single check id)
        # Third: MULTI_PROFILE (has suffix → not single)
        # Fourth: 3001 (TikTok tab found)
        mock_as.side_effect = ["NOT_FOUND", "3001", "MULTI_PROFILE", "3001"]
        result = find_profile_window("Ultra")
        assert result == 3001


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
