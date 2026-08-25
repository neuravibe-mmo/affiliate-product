#!/usr/bin/env python3
"""
Deep Comprehensive Crawler for @anhthoreview
Gathers:
1. TikTok Shop Affiliate Creator Commerce Details (GMV, items sold, top categories, demographics)
2. TikTok Public Profile Top 50 Videos (views, descriptions, dates, popular sorting)
"""
import sys
import os
import json
import time
import subprocess
from pathlib import Path

def run_applescript(script: str, timeout: int = 40) -> str:
    try:
        proc = subprocess.run(["osascript", "-e", script], capture_output=True, text=True, timeout=timeout)
        return proc.stdout.strip()
    except Exception as e:
        return f"Error: {e}"

def extract_affiliate_portal():
    print("🌐 [1/2] Đang mở và bóc tách dữ liệu từ TikTok Shop Affiliate Creator Portal...", flush=True)
    aff_url = "https://affiliate.tiktok.com/affiliate/creator/detail?cid=7494342836735674870&pair_source=author_search&enter_from=affiliate_find_creators&search_key=5we83UkFv+WXWCfoKEaJtJw+D6YS/isWi+c/17h7ip0=&req_id=&query=anhthoreview&shop_region=VN&shop_id=7494936942468762519"
    
    script = f'''
    tell application "Google Chrome"
        tell front window
            set targetTab to make new tab with properties {{URL:"{aff_url}"}}
            set active tab index to (index of targetTab)
            activate
        end tell
    end tell
    '''
    run_applescript(script)
    
    # Wait 8s for SPA React / Next.js to load data
    time.sleep(8)
    
    # Scroll slightly down to trigger lazy data fetch
    scroll_script = '''
    tell application "Google Chrome"
        tell front window
            execute active tab javascript "window.scrollBy(0, 400);"
        end tell
    end tell
    '''
    run_applescript(scroll_script)
    time.sleep(3)

    extract_script = '''
    tell application "Google Chrome"
        tell front window
            set res to (execute active tab javascript "(() => {
                const fullText = document.body.innerText;
                
                // Find all key-value pairs / stat blocks
                const allElements = Array.from(document.querySelectorAll('div, span, p, strong, h1, h2, h3, h4'));
                
                return JSON.stringify({
                    url: window.location.href,
                    title: document.title,
                    fullText: fullText
                });
            })()")
            return res
        end tell
    end tell
    '''
    raw_res = run_applescript(extract_script)
    try:
        data = json.loads(raw_res)
        return data
    except Exception as e:
        print(f"Error parsing portal data: {e} - Raw: {raw_res[:200]}")
        return {"fullText": raw_res}

def extract_tiktok_public_videos():
    print("\n🌐 [2/2] Đang cuộn và bóc tách ~50 video từ TikTok Profile @anhthoreview...", flush=True)
    profile_url = "https://www.tiktok.com/@anhthoreview"
    
    script = f'''
    tell application "Google Chrome"
        tell front window
            set targetTab to make new tab with properties {{URL:"{profile_url}"}}
            set active tab index to (index of targetTab)
            activate
        end tell
    end tell
    '''
    run_applescript(script)
    time.sleep(5)
    
    # Scroll down 8 times with human jitter to load ~50-60 videos
    for s in range(1, 9):
        scroll_js = '''
        tell application "Google Chrome"
            tell front window
                execute active tab javascript "window.scrollBy(0, 1800);"
            end tell
        end tell
        '''
        run_applescript(scroll_js)
        print(f"  📜 [Cuộn {s}/8] Tải thêm video vào DOM...", flush=True)
        time.sleep(1.8)
    
    time.sleep(2)
    
    extract_videos_script = '''
    tell application "Google Chrome"
        tell front window
            set res to (execute active tab javascript "(() => {
                const items = document.querySelectorAll('[data-e2e=\"user-post-item\"], div[class*=\"DivItemContainerV2\"], a[href*=\"/video/\"]');
                const videos = [];
                const seen = new Set();
                
                items.forEach((el, index) => {
                    const a = el.tagName === 'A' ? el : el.querySelector('a[href*=\"/video/\"]');
                    if (!a) return;
                    const href = a.href;
                    if (!href || !href.includes('/video/')) return;
                    const vId = href.split('/video/')[1]?.split('?')[0];
                    if (!vId || seen.has(vId)) return;
                    seen.add(vId);
                    
                    // Views count
                    const playCount = el.querySelector('[data-e2e=\"video-views\"], strong, [class*=\"CardFooter\"]')?.innerText || '';
                    const img = el.querySelector('img');
                    const desc = img?.alt || a.getAttribute('title') || el.innerText.replace(/\\n/g, ' ').trim();
                    const isPinned = el.innerText.includes('Đã ghim') || el.innerText.includes('Pinned');
                    
                    videos.push({
                        index: videos.length + 1,
                        videoId: vId,
                        url: href,
                        desc: desc.substring(0, 200),
                        viewsText: playCount,
                        isPinned: isPinned
                    });
                });
                
                return JSON.stringify({
                    totalFound: videos.length,
                    videos: videos
                });
            })()")
            return res
        end tell
    end tell
    '''
    raw_res = run_applescript(extract_videos_script)
    try:
        data = json.loads(raw_res)
        return data
    except Exception as e:
        print(f"Error parsing public videos: {e} - Raw: {raw_res[:200]}")
        return {"totalFound": 0, "videos": []}

if __name__ == "__main__":
    portal_data = extract_affiliate_portal()
    public_data = extract_tiktok_public_videos()
    
    out_dir = Path("/Volumes/Agency/Products/data/evidence/creator_deep_audit")
    out_dir.mkdir(parents=True, exist_ok=True)
    
    with open(out_dir / "anhthoreview_portal.json", "w", encoding="utf-8") as f:
        json.dump(portal_data, f, ensure_ascii=False, indent=2)
        
    with open(out_dir / "anhthoreview_public_videos.json", "w", encoding="utf-8") as f:
        json.dump(public_data, f, ensure_ascii=False, indent=2)
        
    print("\n✅ Đã lưu dữ liệu thô vào data/evidence/creator_deep_audit/")
    print(f"  - Portal text length: {len(portal_data.get('fullText', ''))} chars")
    print(f"  - Total public videos extracted: {public_data.get('totalFound', 0)} videos")
