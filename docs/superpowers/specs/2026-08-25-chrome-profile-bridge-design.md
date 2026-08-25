# Chrome Profile Bridge Layer — Design Spec

> **Mục tiêu:** Tạo lớp trừu tượng trung tâm cho mọi tương tác Chrome, gắn chặt vào profile "Ultra" (hoặc profile được chỉ định), loại bỏ 100% Playwright, và bảo vệ session TikTok không bị văng.
>
> **Ngày:** 2026-08-25  
> **Phương án:** A — Chrome Profile Bridge Layer  
> **Trạng thái:** Chờ phê duyệt

---

## 1. Bối Cảnh & Vấn Đề Gốc

### 1.1 Hiện trạng

Hệ thống `affiliate-marketplace-connector` đã chuyển phần lớn sang kiến trúc **Zero-Playwright** (AppleScript + Active Chrome Profile), nhưng vẫn tồn tại 3 vấn đề nghiêm trọng:

| Vấn đề | Tác động |
|---------|----------|
| **Không phân biệt Chrome Profile** — Tất cả AppleScript code dùng `front window` không lọc profile | AI có thể thao tác nhầm cửa sổ Chrome của profile khác (cá nhân, công việc) |
| **7 file vẫn dùng Playwright** — 2 production-critical, 5 scratch/test | Vẫn phụ thuộc `playwright` package, CDP connection fragile, TikTok chặn headless |
| **Không detect session hết hạn** — `check_creator_session_health()` chỉ kiểm tra tab có mở không, không kiểm tra login state | Crawl thất bại im lặng khi TikTok logout session |

### 1.2 Files dùng `front window` không lọc profile (tất cả cần upgrade)

| File | Vị trí sử dụng |
|------|----------------|
| `afflite/human_browser.py` | `activate_chrome_tab()`, `human_scroll_and_read()` |
| `afflite/tiktok_creator_crawler.py` | `_execute_in_tab_script()` |
| `afflite/creator_intelligence/human_crawler_engine.py` | `ChromeHumanTabCrawler` class |
| `afflite/creator_intelligence/tiktok_browser_downloader.py` | AppleScript tab control |
| `afflite/creator_intelligence/verified_pipeline.py` | AppleScript tab control |

### 1.3 Files vẫn dùng Playwright

| # | File | Loại | Playwright APIs | Khó | Ưu tiên |
|---|------|------|----------------|-----|---------|
| 1 | `scripts/harvest_real_tiktok_videos_cdp.py` | **Production** | CDP connect, goto, evaluate, query_selector_all | HARD | 🔴 P1 |
| 2 | `scripts/auto_scan_fastmoss.py` | **Production** | CDP connect, goto, evaluate (JS_PAGE_EXTRACTOR) | MEDIUM | 🔴 P1 |
| 3 | `inspect_api.py` | Scratch | Headless launch, response intercept | EASY | 🟢 P3 → Xoá |
| 4 | `inspect_api2.py` | Scratch | Headless launch, response intercept | EASY | 🟢 P3 → Xoá |
| 5 | `test_fetch_fastmoss.py` | Scratch | Headless launch, response intercept | EASY | 🟢 P3 → Xoá |
| 6 | `test_live_crawl.py` | Scratch | CDP connect, title, screenshot | EASY | 🟢 P3 → Xoá |
| 7 | `test_pages.py` | Scratch | CDP connect, locator, inner_text | EASY | 🟢 P3 → Xoá |

---

## 2. Kiến Trúc Tổng Quan

```
┌──────────────────────────────────────────────────────────────────┐
│ TẦNG 0: Profile Config (data/chrome_profile_config.json)         │
│ + Profile Resolution via Chrome Local State JSON                 │
│ Mặc định: "Ultra" │ CLI: --chrome-profile=<name>                │
└────────────────────────────────┬─────────────────────────────────┘
                                 │
┌────────────────────────────────▼─────────────────────────────────┐
│ TẦNG 1: Profile Discovery & Window Targeting                     │
│ (afflite/chrome_profile_bridge.py)                               │
│                                                                  │
│ ┌──────────────────┐  ┌───────────────────┐  ┌────────────────┐ │
│ │ resolve_profile() │  │ find_profile_     │  │ verify_profile │ │
│ │ Name → Dir Map   │  │ window()          │  │ _via_version() │ │
│ │ via Local State  │  │ Title suffix scan │  │ chrome://ver   │ │
│ └──────────────────┘  └───────────────────┘  └────────────────┘ │
└────────────────────────────────┬─────────────────────────────────┘
                                 │
┌────────────────────────────────▼─────────────────────────────────┐
│ TẦNG 2: Session Guard (decorator + inline check)                 │
│                                                                  │
│ ┌──────────────────┐  ┌───────────────────┐  ┌────────────────┐ │
│ │ @session_guard   │  │ detect_login_     │  │ notify_and_    │ │
│ │ Pre/Post check   │  │ redirect()        │  │ wait_relogin() │ │
│ │ for every action │  │ URL/DOM pattern   │  │ Terminal UX    │ │
│ └──────────────────┘  └───────────────────┘  └────────────────┘ │
└────────────────────────────────┬─────────────────────────────────┘
                                 │
┌────────────────────────────────▼─────────────────────────────────┐
│ TẦNG 3: Profile-Aware Tab Operations (nâng cấp human_browser)   │
│                                                                  │
│ ┌──────────────────┐  ┌───────────────────┐  ┌────────────────┐ │
│ │ activate_tab()   │  │ execute_js()      │  │ extract_dom()  │ │
│ │ Profile-targeted │  │ In-tab JS exec    │  │ CSS selector   │ │
│ │ window + tab     │  │ via AppleScript   │  │ query results  │ │
│ └──────────────────┘  └───────────────────┘  └────────────────┘ │
│                                                                  │
│ ┌──────────────────┐  ┌───────────────────┐                     │
│ │ scroll_and_read()│  │ navigate_url()    │                     │
│ │ Human pacing     │  │ Profile window    │                     │
│ └──────────────────┘  └───────────────────┘                     │
└────────────────────────────────┬─────────────────────────────────┘
                                 │
┌────────────────────────────────▼─────────────────────────────────┐
│ TẦNG 4: Consumers (tất cả dùng cùng interface)                   │
│                                                                  │
│  CLI                  MCP Server              Scripts            │
│  afflite --chrome-    mcp_server.py           harvest, crawl     │
│  profile=Ultra        auto-detect             auto-detect        │
└──────────────────────────────────────────────────────────────────┘
```

---

## 3. Thiết Kế Chi Tiết Từng Component

### 3.1 `afflite/chrome_profile_bridge.py` — Module Trung Tâm

Đây là **file mới, cốt lõi** — single source of truth cho mọi Chrome interaction.

#### 3.1.1 Profile Resolution

```python
# Đọc ~/Library/Application Support/Google/Chrome/Local State
# Parse profile.info_cache → tìm profile dir cho tên "Ultra"
def resolve_profile_directory(profile_name: str = "Ultra") -> str:
    """
    Trả về tên thư mục Chrome Profile (vd: 'Profile 3') từ tên hiển thị ('Ultra').
    Fallback: nếu không tìm thấy, trả về 'Default'.
    """
```

**Logic:**
1. Đọc `~/Library/Application Support/Google/Chrome/Local State` (JSON)
2. Duyệt `profile.info_cache` → match `info["name"] == profile_name`
3. Trả về directory key (vd: `"Profile 3"`)
4. Nếu không tìm thấy → log warning, trả về `"Default"`

#### 3.1.2 Config File

```json
// data/chrome_profile_config.json
{
  "default_profile": "Ultra",
  "profile_directory": null,        // auto-resolved, hoặc hardcode override
  "session_guard_enabled": true,
  "login_check_patterns": {
    "tiktok": {
      "login_url_patterns": ["login.tiktok.com", "passport.tiktok.com", "/login"],
      "valid_url_patterns": ["affiliate.tiktok.com", "shop.tiktok.com", "www.tiktok.com"],
      "login_page_dom_signals": ["Đăng nhập", "Log in", "Sign in", "captcha"]
    },
    "fastmoss": {
      "login_url_patterns": ["fastmoss.com/login", "fastmoss.com/signin"],
      "valid_url_patterns": ["fastmoss.com"],
      "login_page_dom_signals": ["登录", "Sign In"]
    }
  },
  "relogin_poll_interval_sec": 5,
  "relogin_max_wait_sec": 300
}
```

#### 3.1.3 Window Targeting — `find_profile_window()`

```python
def find_profile_window(profile_name: str = None) -> Optional[int]:
    """
    Tìm window ID của Chrome thuộc profile chỉ định.
    
    Chiến lược 3 bước:
    1. Nếu Chrome có nhiều profile mở → lọc window title kết thúc bằng " - <profile_name>"
    2. Nếu Chrome chỉ có 1 profile → dùng window đó (verify qua chrome://version nếu cần)
    3. Fallback: tìm window nào có tab chứa URL TikTok/FastMoss đã login
    
    Returns: Chrome window `id` (integer) để dùng với `window id <N>` trong AppleScript
    """
```

**AppleScript cho multi-profile detection:**
```applescript
tell application "Google Chrome"
    set profileWindows to {}
    repeat with w in windows
        set wTitle to title of w
        -- Khi nhiều profile mở: "Page Title - Google Chrome - Ultra"
        if wTitle ends with " - Ultra" then
            set end of profileWindows to id of w
        end if
    end repeat
    
    -- Nếu không tìm thấy suffix (single profile), trả về tất cả windows
    if (count of profileWindows) is 0 then
        repeat with w in windows
            set end of profileWindows to id of w
        end repeat
    end if
    
    return profileWindows
end tell
```

**Key insight:** Khi tìm được `window id`, mọi thao tác sau đều dùng `window id <N>` thay vì `front window` → đảm bảo luôn thao tác đúng profile.

#### 3.1.4 Profile-Aware Tab Operations

Thay thế toàn bộ `front window` trong codebase bằng hàm wrapper:

```python
def activate_tab_in_profile(
    url_pattern: str,
    navigate_url: str = None,
    profile_name: str = None
) -> bool:
    """
    Tìm tab khớp url_pattern TRONG window của profile chỉ định.
    Nếu không có tab phù hợp → tạo tab mới trong window đó.
    KHÔNG BAO GIỜ tạo tab trong window của profile khác.
    """

def execute_js_in_profile(
    js_code: str,
    profile_name: str = None
) -> str:
    """
    Chạy JavaScript trong active tab của profile window.
    Dùng AppleScript 'execute javascript' trên window id <N>.
    """

def get_tab_url_in_profile(profile_name: str = None) -> str:
    """
    Đọc URL hiện tại của active tab trong profile window.
    Dùng cho session guard detection.
    """

def navigate_in_profile(
    url: str,
    profile_name: str = None
) -> bool:
    """
    Điều hướng active tab trong profile window tới URL mới.
    """
```

**AppleScript pattern mới (profile-targeted):**
```applescript
-- Thay vì: tell front window
-- Dùng:    tell (first window whose id is <CACHED_WINDOW_ID>)

tell application "Google Chrome"
    set targetWindow to (first window whose id is {window_id})
    tell targetWindow
        set activeT to active tab
        set URL of activeT to "{url}"
    end tell
end tell
```

#### 3.1.5 Backward-Compatible Wrapper

Để không phải refactor tất cả code cùng lúc, cung cấp wrapper tương thích:

```python
# Singleton profile context cho toàn session
_current_profile_context: Optional[ProfileContext] = None

class ProfileContext:
    """Lưu trữ profile name, resolved directory, cached window ID cho session."""
    profile_name: str
    profile_dir: str
    window_id: Optional[int]
    last_verified: Optional[float]  # timestamp

def get_profile_context(profile_name: str = None) -> ProfileContext:
    """
    Lazy init singleton. Nếu chưa có context → resolve profile, find window, cache.
    CLI/MCP có thể override profile_name.
    """
```

### 3.2 Session Guard — Detect & Recover

#### 3.2.1 Detection Patterns

```python
# URL-based detection
LOGIN_URL_PATTERNS = {
    "tiktok": ["login.tiktok.com", "passport.tiktok.com", "/login", "captcha"],
    "fastmoss": ["fastmoss.com/login", "fastmoss.com/signin"],
}

# DOM-based detection (fallback)
LOGIN_DOM_SIGNALS = {
    "tiktok": ["Đăng nhập", "Log in", "Sign in with", "captcha-container"],
    "fastmoss": ["登录", "Sign In", "login-form"],
}

# HTTP status detection
ERROR_INDICATORS = ["403", "Access Denied", "rate limit", "Too Many Requests"]
```

#### 3.2.2 `@session_guard` Decorator

```python
def session_guard(platform: str = "tiktok"):
    """
    Decorator wrap mỗi thao tác Chrome:
    1. PRE-CHECK: Đọc URL active tab → kiểm tra có bị redirect sang login không
    2. Thực thi hàm gốc
    3. POST-CHECK: Đọc URL + DOM → kiểm tra kết quả có bị chặn không
    4. Nếu detect session expired → gọi recovery flow
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            ctx = get_profile_context()
            
            # Pre-check
            current_url = get_tab_url_in_profile()
            if _is_login_redirect(current_url, platform):
                _handle_session_expired(platform, ctx)
            
            # Execute
            result = func(*args, **kwargs)
            
            # Post-check
            post_url = get_tab_url_in_profile()
            if _is_login_redirect(post_url, platform):
                _handle_session_expired(platform, ctx)
                # Retry once after re-login
                result = func(*args, **kwargs)
            
            return result
        return wrapper
    return decorator
```

#### 3.2.3 Recovery Flow — `_handle_session_expired()`

```python
def _handle_session_expired(platform: str, ctx: ProfileContext):
    """
    Flow xử lý khi phát hiện session hết hạn:
    
    1. PAUSE: Dừng mọi operation đang chạy
    2. NOTIFY: In thông báo rõ ràng ra terminal
    3. OPEN: Mở tab login page trong đúng profile window
    4. POLL: Kiểm tra mỗi 5s xem user đã login xong chưa (URL đổi sang trang chính)
    5. CONFIRM: Khi detect login thành công → in xác nhận → resume
    6. TIMEOUT: Sau 5 phút không login → abort với hướng dẫn
    """
    
    login_urls = {
        "tiktok": "https://affiliate.tiktok.com",
        "fastmoss": "https://www.fastmoss.com",
    }
    
    print("\n" + "="*60)
    print("⚠️  SESSION HẾT HẠN — Cần đăng nhập lại!")
    print("="*60)
    print(f"   Platform: {platform}")
    print(f"   Profile:  {ctx.profile_name}")
    print(f"\n   👉 Đang mở trang đăng nhập trong Chrome profile '{ctx.profile_name}'...")
    print(f"   👉 Vui lòng đăng nhập trong trình duyệt rồi quay lại terminal.")
    print(f"   ⏳ Hệ thống sẽ tự detect khi bạn login xong (tối đa 5 phút).")
    print("="*60 + "\n")
    
    # Mở login page trong đúng profile
    navigate_in_profile(login_urls[platform])
    
    # Poll chờ user login
    poll_interval = 5  # giây
    max_wait = 300     # 5 phút
    waited = 0
    
    while waited < max_wait:
        time.sleep(poll_interval)
        waited += poll_interval
        
        current_url = get_tab_url_in_profile()
        if not _is_login_redirect(current_url, platform):
            print(f"\n✅ Đăng nhập thành công! Tiếp tục xử lý...\n")
            return
        
        if waited % 30 == 0:
            remaining = (max_wait - waited) // 60
            print(f"   ⏳ Vẫn đang chờ đăng nhập... (còn {remaining} phút)")
    
    # Timeout
    raise BrowserExtractionError(
        f"Session {platform} hết hạn và không được login lại trong 5 phút.",
        suggestion=f"Mở Chrome profile '{ctx.profile_name}', đăng nhập {platform}, rồi chạy lại lệnh."
    )
```

### 3.3 Nâng Cấp `human_browser.py`

**Thay đổi tối thiểu, tác động tối đa.** File này là engine cho mọi crawler khác.

#### Trước (hiện tại):
```python
def activate_chrome_tab(url_pattern: str, navigate_url: str = None) -> bool:
    script = '''
    tell application "Google Chrome"
        repeat with w in windows          # ← scan TẤT CẢ windows
            ...
        end repeat
        ...
        tell front window                  # ← tạo tab ở BẤT KỲ window nào
            make new tab...
        end tell
    end tell
    '''
```

#### Sau (profile-aware):
```python
def activate_chrome_tab(
    url_pattern: str,
    navigate_url: str = None,
    profile_name: str = None           # ← NEW: chỉ định profile
) -> bool:
    from afflite.chrome_profile_bridge import get_profile_context, find_profile_window
    
    ctx = get_profile_context(profile_name)
    window_id = ctx.window_id or find_profile_window(ctx.profile_name)
    
    if window_id:
        # Targeted: chỉ scan tabs trong window của profile
        script = f'''
        tell application "Google Chrome"
            set targetW to (first window whose id is {window_id})
            ...  -- chỉ scan tabs trong targetW
            tell targetW
                make new tab...  -- tạo tab trong đúng window
            end tell
        end tell
        '''
    else:
        # Fallback: behavior cũ (single profile)
        script = '''... (giữ nguyên logic cũ) ...'''
```

**Tương tự cho `human_scroll_and_read()`:** Thêm `window_id` parameter, gửi keystrokes tới đúng window.

### 3.4 Xoá 5 File Scratch Playwright

Xoá hoàn toàn, thêm vào `.gitignore`:

```
# Removed Playwright scratch files (migrated to Chrome Profile Bridge)
inspect_api.py
inspect_api2.py
test_fetch_fastmoss.py
test_live_crawl.py
test_pages.py
```

### 3.5 Migrate 2 File Production Playwright

#### 3.5.1 `scripts/harvest_real_tiktok_videos_cdp.py` (HARD)

**Hiện tại:**
```python
with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp("http://localhost:9222")
    context = browser.contexts[0]
    page = context.new_page()
    page.goto(url)
    page.evaluate("window.scrollBy(0, 1500)")
    items = page.query_selector_all("[data-e2e='user-post-item'] a")
    raw_hrefs = [el.get_attribute("href") for el in items]
```

**Sau migration:**
```python
from afflite.chrome_profile_bridge import (
    activate_tab_in_profile, execute_js_in_profile,
    navigate_in_profile, session_guard
)
from afflite.human_browser import human_scroll_and_read

@session_guard(platform="tiktok")
def harvest_creator_videos(handle: str) -> List[str]:
    url = f"https://www.tiktok.com/@{handle}"
    navigate_in_profile(url)
    time.sleep(3)
    
    # Human-like scroll
    human_scroll_and_read(min_scrolls=4, max_scrolls=6)
    
    # Extract video URLs via in-tab JS
    js_extract = '''
    (function() {
        const links = document.querySelectorAll(
            '[data-e2e="user-post-item"] a, div[class*="DivItemContainerV2"] a'
        );
        const hrefs = [];
        links.forEach(a => {
            const h = a.getAttribute("href");
            if (h && h.includes("/video/")) hrefs.push(h);
        });
        return JSON.stringify([...new Set(hrefs)]);
    })()
    '''
    result = execute_js_in_profile(js_extract)
    return json.loads(result)
```

**Thay đổi chính:**
- `connect_over_cdp()` → `get_profile_context()` (auto-find window)
- `page.goto()` → `navigate_in_profile()`
- `page.evaluate()` → `execute_js_in_profile()`
- `page.query_selector_all()` + `get_attribute()` → JS bundle trong `execute_js_in_profile()`
- `page.wait_for_timeout()` → `time.sleep()` + `human_scroll_and_read()`
- Wrap với `@session_guard`

#### 3.5.2 `scripts/auto_scan_fastmoss.py` (MEDIUM)

**Tương tự pattern:** Thay `sync_playwright` CDP bằng `chrome_profile_bridge`, giữ nguyên `JS_PAGE_EXTRACTOR` (đã là raw JS), chạy qua `execute_js_in_profile()`.

### 3.6 Nâng Cấp `check_creator_session_health()`

**Thêm vào health check hiện tại:**

```python
def check_creator_session_health(db_path=None) -> Dict[str, Any]:
    # ... (giữ nguyên 4 check hiện tại) ...
    
    # 5. NEW: Profile Detection
    profile_ctx = get_profile_context()
    profile_detected = profile_ctx.window_id is not None
    profile_name = profile_ctx.profile_name
    
    # 6. NEW: Login State Check
    login_valid = False
    if tab_detected and profile_detected:
        current_url = get_tab_url_in_profile()
        login_valid = not _is_login_redirect(current_url, "tiktok")
    
    return {
        "status": ...,
        # ... existing fields ...
        "profile_name": profile_name,               # NEW
        "profile_window_detected": profile_detected, # NEW
        "tiktok_login_valid": login_valid,           # NEW
    }
```

### 3.7 CLI & MCP Integration

#### CLI Flag:
```bash
# Mặc định dùng profile từ config (Ultra)
bin/afflite creator-rankings --pages 3

# Override profile
bin/afflite creator-rankings --pages 3 --chrome-profile="Work"

# Kiểm tra profile & session status
bin/afflite status
# Output:
# 🟢 Chrome Profile: Ultra (Profile 3)
# 🟢 Window ID: 1847
# 🟢 TikTok Login: Active (affiliate.tiktok.com)
# 🟢 Database: 14 creators, 280 rankings, 42 videos
```

#### MCP Server:
`mcp_server.py` tự detect profile từ config, không cần parameter thêm.
Tool `tikaff_status` trả về thêm `profile_name`, `profile_window_detected`, `tiktok_login_valid`.

---

## 4. Sơ Đồ Data Flow

```mermaid
sequenceDiagram
    participant User as 👤 User (Terminal / MCP)
    participant CLI as afflite CLI / MCP
    participant Bridge as chrome_profile_bridge
    participant Chrome as Google Chrome (Ultra)
    participant Guard as Session Guard
    participant TikTok as TikTok / FastMoss

    User->>CLI: afflite creator-rankings --pages 3
    CLI->>Bridge: get_profile_context("Ultra")
    Bridge->>Bridge: Read Local State JSON
    Bridge->>Bridge: Resolve "Ultra" → "Profile 3"
    Bridge->>Chrome: AppleScript: find window with title "- Ultra"
    Chrome-->>Bridge: window_id = 1847
    Bridge-->>CLI: ProfileContext(name="Ultra", window_id=1847)
    
    CLI->>Bridge: activate_tab_in_profile("affiliate.tiktok.com")
    Bridge->>Chrome: AppleScript: find tab in window 1847
    Chrome-->>Bridge: Tab found, activated
    
    CLI->>Guard: @session_guard PRE-CHECK
    Guard->>Bridge: get_tab_url_in_profile()
    Bridge->>Chrome: AppleScript: get URL of active tab
    Chrome-->>Bridge: "https://affiliate.tiktok.com/..."
    Guard-->>CLI: ✅ Session valid
    
    CLI->>Bridge: execute_js_in_profile(extraction_js)
    Bridge->>Chrome: AppleScript: execute javascript
    Chrome->>TikTok: DOM extraction
    TikTok-->>Chrome: HTML content
    Chrome-->>Bridge: JSON result
    Bridge-->>CLI: Extracted data
    
    CLI->>Guard: @session_guard POST-CHECK
    Guard->>Bridge: get_tab_url_in_profile()
    alt Session Expired
        Guard->>User: ⚠️ "Cần đăng nhập lại!"
        Guard->>Chrome: Navigate to login page
        User->>Chrome: Manual login
        Guard->>Bridge: Poll URL every 5s
        Bridge->>Chrome: Check URL
        Chrome-->>Guard: URL = affiliate.tiktok.com ✅
        Guard-->>CLI: Session restored, retry
    else Session OK
        Guard-->>CLI: ✅ Continue
    end
```

---

## 5. Thay Đổi Cụ Thể Theo File

### Files MỚI tạo:

| File | Mô tả |
|------|--------|
| `afflite/chrome_profile_bridge.py` | Module trung tâm (~250 dòng): profile resolution, window targeting, tab ops, session guard |
| `data/chrome_profile_config.json` | Config mặc định profile, login patterns, poll intervals |

### Files SỬA ĐỔI:

| File | Thay đổi |
|------|----------|
| `afflite/human_browser.py` | Thêm `profile_name` param vào 3 hàm chính, import bridge |
| `afflite/tiktok_creator_crawler.py` | `_execute_in_tab_script()` dùng `window id`, `check_creator_session_health()` thêm profile + login check |
| `afflite/creator_intelligence/human_crawler_engine.py` | `ChromeHumanTabCrawler` dùng profile context |
| `afflite/creator_intelligence/tiktok_browser_downloader.py` | `front window` → `window id` |
| `afflite/creator_intelligence/verified_pipeline.py` | `front window` → `window id` |
| `afflite/cli.py` | Thêm `--chrome-profile` global flag, `status` subcommand hiển thị profile info |
| `afflite/mcp_server.py` | `tikaff_status` trả thêm profile fields |
| `afflite/resilience.py` | `run_doctor()` kiểm tra thêm profile config health |
| `scripts/harvest_real_tiktok_videos_cdp.py` | Rewrite: Playwright → chrome_profile_bridge |
| `scripts/auto_scan_fastmoss.py` | Rewrite: Playwright → chrome_profile_bridge |

### Files XOÁ:

| File | Lý do |
|------|-------|
| `inspect_api.py` | Scratch, 44 dòng, không ai import |
| `inspect_api2.py` | Scratch, 46 dòng, không ai import |
| `test_fetch_fastmoss.py` | Scratch, 47 dòng, không ai import |
| `test_live_crawl.py` | Scratch, 20 dòng, không ai import |
| `test_pages.py` | Scratch, 21 dòng, không ai import |

---

## 6. Backward Compatibility

> [!IMPORTANT]
> **Zero breaking changes cho external consumers.** Mọi MCP tool, CLI command, và skill đều hoạt động giống hệt — chỉ thêm khả năng profile-aware bên dưới.

- `human_browser.py` hàm cũ vẫn hoạt động khi không truyền `profile_name` (fallback sang config hoặc auto-detect)
- `check_creator_session_health()` trả về dict chứa tất cả fields cũ + 3 fields mới
- CLI commands cũ không cần flag `--chrome-profile` (dùng default từ config)

---

## 7. Kế Hoạch Kiểm Thử

### 7.1 Unit Tests

| Test | Mô tả |
|------|--------|
| `test_resolve_profile_directory()` | Mock Local State JSON, verify name → dir mapping |
| `test_find_profile_window()` | Mock AppleScript output, verify window ID extraction |
| `test_session_guard_detect_login()` | Test URL pattern matching cho login redirect |
| `test_session_guard_detect_valid()` | Test URL pattern matching cho valid session |
| `test_config_loading()` | Test config file parsing + defaults |
| `test_backward_compat()` | Gọi `activate_chrome_tab()` không profile_name → vẫn hoạt động |

### 7.2 Integration Tests (Manual)

```bash
# 1. Kiểm tra profile detection
bin/afflite status
# Expected: Hiển thị "Ultra" profile, window ID, login state

# 2. Kiểm tra session guard (login valid)
bin/afflite creator-rankings --pages 1
# Expected: Crawl thành công, không cảnh báo

# 3. Kiểm tra session guard (login expired - test bằng cách logout TikTok)
# Expected: Terminal hiện "⚠️ SESSION HẾT HẠN", mở tab login, chờ re-login

# 4. Kiểm tra multi-profile isolation
# Mở 2 Chrome profile, chạy lệnh → verify chỉ thao tác window Ultra

# 5. Verify Playwright fully removed
grep -r "from playwright" . --include="*.py" | grep -v __pycache__
# Expected: 0 kết quả
```

---

## 8. Thứ Tự Triển Khai

| Bước | Task | Phụ thuộc |
|------|------|-----------|
| 1 | Tạo `chrome_profile_bridge.py` + config | Không |
| 2 | Tạo unit tests cho bridge | Bước 1 |
| 3 | Nâng cấp `human_browser.py` | Bước 1 |
| 4 | Nâng cấp `tiktok_creator_crawler.py` (session health + window targeting) | Bước 1, 3 |
| 5 | Nâng cấp 3 file `creator_intelligence/` | Bước 1, 3 |
| 6 | Migrate `auto_scan_fastmoss.py` | Bước 1, 3 |
| 7 | Migrate `harvest_real_tiktok_videos_cdp.py` | Bước 1, 3 |
| 8 | Xoá 5 scratch Playwright files | Không |
| 9 | Nâng cấp CLI (`--chrome-profile`, status) | Bước 1 |
| 10 | Nâng cấp MCP server (tikaff_status) | Bước 1, 4 |
| 11 | Update docs, skills, README | Bước 1-10 |
| 12 | Integration test toàn bộ | Bước 1-11 |
