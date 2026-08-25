#!/usr/bin/env python3
"""
Test Creator Search & Navigation on TikTok Affiliate Marketplace
Fixed AppleScript JS String Escaping & React Controlled Component Handling.
"""
import sys
import os
import json
import time
import subprocess

def run_applescript(script: str, timeout: int = 30) -> str:
    proc = subprocess.run(["osascript", "-e", script], capture_output=True, text=True, timeout=timeout)
    return proc.stdout.strip()

def search_and_open_creator(query="tamsandeal", shop_id="7494936942468762519"):
    print(f"🔍 [Creator Search] Đang tìm kiếm creator: '{query}' trên TikTok Shop Affiliate...")
    
    search_url = f"https://affiliate.tiktok.com/affiliate/creator?shop_region=VN&shop_id={shop_id}"
    
    # 1. Navigate
    nav_script = f'''
    tell application "Google Chrome"
        tell front window
            set URL of active tab to "{search_url}"
        end tell
    end tell
    '''
    run_applescript(nav_script)
    time.sleep(5)
    
    # 2. Focus and fill input using single quotes in JS
    fill_js = f"""
    (() => {{
        const inp = document.querySelector('input[data-tid="m4b_input_search"]') || document.querySelector('.core-input');
        if (!inp) return 'NO_INPUT';
        
        inp.focus();
        const nativeSetter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set;
        nativeSetter.call(inp, '{query}');
        
        inp.dispatchEvent(new InputEvent('input', {{ bubbles: true, data: '{query}', inputType: 'insertText' }}));
        inp.dispatchEvent(new Event('input', {{ bubbles: true }}));
        inp.dispatchEvent(new Event('change', {{ bubbles: true }}));
        
        // Click search icon
        const suffix = document.querySelector('.core-input-group-suffix');
        if (suffix) {{
            suffix.dispatchEvent(new MouseEvent('click', {{ bubbles: true }}));
        }}
        
        return 'SUCCESS_FILLED';
    }})()
    """
    
    # Run JS via AppleScript
    run_js_script = f'''
    tell application "Google Chrome"
        tell front window
            set jsCode to "{fill_js.replace('\\', '\\\\').replace('"', '\\"').replace(chr(10), ' ')}"
            set res to (execute active tab javascript jsCode)
            return res
        end tell
    end tell
    '''
    res = run_applescript(run_js_script)
    print(f"  ⚡ Action status: {res}")
    
    time.sleep(5)
    
    # 3. Read Results
    read_js = """
    (() => {
        const body = document.body.innerText;
        const rows = Array.from(document.querySelectorAll('tr, [role="row"]')).map(r => r.innerText.trim());
        return JSON.stringify({
            url: window.location.href,
            rowsCount: rows.length,
            sampleRows: rows.slice(0, 8),
            fullTextSnippet: body.substring(0, 1000)
        });
    })()
    """
    read_script = f'''
    tell application "Google Chrome"
        tell front window
            set jsCode to "{read_js.replace('\\', '\\\\').replace('"', '\\"').replace(chr(10), ' ')}"
            set res to (execute active tab javascript jsCode)
            return res
        end tell
    end tell
    '''
    raw_read = run_applescript(read_script)
    try:
        data = json.loads(raw_read)
        return data
    except Exception as e:
        print(f"Error parsing results: {e} - Raw: {raw_read[:200]}")
        return {"raw": raw_read}

if __name__ == "__main__":
    q = sys.argv[1] if len(sys.argv) > 1 else "tamsandeal"
    res = search_and_open_creator(q)
    print("\n--- KẾT QUẢ TÌM KIẾM ---")
    print(json.dumps(res, ensure_ascii=False, indent=2))
