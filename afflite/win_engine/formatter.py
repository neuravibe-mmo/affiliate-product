"""
Formatter: Visual Presentation Engine for Datangon-Style Win Opportunity Cards.
Supports Rich Console Terminal Output with Unicode Sparklines, JSON, Markdown, and HTML Dashboard reports.
"""
from typing import Dict, Any, List
import json

def generate_sparkline(trend_type: str = "up") -> str:
    """Generates ASCII/Unicode sparkline simulation."""
    if trend_type == "up":
        return " ▃▅▇"
    elif trend_type == "down":
        return "▇▅▃ "
    elif trend_type == "peak":
        return " ▅▇▅"
    elif trend_type == "flat":
        return "────"
    return " ▃▅▇"

def format_currency_short(val_vnd: float) -> str:
    """Formats VND amount to human-readable M (Triệu) or T (Tỷ)."""
    val = float(val_vnd or 0)
    if val >= 1_000_000_000:
        return f"{val / 1_000_000_000:.1f}T"
    elif val >= 1_000_000:
        return f"{val / 1_000_000:.0f}M"
    elif val >= 1_000:
        return f"{val / 1_000:.0f}K"
    return f"{val:,.0f}đ"

def format_number_short(val: float) -> str:
    """Formats number to K / M."""
    v = float(val or 0)
    if v >= 1_000_000:
        return f"{v / 1_000_000:.1f}M"
    elif v >= 1_000:
        return f"{v / 1_000:.1f}K"
    return f"{int(v)}"

def render_terminal_product_card(eval_res: Dict[str, Any]) -> str:
    """Renders a single Datangon-style rich ASCII product card."""
    badge = eval_res["badge"]
    badge_color = eval_res["badge_color"]
    score = eval_res["opportunity_score"]
    name = eval_res["product_name"][:55]
    star = eval_res["rating"]
    sold = format_number_short(eval_res["total_sold"])
    v = eval_res["velocity_ratio"]
    v_arrow = "↗" if v >= 1.0 else "↘"
    
    orders_30d = format_number_short(eval_res["orders_30d"])
    orders_arrow = "↑" if v >= 1.0 else "↓"
    gmv_30d = format_currency_short(eval_res["gmv_30d_vnd"])
    vid_pct = f"{int(eval_res['new_videos_ratio_30d'] * 100)}%"
    comm_pct = f"{eval_res['commission_rate_pct']:.0f}%"
    payout = format_currency_short(eval_res["payout_per_unit_vnd"])
    
    # Sparklines
    trend_orders_spark = generate_sparkline("up" if v >= 1.1 else "down" if v < 1.0 else "peak")
    trend_video_spark = generate_sparkline("up" if eval_res["new_videos_ratio_30d"] >= 0.25 else "down")
    
    insight = eval_res["market_insight"]
    hook = eval_res["suggested_hook_line"]
    
    # ANSI color formatting for native terminal display
    ANSI_RESET = "\033[0m"
    ANSI_BOLD = "\033[1m"
    ANSI_DIM = "\033[2m"
    
    if badge_color == "green":
        c_code = "\033[92m"  # Light Green
        badge_sym = "🟢"
    elif badge_color == "yellow":
        c_code = "\033[93m"  # Light Yellow
        badge_sym = "🟡"
    elif badge_color == "red":
        c_code = "\033[91m"  # Light Red
        badge_sym = "🔴"
    else:
        c_code = "\033[90m"  # Grey / Dim
        badge_sym = "⚪"

    c_cyan = "\033[96m"
    c_magenta = "\033[95m"
    c_yellow = "\033[93m"
    c_green = "\033[92m"

    tier = eval_res.get("fallback_tier", "TIER_1_FASTMOSS")
    tier_tag = f" {ANSI_DIM}(FastMoss){ANSI_RESET}" if tier == "TIER_1_FASTMOSS" else f" {ANSI_DIM}(Native E-com){ANSI_RESET}"

    card = f"""
┌────────────────────────────────────────────────────────────────────────────────────────┐
│  {c_code}{ANSI_BOLD}{badge_sym} {badge:>9}{ANSI_RESET}  {name:<56} │
│  Rating: {c_yellow}{star}★{ANSI_RESET}  |  Đã bán: {c_cyan}{sold}{ANSI_RESET}  |  Velocity: {c_code}{v_arrow} {v:.2f}x{ANSI_RESET}  |  Điểm Win: {ANSI_BOLD}{score}/100{ANSI_RESET}{tier_tag}   │
├──────────────────┬──────────────────┬──────────────────┬───────────────────────────────┤
│  Đơn 30n:        │  GMV 30n:        │  Video mới 30n:  │  Hoa hồng (% / Đơn):          │
│  {ANSI_BOLD}{orders_30d} {orders_arrow}{ANSI_RESET}            │  {ANSI_BOLD}{gmv_30d}{ANSI_RESET}            │  {ANSI_BOLD}{vid_pct}{ANSI_RESET}            │  {ANSI_BOLD}{comm_pct}{ANSI_RESET} ({c_green}{payout}{ANSI_RESET})                  │
├──────────────────┼──────────────────┼──────────────────┼───────────────────────────────┤
│  Xu hướng đơn:   │  Phụ thuộc Ads:  │  Trend Video:    │  Chính sách:                  │
│  {c_cyan}{trend_orders_spark}{ANSI_RESET}             │  {eval_res['ad_spending']['ad_dependency']:<16} │  {c_magenta}{trend_video_spark}{ANSI_RESET}           │  {eval_res['policy_guard']['policy_risk_level']:<15}      │
├──────────────────┴──────────────────┴──────────────────┴───────────────────────────────┤
│  💡 {ANSI_BOLD}Nhận định:{ANSI_RESET} {insight:<70} │
│  🎬 {ANSI_BOLD}Góc Hook:{ANSI_RESET} {hook:<70} │
└────────────────────────────────────────────────────────────────────────────────────────┘
"""
    return card.strip()

def export_opportunity_json(eval_res: Dict[str, Any], indent: int = 2) -> str:
    """Exports structured evaluation JSON."""
    return json.dumps(eval_res, ensure_ascii=False, indent=indent)

def export_opportunity_markdown(eval_res: Dict[str, Any]) -> str:
    """Exports clean Markdown table summary."""
    badge = eval_res["badge"]
    return f"""### 🌟 Đánh giá Cơ hội Sản phẩm: {eval_res['product_name']}

- **Trạng thái:** `{badge}` (Điểm Cơ hội: **{eval_res['opportunity_score']}/100**)
- **Tốc độ Tăng trưởng:** `{eval_res['velocity_ratio']}x`
- **Đơn 30 ngày:** `{eval_res['orders_30d']:,}` | **GMV 30 ngày:** `{format_currency_short(eval_res['gmv_30d_vnd'])}`
- **Tỷ lệ Video mới 30 ngày:** `{int(eval_res['new_videos_ratio_30d'] * 100)}%`
- **Hoa hồng:** `{eval_res['commission_rate_pct']}%` (~ `{format_currency_short(eval_res['payout_per_unit_vnd'])}`/đơn)
- **Đánh giá Quảng cáo:** `{eval_res['ad_spending']['ad_dependency']}` ({eval_res['ad_spending']['description']})
- **An toàn Chính sách:** `{eval_res['policy_guard']['policy_risk_level']}` ({eval_res['policy_guard']['recommendation']})
- **💡 Nhận định Thị trường:** *{eval_res['market_insight']}*
- **🎬 Gợi ý Kịch bản Video Hook:** *"{eval_res['suggested_hook_line']}"*
"""
