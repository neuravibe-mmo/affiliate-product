#!/usr/bin/env python3
"""
Chrome Driver for Shopee Research
Controls Google Chrome via AppleScript / UI Automation to bypass anti-bot protections.
"""
import subprocess
import time
import sys

def navigate_and_extract(url: str, scroll_times: int = 6, wait_sec: float = 3.5) -> str:
    """
    Navigates Chrome's active window/tab to the specified URL, waits for render,
    scrolls down to lazy-load elements/reviews, and copies the rendered text to clipboard.
    """
    applescript = f"""
    tell application "Google Chrome"
        activate
        if (count of windows) = 0 then
            make new window
        end if
        set currentTab to active tab of window 1
        set URL of currentTab to "{url}"
        delay {wait_sec}
    end tell
    tell application "System Events"
        -- Unfocus address bar
        key code 53 -- Esc
        delay 0.1
        key code 53 -- Esc
        delay 0.1
        key code 48 -- Tab
        delay 0.1
        key code 48 -- Tab
        delay 0.1
        -- Scroll down to trigger lazy loading
        repeat {scroll_times} times
            key code 121 -- Page Down
            delay 0.25
        end repeat
        delay 1.0
        -- Select all and copy
        keystroke "a" using {{command down}}
        delay 0.3
        keystroke "c" using {{command down}}
        delay 0.2
    end tell
    """
    try:
        subprocess.run(["osascript", "-e", applescript], check=True, capture_output=True)
        p = subprocess.run(["pbpaste"], capture_output=True, text=True)
        return p.stdout
    except Exception as e:
        print(f"[Chrome Driver Error] {e}", file=sys.stderr)
        return ""

def extract_active_tab(scroll_times: int = 6) -> str:
    """
    Extracts text content from the currently active Chrome tab without navigating.
    """
    applescript = f"""
    tell application "Google Chrome" to activate
    delay 0.3
    tell application "System Events"
        key code 53
        delay 0.1
        key code 53
        delay 0.1
        key code 48
        delay 0.1
        key code 48
        delay 0.1
        repeat {scroll_times} times
            key code 121
            delay 0.25
        end repeat
        delay 0.8
        keystroke "a" using {{command down}}
        delay 0.3
        keystroke "c" using {{command down}}
        delay 0.2
    end tell
    """
    try:
        subprocess.run(["osascript", "-e", applescript], check=True, capture_output=True)
        p = subprocess.run(["pbpaste"], capture_output=True, text=True)
        return p.stdout
    except Exception as e:
        print(f"[Chrome Driver Error] {e}", file=sys.stderr)
        return ""

if __name__ == "__main__":
    print("Testing active tab extraction...")
    text = extract_active_tab(2)
    print(f"Extracted {len(text)} characters from active tab.")
