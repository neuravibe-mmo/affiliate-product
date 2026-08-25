#!/usr/bin/env python3
"""
Human-Like Browser Interaction Engine for FastMoss & E-Commerce Crawling
Simulates real human browsing behavior:
- Variable jitter reading delays
- Smooth incremental scrolling down
- Curious glances / scroll up slightly
- Micro-breaks between batches
"""
import time
import random
import subprocess

from afflite.chrome_profile_bridge import get_profile_context, _get_window_clause

def run_applescript(script: str) -> str:
    try:
        proc = subprocess.run(["osascript", "-e", script], capture_output=True, text=True, timeout=15)
        return proc.stdout.strip()
    except Exception as e:
        return f"Error: {e}"

def activate_chrome_tab(url_pattern: str, navigate_url: str = None, profile_name: str = None) -> bool:
    """Finds tab matching pattern or navigates to navigate_url in Chrome.
    
    Args:
        url_pattern: Substring to match against tab URLs.
        navigate_url: If provided, navigate the matched/new tab to this URL.
        profile_name: Chrome profile to target (None = default from config).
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
    end tell
    '''
    run_applescript(script)
    return True

def human_scroll_and_read(min_scrolls: int = 3, max_scrolls: int = 5, profile_name: str = None):
    """Simulates realistic human reading and scrolling in Chrome.
    
    Args:
        min_scrolls: Minimum number of scroll steps.
        max_scrolls: Maximum number of scroll steps.
        profile_name: Chrome profile to target (None = default from config).
    """
    ctx = get_profile_context(profile_name)
    window_id = ctx.window_id
    num_scrolls = random.randint(min_scrolls, max_scrolls)
    print(f"     👀 [Human Behavior] Đang quan sát trang và đọc số liệu...")
    
    # 1. Initial observation pause
    initial_pause = random.uniform(1.8, 3.2)
    time.sleep(initial_pause)

    # 2. Sequential scrolling down with random jitter
    for step in range(1, num_scrolls + 1):
        scroll_code = 121 if random.random() > 0.4 else 125 # Page Down or Down Arrow
        delay = random.uniform(0.7, 1.4)
        
        script = f'''
        tell application "Google Chrome"
            set index of (first window whose id is {window_id}) to 1
        end tell
        tell application "System Events"
            key code {scroll_code}
        end tell
        '''
        run_applescript(script)
        print(f"     📜 [Scroll Step {step}/{num_scrolls}] Cuộn xuống xem thêm dữ liệu (+{random.randint(300, 600)}px)...")
        time.sleep(delay)

        # 3. Occasional human back-scroll (glance back up)
        if step == 2 and random.random() > 0.35:
            up_delay = random.uniform(0.6, 1.1)
            up_script = f'''
            tell application "Google Chrome"
                set index of (first window whose id is {window_id}) to 1
            end tell
            tell application "System Events"
                key code 126 -- Up Arrow
                delay 0.1
                key code 126
            end tell
            '''
            run_applescript(up_script)
            print(f"     ⬆️ [Scroll Up Glance] Cuộn nhẹ lên xem lại chỉ số đối thủ ({random.randint(120, 250)}px)...")
            time.sleep(up_delay)

    # 4. Final settling pause
    settle_pause = random.uniform(1.2, 2.2)
    time.sleep(settle_pause)

def human_micro_break(page_num: int, interval: int = 3):
    """Triggers a relaxed breather after several pages."""
    if page_num % interval == 0:
        breather = random.uniform(5.5, 8.5)
        print(f"\n     ☕ [Human Micro-Break] Nghỉ giải lao tự nhiên {breather:.1f}s (tránh spam / rate-limit)...")
        time.sleep(breather)

if __name__ == "__main__":
    activate_chrome_tab("insightTag")
    human_scroll_and_read(3, 4)
