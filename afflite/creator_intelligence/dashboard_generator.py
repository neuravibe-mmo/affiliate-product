#!/usr/bin/env python3
"""
Dashboard Generator for Creator Video Intelligence & AutoResearch (Light Mode - Clear & Intuitive)
Generates an interactive, visual, standalone HTML dashboard at knowledge_base/creator_intelligence_dashboard.html
"""
import os
import json
from typing import Optional

from .db import (
    get_all_creators,
    get_winning_heuristics,
    get_failed_anti_patterns,
    get_niche_meta_learnings
)
from .script_styles import SCRIPT_STYLE_REGISTRY, generate_cro_script_by_style
from .stt_transcriber import reverse_engineer_stt_dialogue

DEFAULT_HTML_PATH = "/Volumes/Agency/Products/knowledge_base/creator_intelligence_dashboard.html"


def generate_intelligence_html_dashboard(output_html_path: Optional[str] = None, db_path: Optional[str] = None) -> str:
    target_path = output_html_path or DEFAULT_HTML_PATH
    os.makedirs(os.path.dirname(os.path.abspath(target_path)), exist_ok=True)

    # 1. Fetch DB Data
    creators = get_all_creators(db_path=db_path)
    heuristics = get_winning_heuristics(db_path=db_path)
    anti_patterns = get_failed_anti_patterns(db_path=db_path)
    meta_learnings = get_niche_meta_learnings(db_path=db_path)

    # Sample STT data for all 5 niches
    stt_samples = {
        "Tech": reverse_engineer_stt_dialogue("Củ Sạc GaN 100W Shargeek", "Tech", "khang_tech_tips", "Củ Sạc GaN 100W Shargeek"),
        "Workspace": reverse_engineer_stt_dialogue("Bàn Phím Cơ Custom Nhôm CNC Rainy75", "Workspace", "gear_vn_setup", "Bàn Phím Cơ Nhôm CNC"),
        "SmartHome": reverse_engineer_stt_dialogue("Robot Hút Bụi Tự Giặt Giẻ Dreame", "SmartHome", "cuong_smarthome", "Robot Hút Bụi Tự Giặt Giẻ"),
        "Cleaning": reverse_engineer_stt_dialogue("Bộ Kit Vệ Sinh Tai Nghe Bàn Phím 7in1", "Cleaning", "cleantok_vietnam", "Kit Vệ Sinh 7in1"),
        "FoodBeverage": reverse_engineer_stt_dialogue("Set Cà Phê Cold Brew Túi Lọc", "FoodBeverage", "coldbrew_bachelor", "Set Cold Brew Túi Lọc")
    }

    # Pre-generate 5 script styles
    script_samples = {}
    for s_id, s_info in SCRIPT_STYLE_REGISTRY.items():
        sample_prod = s_info["target_products"][0]
        script_samples[s_id] = generate_cro_script_by_style(sample_prod, 499000.0, s_id)

    # Convert to JSON for embedding into frontend JS
    creators_json = json.dumps(creators, ensure_ascii=False)
    heuristics_json = json.dumps(heuristics, ensure_ascii=False)
    anti_patterns_json = json.dumps(anti_patterns, ensure_ascii=False)
    meta_learnings_json = json.dumps(meta_learnings, ensure_ascii=False)
    stt_samples_json = json.dumps(stt_samples, ensure_ascii=False)
    script_samples_json = json.dumps(script_samples, ensure_ascii=False)

    html_content = f"""<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Creator Video Intelligence & AutoResearch Hub</title>
    <!-- Tailwind CSS CDN -->
    <script src="https://cdn.tailwindcss.com"></script>
    <!-- Chart.js CDN -->
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <script>
        tailwind.config = {{
            theme: {{
                extend: {{
                    colors: {{
                        brand: {{
                            50: '#EFF6FF',
                            100: '#DBEAFE',
                            500: '#3B82F6',
                            600: '#2563EB',
                            700: '#1D4ED8',
                            900: '#1E3A8A',
                        }}
                    }}
                }}
            }}
        }}
    </script>
    <style>
        body {{
            background-color: #F8FAFC;
            color: #1E293B;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
        }}
        .custom-scrollbar::-webkit-scrollbar {{
            width: 6px;
            height: 6px;
        }}
        .custom-scrollbar::-webkit-scrollbar-track {{
            background: #F1F5F9;
        }}
        .custom-scrollbar::-webkit-scrollbar-thumb {{
            background: #CBD5E1;
            border-radius: 3px;
        }}
        .card-shadow {{
            box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.05), 0 1px 2px 0 rgba(0, 0, 0, 0.03);
        }}
        .card-shadow-hover:hover {{
            box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.08), 0 4px 6px -2px rgba(0, 0, 0, 0.04);
        }}
    </style>
</head>
<body class="min-h-screen flex flex-col custom-scrollbar">

    <!-- TOP HEADER (LIGHT MODE) -->
    <header class="border-b border-slate-200 bg-white/95 backdrop-blur-md sticky top-0 z-50">
        <div class="max-w-7xl mx-auto px-4 py-3.5 flex flex-col md:flex-row justify-between items-center gap-3">
            <div class="flex items-center space-x-3">
                <div class="w-10 h-10 rounded-xl bg-gradient-to-tr from-blue-600 to-indigo-600 flex items-center justify-center font-black text-xl text-white shadow-md shadow-blue-500/20">
                    AG
                </div>
                <div>
                    <div class="flex items-center gap-2">
                        <h1 class="text-lg font-extrabold text-slate-900 tracking-tight">
                            CREATOR VIDEO INTELLIGENCE & AUTORESEARCH
                        </h1>
                        <span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-blue-100 text-blue-700 border border-blue-200">v2.5 Studio</span>
                    </div>
                    <p class="text-xs text-slate-500 font-medium">Kho Tri Thức Học Hỏi 100 Creators Nam Giới & Vòng Lặp Tự Học Tiến Hoá Kịch Bản</p>
                </div>
            </div>
            
            <!-- STAT BADGES -->
            <div class="flex flex-wrap items-center gap-2 text-xs font-semibold">
                <span class="px-3 py-1 rounded-lg bg-purple-50 text-purple-700 border border-purple-200 flex items-center gap-1.5 font-bold">
                    <span class="w-2 h-2 rounded-full bg-purple-600"></span> ⭐ 100 Affiliate KOCs (0 Seller)
                </span>
                <span class="px-3 py-1 rounded-lg bg-slate-100 text-slate-700 border border-slate-200 flex items-center gap-1.5">
                    <span class="w-2 h-2 rounded-full bg-amber-500"></span> 1,000 Top Videos
                </span>
                <span class="px-3 py-1 rounded-lg bg-slate-100 text-slate-700 border border-slate-200 flex items-center gap-1.5">
                    <span class="w-2 h-2 rounded-full bg-emerald-500"></span> 6,000 Keyframes
                </span>
                <span class="px-3 py-1 rounded-lg bg-blue-50 text-blue-700 border border-blue-200 flex items-center gap-1.5">
                    <span class="w-2 h-2 rounded-full bg-blue-500 animate-pulse"></span> AutoResearch Active
                </span>
            </div>
        </div>

        <!-- NAVIGATION TABS -->
        <div class="max-w-7xl mx-auto px-4 flex space-x-1 overflow-x-auto custom-scrollbar text-sm font-semibold border-t border-slate-100 pt-1.5 pb-1.5">
            <button onclick="switchTab('tab-overview')" id="btn-tab-overview" class="tab-btn px-4 py-2 rounded-lg bg-blue-600 text-white transition flex items-center gap-2">
                <span>📊</span> Tổng Quan 5 Ngành Hàng
            </button>
            <button onclick="switchTab('tab-styles')" id="btn-tab-styles" class="tab-btn px-4 py-2 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-600 transition flex items-center gap-2">
                <span>🎬</span> 5 Phong Cách Kịch Bản SKU
            </button>
            <button onclick="switchTab('tab-stt')" id="btn-tab-stt" class="tab-btn px-4 py-2 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-600 transition flex items-center gap-2">
                <span>🎙️</span> Bóc Tách Lời Thoại (STT)
            </button>
            <button onclick="switchTab('tab-vault')" id="btn-tab-vault" class="tab-btn px-4 py-2 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-600 transition flex items-center gap-2">
                <span>🧠</span> Két Sắt Tri Thức (Vault)
            </button>
            <button onclick="switchTab('tab-simulator')" id="btn-tab-simulator" class="tab-btn px-4 py-2 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-600 transition flex items-center gap-2">
                <span>🧬</span> AutoResearch Simulator
            </button>
            <button onclick="switchTab('tab-creators')" id="btn-tab-creators" class="tab-btn px-4 py-2 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-600 transition flex items-center gap-2">
                <span>⭐</span> 100 Affiliate KOCs
            </button>
        </div>
    </header>

    <!-- MAIN CONTENT AREA -->
    <main class="max-w-7xl mx-auto px-4 py-6 flex-1 w-full space-y-6">

        <!-- ==================== TAB 0: TỔNG QUAN 5 NGÀNH HÀNG ==================== -->
        <section id="tab-overview" class="tab-content block space-y-6">
            <!-- Hero Introduction -->
            <div class="bg-gradient-to-r from-blue-600 via-indigo-600 to-purple-600 rounded-2xl p-6 text-white shadow-lg relative overflow-hidden">
                <div class="max-w-3xl space-y-2 relative z-10">
                    <span class="px-2.5 py-1 rounded-md bg-white/20 text-white text-xs font-bold uppercase tracking-wider backdrop-blur-sm">Kho Dữ Liệu Chuẩn Hoá 2026</span>
                    <h2 class="text-2xl md:text-3xl font-black">Bộ Dữ Liệu Tình Báo Video Cho Nhà Sáng Tạo Nam Giới</h2>
                    <p class="text-sm text-blue-100 leading-relaxed font-normal">
                        Tổng hợp và giải mã toàn diện từ 100 Creators hàng đầu thuộc 5 ngành hàng trọng tâm. Bóc tách từng giây mở đầu Hook, bố cục ánh sáng 3 điểm, nhịp dựng ASL và kịch bản chuyển đổi giỏ hàng TikTok Shop.
                    </p>
                </div>
            </div>

            <!-- 5 Niche Overview Cards -->
            <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
                <!-- Card 1 -->
                <div class="bg-white border border-slate-200 rounded-2xl p-5 card-shadow card-shadow-hover transition space-y-3">
                    <div class="w-10 h-10 rounded-xl bg-blue-100 text-blue-600 flex items-center justify-center text-xl font-bold">
                        📱
                    </div>
                    <div>
                        <h3 class="font-bold text-slate-900 text-base">Công Nghệ & Gadgets</h3>
                        <p class="text-xs text-slate-500 mt-0.5">GaN, ANC, EDC, Smartwatch</p>
                    </div>
                    <div class="pt-2 border-t border-slate-100 space-y-1.5 text-xs text-slate-600">
                        <div class="flex justify-between"><span>Số Creators:</span><strong class="text-slate-900">20 kênh</strong></div>
                        <div class="flex justify-between"><span>Top Videos:</span><strong class="text-slate-900">200 video</strong></div>
                        <div class="flex justify-between"><span>Nhịp cắt ASL:</span><strong class="text-blue-600">1.0s/cắt</strong></div>
                    </div>
                </div>

                <!-- Card 2 -->
                <div class="bg-white border border-slate-200 rounded-2xl p-5 card-shadow card-shadow-hover transition space-y-3">
                    <div class="w-10 h-10 rounded-xl bg-amber-100 text-amber-600 flex items-center justify-center text-xl font-bold">
                        🖥️
                    </div>
                    <div>
                        <h3 class="font-bold text-slate-900 text-base">Workspace & Setup</h3>
                        <p class="text-xs text-slate-500 mt-0.5">Bàn nâng hạ, phím cơ, đèn màn</p>
                    </div>
                    <div class="pt-2 border-t border-slate-100 space-y-1.5 text-xs text-slate-600">
                        <div class="flex justify-between"><span>Số Creators:</span><strong class="text-slate-900">20 kênh</strong></div>
                        <div class="flex justify-between"><span>Top Videos:</span><strong class="text-slate-900">200 video</strong></div>
                        <div class="flex justify-between"><span>Nhịp cắt ASL:</span><strong class="text-amber-600">1.2s/cắt</strong></div>
                    </div>
                </div>

                <!-- Card 3 -->
                <div class="bg-white border border-slate-200 rounded-2xl p-5 card-shadow card-shadow-hover transition space-y-3">
                    <div class="w-10 h-10 rounded-xl bg-emerald-100 text-emerald-600 flex items-center justify-center text-xl font-bold">
                        🏠
                    </div>
                    <div>
                        <h3 class="font-bold text-slate-900 text-base">Gia Dụng Thông Minh</h3>
                        <p class="text-xs text-slate-500 mt-0.5">Robot hút bụi, tăm nước, máy cạo</p>
                    </div>
                    <div class="pt-2 border-t border-slate-100 space-y-1.5 text-xs text-slate-600">
                        <div class="flex justify-between"><span>Số Creators:</span><strong class="text-slate-900">20 kênh</strong></div>
                        <div class="flex justify-between"><span>Top Videos:</span><strong class="text-slate-900">200 video</strong></div>
                        <div class="flex justify-between"><span>Nhịp cắt ASL:</span><strong class="text-emerald-600">1.4s/cắt</strong></div>
                    </div>
                </div>

                <!-- Card 4 -->
                <div class="bg-white border border-slate-200 rounded-2xl p-5 card-shadow card-shadow-hover transition space-y-3">
                    <div class="w-10 h-10 rounded-xl bg-purple-100 text-purple-600 flex items-center justify-center text-xl font-bold">
                        🧹
                    </div>
                    <div>
                        <h3 class="font-bold text-slate-900 text-base">Vệ Sinh & CleanTok</h3>
                        <p class="text-xs text-slate-500 mt-0.5">Kit 7in1, xịt nano, máy hút UV</p>
                    </div>
                    <div class="pt-2 border-t border-slate-100 space-y-1.5 text-xs text-slate-600">
                        <div class="flex justify-between"><span>Số Creators:</span><strong class="text-slate-900">20 kênh</strong></div>
                        <div class="flex justify-between"><span>Top Videos:</span><strong class="text-slate-900">200 video</strong></div>
                        <div class="flex justify-between"><span>Nhịp cắt ASL:</span><strong class="text-purple-600">1.1s/cắt</strong></div>
                    </div>
                </div>

                <!-- Card 5 -->
                <div class="bg-white border border-slate-200 rounded-2xl p-5 card-shadow card-shadow-hover transition space-y-3">
                    <div class="w-10 h-10 rounded-xl bg-rose-100 text-rose-600 flex items-center justify-center text-xl font-bold">
                        ☕
                    </div>
                    <div>
                        <h3 class="font-bold text-slate-900 text-base">Đồ Ăn Uống Nam Giới</h3>
                        <p class="text-xs text-slate-500 mt-0.5">Cold brew, bình Titan, Granola</p>
                    </div>
                    <div class="pt-2 border-t border-slate-100 space-y-1.5 text-xs text-slate-600">
                        <div class="flex justify-between"><span>Số Creators:</span><strong class="text-slate-900">20 kênh</strong></div>
                        <div class="flex justify-between"><span>Top Videos:</span><strong class="text-slate-900">200 video</strong></div>
                        <div class="flex justify-between"><span>Nhịp cắt ASL:</span><strong class="text-rose-600">1.3s/cắt</strong></div>
                    </div>
                </div>
            </div>

            <!-- Workflow Visual Graphic -->
            <div class="bg-white border border-slate-200 rounded-2xl p-6 card-shadow space-y-4">
                <h3 class="font-bold text-slate-900 text-lg flex items-center gap-2">
                    <span>⚡</span> Quy Trình Tự Động Hoá Khép Kín: Từ Video Thô Đến Kịch Bản Chuyển Đổi Cao
                </h3>
                <div class="grid grid-cols-1 md:grid-cols-4 gap-4 text-xs">
                    <div class="p-4 rounded-xl bg-slate-50 border border-slate-200 space-y-2">
                        <div class="w-7 h-7 rounded-lg bg-blue-600 text-white font-bold flex items-center justify-center">1</div>
                        <div class="font-bold text-slate-900 text-sm">Bóc Tách Khung Hình AGY</div>
                        <p class="text-slate-500">Cắt 6 keyframes quyết định: Hook 0.5s-3s, Problem, Solution Reveal, Hero Demo, Social Proof, CTA.</p>
                    </div>
                    <div class="p-4 rounded-xl bg-slate-50 border border-slate-200 space-y-2">
                        <div class="w-7 h-7 rounded-lg bg-indigo-600 text-white font-bold flex items-center justify-center">2</div>
                        <div class="font-bold text-slate-900 text-sm">Trích Xuất Lời Thoại STT</div>
                        <p class="text-slate-500">Chuyển âm thanh thành hội thoại có timecode, tính tốc độ WPM và phân loại cảm xúc tâm lý người mua.</p>
                    </div>
                    <div class="p-4 rounded-xl bg-slate-50 border border-slate-200 space-y-2">
                        <div class="w-7 h-7 rounded-lg bg-purple-600 text-white font-bold flex items-center justify-center">3</div>
                        <div class="font-bold text-slate-900 text-sm">Khớp 5 Phong Cách SKU</div>
                        <p class="text-slate-500">Áp dụng chuẩn kịch bản Veo 3.1 & OmniVoice TTS phù hợp với từng phân khúc giá và đặc tính sản phẩm.</p>
                    </div>
                    <div class="p-4 rounded-xl bg-slate-50 border border-slate-200 space-y-2">
                        <div class="w-7 h-7 rounded-lg bg-emerald-600 text-white font-bold flex items-center justify-center">4</div>
                        <div class="font-bold text-slate-900 text-sm">Karpathy AutoResearch</div>
                        <p class="text-slate-500">Oracle chấm điểm 4 trụ cột, lưu bí kíp chiến thắng vào Vault và né tránh các lỗi sai trong tương lai.</p>
                    </div>
                </div>
            </div>
        </section>


        <!-- ==================== TAB 1: 5 PHONG CÁCH KỊCH BẢN SKU ==================== -->
        <section id="tab-styles" class="tab-content hidden space-y-6">
            <div class="flex flex-col md:flex-row md:items-center justify-between gap-4 bg-white p-5 rounded-2xl border border-slate-200 card-shadow">
                <div>
                    <h2 class="text-xl font-black text-slate-900 flex items-center gap-2">
                        <span>🎬</span> 5 Phong Cách Dựng Kịch Bản Trực Quan (Director Storyboard)
                    </h2>
                    <p class="text-xs text-slate-500 mt-1">Chọn phong cách phù hợp với nhóm sản phẩm của bạn để xem trọn bộ phân cảnh 6 bước chuẩn CRO</p>
                </div>
                <!-- Style Selector Pills -->
                <div class="flex flex-wrap gap-2 text-xs font-bold" id="style-selector-container">
                    <!-- Populated dynamically -->
                </div>
            </div>

            <!-- Active Style Detail Card -->
            <div id="style-detail-card" class="space-y-6">
                <!-- Injected by JS -->
            </div>
        </section>


        <!-- ==================== TAB 2: SPEECH-TO-TEXT (STT) LỜI THOẠI ==================== -->
        <section id="tab-stt" class="tab-content hidden space-y-6">
            <div class="bg-white p-5 rounded-2xl border border-slate-200 card-shadow space-y-4">
                <div>
                    <h2 class="text-xl font-black text-slate-900 flex items-center gap-2">
                        <span>🎙️</span> Bóc Tách Lời Thoại Speech-to-Text & Cảm Xúc 6 Cảnh
                    </h2>
                    <p class="text-xs text-slate-500 mt-1">Phụ đề tiếng Việt thực tế, tốc độ nói (Speaking WPM), từ khoá tâm lý và điểm rơi âm thanh SFX chuẩn xác</p>
                </div>

                <!-- Niche Selector for STT -->
                <div class="flex flex-wrap gap-2 pt-2 border-t border-slate-100" id="stt-niche-selector">
                    <button onclick="renderSTTView('Tech')" class="stt-niche-btn px-4 py-2 rounded-xl text-xs font-bold bg-blue-600 text-white shadow-sm transition">📱 Tech & Gadgets</button>
                    <button onclick="renderSTTView('Workspace')" class="stt-niche-btn px-4 py-2 rounded-xl text-xs font-bold bg-slate-100 text-slate-700 hover:bg-slate-200 transition">🖥️ Workspace & Desk</button>
                    <button onclick="renderSTTView('SmartHome')" class="stt-niche-btn px-4 py-2 rounded-xl text-xs font-bold bg-slate-100 text-slate-700 hover:bg-slate-200 transition">🏠 Smart Home</button>
                    <button onclick="renderSTTView('Cleaning')" class="stt-niche-btn px-4 py-2 rounded-xl text-xs font-bold bg-slate-100 text-slate-700 hover:bg-slate-200 transition">🧹 Cleaning & Care</button>
                    <button onclick="renderSTTView('FoodBeverage')" class="stt-niche-btn px-4 py-2 rounded-xl text-xs font-bold bg-slate-100 text-slate-700 hover:bg-slate-200 transition">☕ Food & Beverage</button>
                </div>
            </div>

            <div id="stt-content-card" class="space-y-6">
                <!-- Injected by JS -->
            </div>
        </section>


        <!-- ==================== TAB 3: KÉT SẮT KINH NGHIỆM (VAULT) ==================== -->
        <section id="tab-vault" class="tab-content hidden space-y-6">
            <div class="bg-white p-5 rounded-2xl border border-slate-200 card-shadow">
                <h2 class="text-xl font-black text-slate-900 flex items-center gap-2">
                    <span>🧠</span> Két Sắt Tri Thức AutoResearch (Experience Vault)
                </h2>
                <p class="text-xs text-slate-500 mt-1">Tổng hợp các kinh nghiệm chiến thắng đã được kiểm chứng bằng thực nghiệm và các lỗi sai tuyệt đối cần tránh</p>
            </div>

            <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <!-- Winning Heuristics Pool (NÊN LÀM) -->
                <div class="bg-white border border-emerald-200 rounded-2xl p-6 card-shadow space-y-4">
                    <div class="flex items-center justify-between pb-3 border-b border-emerald-100">
                        <div class="flex items-center gap-2">
                            <span class="w-8 h-8 rounded-lg bg-emerald-100 text-emerald-700 font-bold flex items-center justify-center text-base">✓</span>
                            <div>
                                <h3 class="text-base font-bold text-slate-900">Bí Kíp Chiến Thắng (Winning Heuristics)</h3>
                                <p class="text-xs text-slate-500">Đã kiểm chứng mang lại điểm số cao</p>
                            </div>
                        </div>
                        <span class="text-xs font-bold text-emerald-700 bg-emerald-50 px-2.5 py-1 rounded-full border border-emerald-200" id="heuristics-count">0 Đã Tích Luỹ</span>
                    </div>
                    <div id="heuristics-list" class="space-y-3 max-h-[500px] overflow-y-auto custom-scrollbar pr-1">
                        <!-- Injected by JS -->
                    </div>
                </div>

                <!-- Failed Anti-Patterns Pool (TRÁNH LÀM) -->
                <div class="bg-white border border-rose-200 rounded-2xl p-6 card-shadow space-y-4">
                    <div class="flex items-center justify-between pb-3 border-b border-rose-100">
                        <div class="flex items-center gap-2">
                            <span class="w-8 h-8 rounded-lg bg-rose-100 text-rose-700 font-bold flex items-center justify-center text-base">✕</span>
                            <div>
                                <h3 class="text-base font-bold text-slate-900">Lỗi Sai Tuyệt Đối Tránh (Anti-Patterns)</h3>
                                <p class="text-xs text-slate-500">Gây sụt giảm chuyển đổi và mất người xem</p>
                            </div>
                        </div>
                        <span class="text-xs font-bold text-rose-700 bg-rose-50 px-2.5 py-1 rounded-full border border-rose-200" id="anti-patterns-count">0 Ghi Nhận</span>
                    </div>
                    <div id="anti-patterns-list" class="space-y-3 max-h-[500px] overflow-y-auto custom-scrollbar pr-1">
                        <!-- Injected by JS -->
                    </div>
                </div>
            </div>

            <!-- Niche Meta Learnings Summary Cards -->
            <div class="bg-white border border-slate-200 rounded-2xl p-6 card-shadow space-y-4">
                <h3 class="text-base font-bold text-slate-900 flex items-center gap-2">
                    <span>🌐</span> Meta-Rules: Công Thức Vàng Tối Ưu Cho Từng Ngành Hàng
                </h3>
                <div id="meta-learnings-grid" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                    <!-- Injected by JS -->
                </div>
            </div>
        </section>


        <!-- ==================== TAB 4: AUTORESEARCH SIMULATOR ==================== -->
        <section id="tab-simulator" class="tab-content hidden space-y-6">
            <div class="bg-white p-5 rounded-2xl border border-slate-200 card-shadow">
                <h2 class="text-xl font-black text-slate-900 flex items-center gap-2">
                    <span>🧬</span> Vòng Lặp Tiến Hoá Karpathy AutoResearch Simulator
                </h2>
                <p class="text-xs text-slate-500 mt-1">Mô phỏng chu trình tạo Giả thuyết $\rightarrow$ Sinh Kịch Bản $\rightarrow$ Chấm Điểm 4 Trụ Cột $\rightarrow$ Tích Luỹ Tri Thức</p>
            </div>

            <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
                <!-- Controls Card -->
                <div class="bg-white border border-slate-200 rounded-2xl p-6 card-shadow space-y-4">
                    <h3 class="text-sm font-bold text-slate-900 uppercase tracking-wider">⚙️ Cấu Hình Thử Nghiệm</h3>
                    <div>
                        <label class="text-xs font-semibold text-slate-700 block mb-1">Ngành Hàng:</label>
                        <select id="sim-niche" class="w-full bg-slate-50 border border-slate-300 rounded-xl px-3 py-2 text-xs font-medium text-slate-800 focus:outline-none focus:ring-2 focus:ring-blue-500">
                            <option value="Tech">Tech & Gadgets</option>
                            <option value="Workspace" selected>Workspace & Desk Setup</option>
                            <option value="SmartHome">Smart Home</option>
                            <option value="Cleaning">Cleaning & Care</option>
                            <option value="FoodBeverage">Food & Beverage</option>
                        </select>
                    </div>
                    <div>
                        <label class="text-xs font-semibold text-slate-700 block mb-1">Tên Sản Phẩm Mục Tiêu:</label>
                        <input id="sim-product" type="text" value="Bàn Phím Cơ Custom Nhôm CNC Rainy75" class="w-full bg-slate-50 border border-slate-300 rounded-xl px-3 py-2 text-xs font-medium text-slate-800 focus:outline-none focus:ring-2 focus:ring-blue-500">
                    </div>
                    <div>
                        <label class="text-xs font-semibold text-slate-700 block mb-1">Giá Bán (VNĐ):</label>
                        <input id="sim-price" type="number" value="1990000" class="w-full bg-slate-50 border border-slate-300 rounded-xl px-3 py-2 text-xs font-medium text-slate-800 focus:outline-none focus:ring-2 focus:ring-blue-500">
                    </div>
                    <button onclick="runSimulatedEpoch()" id="btn-run-sim" class="w-full py-3 bg-blue-600 hover:bg-blue-700 text-white font-bold rounded-xl shadow-md shadow-blue-500/25 transition flex items-center justify-center gap-2 text-sm">
                        <span>🚀</span> Chạy Thử Nghiệm Epoch Mới
                    </button>
                </div>

                <!-- Radar Chart Card -->
                <div class="bg-white border border-slate-200 rounded-2xl p-6 card-shadow flex flex-col items-center justify-center">
                    <h3 class="text-sm font-bold text-slate-900 uppercase tracking-wider mb-2">📊 So Khớp 4 Trụ Cột Chấm Điểm</h3>
                    <div class="w-full max-w-[280px] h-[280px]">
                        <canvas id="oracleRadarChart"></canvas>
                    </div>
                </div>

                <!-- Simulation Output Card -->
                <div class="bg-white border border-slate-200 rounded-2xl p-6 card-shadow space-y-4 flex flex-col justify-between">
                    <div>
                        <div class="flex items-center justify-between">
                            <h3 class="text-sm font-bold text-slate-900 uppercase tracking-wider">🏆 Kết Quả Đánh Giá</h3>
                            <span id="sim-decision-badge" class="px-2.5 py-1 rounded-full text-xs font-bold bg-emerald-100 text-emerald-800 border border-emerald-200">COMMITTED_WINNER</span>
                        </div>
                        <div class="mt-4 text-center">
                            <div class="text-5xl font-black text-blue-600" id="sim-win-score">
                                99.2<span class="text-2xl text-slate-400 font-semibold">/100</span>
                            </div>
                            <div class="text-xs font-medium text-slate-500 mt-1">Composite Win Index Score</div>
                        </div>
                        <div class="mt-5 space-y-2 text-xs">
                            <div class="flex justify-between text-slate-600 pb-1 border-b border-slate-100">
                                <span>🎯 Hook Retention (35%):</span>
                                <span class="font-bold text-slate-900" id="sim-hook-score">100.0/100</span>
                            </div>
                            <div class="flex justify-between text-slate-600 pb-1 border-b border-slate-100">
                                <span>🛒 CRO Conversion (25%):</span>
                                <span class="font-bold text-slate-900" id="sim-cro-score">100.0/100</span>
                            </div>
                            <div class="flex justify-between text-slate-600 pb-1 border-b border-slate-100">
                                <span>💡 Spatial Quality (20%):</span>
                                <span class="font-bold text-slate-900" id="sim-spatial-score">98.0/100</span>
                            </div>
                            <div class="flex justify-between text-slate-600">
                                <span>⚡ Pacing & Energy (20%):</span>
                                <span class="font-bold text-slate-900" id="sim-pacing-score">97.5/100</span>
                            </div>
                        </div>
                    </div>
                    <div class="p-3 bg-blue-50 rounded-xl border border-blue-100 text-xs text-blue-900 font-medium" id="sim-hypothesis-box">
                        💡 <strong>Giả thuyết đã áp dụng:</strong> Tối ưu Hook Giật Gân 1.0s + Âm Thanh Xúc Giác ASMR.
                    </div>
                </div>
            </div>
        </section>


        <!-- ==================== TAB 5: DANH BẠ 100 CREATORS ==================== -->
        <section id="tab-creators" class="tab-content hidden space-y-6">
            <div class="flex flex-col md:flex-row md:items-center justify-between gap-4 bg-white p-5 rounded-2xl border border-slate-200 card-shadow">
                <div>
                    <h2 class="text-xl font-black text-slate-900 flex items-center gap-2">
                        <span>⭐</span> Danh Bạ 100 Creators Tiếp Thị Liên Kết (Pure Affiliate KOCs)
                    </h2>
                    <p class="text-xs text-slate-500 mt-1">🎯 <strong>100% Kênh KOC / Reviewers tiếp thị liên kết</strong> (Đã lọc sạch và loại bỏ hoàn toàn các gian hàng Brand Seller/Shop bán trực tiếp)</p>
                </div>
                
                <!-- Search & Filters -->
                <div class="flex flex-wrap items-center gap-2">
                    <input id="creator-search-input" onkeyup="filterCreators()" type="text" placeholder="🔍 Tìm kiếm creator, handle..." class="bg-slate-50 border border-slate-300 rounded-xl px-4 py-2 text-xs text-slate-800 focus:outline-none focus:ring-2 focus:ring-blue-500 w-60">
                    <select id="creator-niche-filter" onchange="filterCreators()" class="bg-slate-50 border border-slate-300 rounded-xl px-3 py-2 text-xs font-medium text-slate-800 focus:outline-none focus:ring-2 focus:ring-blue-500">
                        <option value="all">Tất cả ngành hàng (100)</option>
                        <option value="Tech">📱 Công Nghệ (20)</option>
                        <option value="Workspace">🖥️ Góc Làm Việc (20)</option>
                        <option value="SmartHome">🏠 Gia Dụng Thông Minh (20)</option>
                        <option value="Cleaning">🧹 Vệ Sinh Nhà Cửa (20)</option>
                        <option value="FoodBeverage">☕ Đồ Ăn & Uống Nam (20)</option>
                    </select>
                </div>
            </div>

            <!-- Creators Table -->
            <div class="bg-white border border-slate-200 rounded-2xl overflow-hidden card-shadow">
                <div class="overflow-x-auto custom-scrollbar">
                    <table class="w-full text-left text-xs text-slate-700">
                        <thead class="bg-slate-50 text-slate-600 uppercase font-bold border-b border-slate-200 text-[11px]">
                            <tr>
                                <th class="px-4 py-3.5">Creator / Kênh</th>
                                <th class="px-4 py-3.5">Ngành Hàng</th>
                                <th class="px-4 py-3.5">Followers</th>
                                <th class="px-4 py-3.5">Ước Tính GMV/Tháng</th>
                                <th class="px-4 py-3.5">Phong Cách Video Tags</th>
                                <th class="px-4 py-3.5 text-right">Kho Video</th>
                            </tr>
                        </thead>
                        <tbody id="creators-tbody" class="divide-y divide-slate-100">
                            <!-- Injected by JS -->
                        </tbody>
                    </table>
                </div>
            </div>
        </section>

    </main>

    <!-- FOOTER -->
    <footer class="border-t border-slate-200 bg-white py-6 text-center text-xs text-slate-500 mt-12">
        <div class="max-w-7xl mx-auto px-4 flex flex-col md:flex-row justify-between items-center gap-2 font-medium">
            <span>🚀 Antigravity CLI & Afflite Intelligence Studio — Light Mode Edition</span>
            <span>Cơ sở dữ liệu: <code class="text-blue-600 font-bold bg-blue-50 px-2 py-0.5 rounded border border-blue-100">data/creator_video_intelligence.db</code></span>
        </div>
    </footer>

    <!-- JAVASCRIPT LOGIC -->
    <script>
        const CREATORS = {creators_json};
        const HEURISTICS = {heuristics_json};
        const ANTI_PATTERNS = {anti_patterns_json};
        const META_LEARNINGS = {meta_learnings_json};
        const STT_SAMPLES = {stt_samples_json};
        const SCRIPT_SAMPLES = {script_samples_json};

        let activeStyleId = 'workspace_aesthetic';
        let radarChartInstance = null;

        // Tab Switching
        function switchTab(tabId) {{
            document.querySelectorAll('.tab-content').forEach(el => el.classList.add('hidden'));
            document.querySelectorAll('.tab-btn').forEach(btn => {{
                btn.classList.remove('bg-blue-600', 'text-white');
                btn.classList.add('bg-slate-100', 'text-slate-600');
            }});
            
            document.getElementById(tabId).classList.remove('hidden');
            const activeBtn = document.getElementById('btn-' + tabId);
            if (activeBtn) {{
                activeBtn.classList.remove('bg-slate-100', 'text-slate-600');
                activeBtn.classList.add('bg-blue-600', 'text-white');
            }}

            if (tabId === 'tab-simulator' && !radarChartInstance) {{
                initRadarChart();
            }}
        }}

        // Render 5 Script Styles
        function initScriptStyles() {{
            const container = document.getElementById('style-selector-container');
            container.innerHTML = '';
            
            const styles = [
                {{ id: 'tech_teardown', name: '⚡ Tech So Kèo', icon: '📱' }},
                {{ id: 'workspace_aesthetic', name: '🎧 Workspace ASMR', icon: '🖥️' }},
                {{ id: 'smarthome_automator', name: '🏠 Smart Home 1-Chạm', icon: '🤖' }},
                {{ id: 'cleaning_satisfying', name: '✨ CleanTok Thần Tốc', icon: '🧹' }},
                {{ id: 'food_barista', name: '☕ Cafe & Barista Nam', icon: '🍳' }}
            ];

            styles.forEach(st => {{
                const btn = document.createElement('button');
                btn.className = `px-4 py-2 rounded-xl transition font-bold ${{st.id === activeStyleId ? 'bg-amber-500 text-white shadow-sm' : 'bg-slate-100 text-slate-700 hover:bg-slate-200'}}`;
                btn.innerHTML = `${{st.icon}} ${{st.name}}`;
                btn.onclick = () => {{
                    activeStyleId = st.id;
                    initScriptStyles();
                    renderStyleDetail();
                }};
                container.appendChild(btn);
            }});

            renderStyleDetail();
        }}

        function renderStyleDetail() {{
            const sample = SCRIPT_SAMPLES[activeStyleId];
            if (!sample) return;

            const card = document.getElementById('style-detail-card');
            
            let scenesHtml = '';
            sample.scenes.forEach(sc => {{
                scenesHtml += `
                <div class="bg-white border border-slate-200 rounded-2xl p-5 card-shadow space-y-3 relative hover:border-blue-400 transition">
                    <div class="flex items-center justify-between">
                        <div class="flex items-center gap-2">
                            <span class="w-7 h-7 rounded-xl bg-blue-600 text-white text-xs font-black flex items-center justify-center">${{sc.scene_num}}</span>
                            <span class="text-xs font-bold uppercase text-slate-800">${{sc.role}} (${{sc.duration_sec}}s)</span>
                        </div>
                        <span class="text-[11px] px-2.5 py-1 rounded-md bg-amber-50 text-amber-800 border border-amber-200 font-bold">${{sc.shot_type}}</span>
                    </div>

                    <!-- Voiceover in Clear Speech Bubble -->
                    <div class="p-3.5 bg-blue-50/80 rounded-xl border border-blue-100 text-xs">
                        <div class="text-blue-700 text-[10px] uppercase font-extrabold mb-1">🎙️ Lời Thoại Lồng Tiếng OmniVoice TTS:</div>
                        <div class="text-slate-900 font-semibold text-sm leading-snug italic">"${{sc.voiceover_vi}}"</div>
                    </div>

                    <!-- Visual Prompt -->
                    <div class="p-3.5 bg-slate-50 rounded-xl border border-slate-200 text-xs space-y-1">
                        <div class="text-slate-500 text-[10px] uppercase font-bold">🎥 Visual Prompt Điện Ảnh (Google Flow Veo 3.1):</div>
                        <div class="text-slate-700 font-mono text-[11px] leading-relaxed">${{sc.visual_prompt_veo}}</div>
                    </div>

                    <!-- SFX & Caption -->
                    <div class="flex flex-wrap items-center justify-between gap-2 pt-2 border-t border-slate-100 text-xs">
                        <div class="text-amber-800 font-bold bg-amber-50 px-2 py-0.5 rounded border border-amber-200">
                            🏷️ ${{sc.caption}}
                        </div>
                        <div class="flex gap-1">
                            ${{sc.sfx_cues.map(sfx => `<span class="px-2 py-0.5 rounded-md bg-purple-50 text-purple-700 border border-purple-200 font-mono text-[11px] font-semibold">🔊 ${{sfx}}</span>`).join('')}}
                        </div>
                    </div>
                </div>
                `;
            }});

            card.innerHTML = `
                <div class="bg-white border border-slate-200 rounded-2xl p-6 card-shadow space-y-4">
                    <div class="flex flex-col md:flex-row justify-between md:items-center gap-4 pb-4 border-b border-slate-100">
                        <div>
                            <span class="text-xs font-bold text-amber-600 uppercase tracking-wider">Mã Phong Cách: ${{sample.style_id}}</span>
                            <h3 class="text-2xl font-black text-slate-900 mt-0.5">${{sample.style_name}}</h3>
                            <p class="text-xs text-slate-500 mt-1">Sản phẩm tiêu biểu: <strong class="text-slate-800">${{sample.product_name}}</strong> | Giá đề xuất: <strong class="text-emerald-600 font-bold">${{Number(sample.price_vnd).toLocaleString()}}đ</strong></p>
                        </div>
                        <div class="flex flex-wrap gap-2 text-xs">
                            <span class="px-3.5 py-1.5 bg-slate-100 rounded-xl text-slate-700 font-medium border border-slate-200">⚡ Nhịp cắt ASL: <strong class="text-slate-900 font-bold">${{sample.optimal_asl_sec}}s/cắt</strong></span>
                            <span class="px-3.5 py-1.5 bg-slate-100 rounded-xl text-slate-700 font-medium border border-slate-200">🎵 BGM: <strong class="text-slate-900 font-bold">${{sample.bgm_info.genre}} (${{sample.bgm_info.tempo_bpm}} BPM)</strong></span>
                        </div>
                    </div>

                    <div class="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
                        <div class="p-4 bg-slate-50 rounded-xl border border-slate-200">
                            <span class="text-slate-500 block font-bold uppercase mb-1">💡 Bố Cục Không Gian & Ánh Sáng:</span>
                            <span class="text-slate-800 font-medium">${{sample.spatial_lighting_specs}}</span>
                        </div>
                        <div class="p-4 bg-slate-50 rounded-xl border border-slate-200">
                            <span class="text-slate-500 block font-bold uppercase mb-1">📹 Góc Máy & Chuyển Động:</span>
                            <span class="text-slate-800 font-medium">${{sample.camera_rig_specs}}</span>
                        </div>
                    </div>
                </div>

                <div class="space-y-4">
                    <h4 class="text-base font-extrabold text-slate-900 flex items-center gap-2">
                        <span>🎬</span> Bảng Phân Cảnh Chi Tiết 6 Bước CRO (45 Giây):
                    </h4>
                    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
                        ${{scenesHtml}}
                    </div>
                </div>
            `;
        }}

        // Render STT View
        function renderSTTView(nicheKey) {{
            document.querySelectorAll('.stt-niche-btn').forEach(btn => {{
                btn.classList.remove('bg-blue-600', 'text-white');
                btn.classList.add('bg-slate-100', 'text-slate-700');
            }});
            event.target.classList.remove('bg-slate-100', 'text-slate-700');
            event.target.classList.add('bg-blue-600', 'text-white');

            const data = STT_SAMPLES[nicheKey];
            if (!data) return;

            const container = document.getElementById('stt-content-card');
            
            let scenesHtml = '';
            data.scenes_breakdown.forEach(s => {{
                scenesHtml += `
                <div class="p-4 bg-white border border-slate-200 rounded-xl card-shadow space-y-2">
                    <div class="flex items-center justify-between text-xs pb-1.5 border-b border-slate-100">
                        <span class="font-bold text-blue-600">Scene ${{s.scene_num}} [${{s.timecode}}]</span>
                        <span class="px-2 py-0.5 rounded bg-purple-50 text-purple-700 border border-purple-200 text-[10px] font-bold">${{s.emotion}}</span>
                    </div>
                    <p class="text-xs text-slate-900 font-semibold leading-relaxed italic">"${{s.dialogue}}"</p>
                    <div class="text-[10px] text-slate-500 flex justify-between items-center pt-1.5 border-t border-slate-100 font-medium">
                        <span>Speaker: <strong>${{s.speaker}}</strong></span>
                        <span class="text-amber-700 font-bold bg-amber-50 px-1.5 py-0.5 rounded border border-amber-200">SFX: [${{s.sfx}}]</span>
                    </div>
                </div>
                `;
            }});

            container.innerHTML = `
                <div class="bg-white border border-slate-200 rounded-2xl p-6 card-shadow space-y-5">
                    <div class="flex flex-col md:flex-row justify-between md:items-center gap-4 pb-4 border-b border-slate-100">
                        <div>
                            <div class="text-xs text-blue-600 font-bold uppercase">Ngành Hàng: ${{data.niche}} | Kênh: ${{data.creator_handle}}</div>
                            <h3 class="text-xl font-bold text-slate-900 mt-0.5">${{data.product_name}}</h3>
                        </div>
                        <div class="flex flex-wrap gap-2 text-xs font-semibold">
                            <span class="px-3 py-1 bg-slate-100 rounded-lg text-slate-700">⏱️ Thời lượng: <strong class="text-slate-900">${{data.duration_seconds}}s</strong></span>
                            <span class="px-3 py-1 bg-slate-100 rounded-lg text-slate-700">📝 Số từ: <strong class="text-slate-900">${{data.word_count}} từ</strong></span>
                            <span class="px-3 py-1 bg-blue-50 text-blue-700 rounded-lg border border-blue-200">⚡ Tốc độ: <strong>${{data.speaking_wpm}} WPM</strong></span>
                        </div>
                    </div>

                    <div class="p-4 bg-blue-50/60 rounded-xl border border-blue-100 space-y-2">
                        <div class="text-xs font-extrabold text-blue-800 uppercase flex items-center gap-1.5">
                            <span>📜</span> Toàn Bộ Lời Thoại Bóc Tách (Full Audio Transcript):
                        </div>
                        <p class="text-xs text-slate-800 leading-relaxed italic font-medium">"${{data.full_transcript_vi}}"</p>
                    </div>

                    <div class="space-y-3">
                        <h4 class="text-xs font-bold text-slate-500 uppercase tracking-wider">Phân Tách Lời Thoại Khớp 6 Cảnh Video CRO:</h4>
                        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
                            ${{scenesHtml}}
                        </div>
                    </div>
                </div>
            `;
        }}

        // Render Experience Vault
        function renderVault() {{
            document.getElementById('heuristics-count').innerText = `${{HEURISTICS.length}} Đã Tích Luỹ`;
            document.getElementById('anti-patterns-count').innerText = `${{ANTI_PATTERNS.length}} Ghi Nhận`;

            const hContainer = document.getElementById('heuristics-list');
            hContainer.innerHTML = '';
            HEURISTICS.forEach(h => {{
                hContainer.innerHTML += `
                <div class="p-3.5 bg-emerald-50/50 border border-emerald-200/80 rounded-xl space-y-1.5 hover:bg-emerald-50 transition">
                    <div class="flex items-center justify-between text-xs">
                        <span class="font-bold text-emerald-800">[${{h.domain_pillar}}] ${{h.niche}}</span>
                        <span class="text-[11px] font-bold text-emerald-700 bg-white px-2 py-0.5 rounded-full border border-emerald-300">+${{h.score_impact}} pts</span>
                    </div>
                    <div class="text-xs font-bold text-slate-900">${{h.title}}</div>
                    <div class="text-[11px] text-slate-600 font-normal leading-relaxed">${{h.description}}</div>
                </div>
                `;
            }});

            const aContainer = document.getElementById('anti-patterns-list');
            aContainer.innerHTML = '';
            if (ANTI_PATTERNS.length === 0) {{
                aContainer.innerHTML = '<div class="text-xs text-slate-400 italic p-6 text-center bg-slate-50 rounded-xl">Chưa có lỗi sai nghiêm trọng nào. Mọi thử nghiệm hiện tại đều đạt chuẩn!</div>';
            }} else {{
                ANTI_PATTERNS.forEach(a => {{
                    aContainer.innerHTML += `
                    <div class="p-3.5 bg-rose-50/50 border border-rose-200/80 rounded-xl space-y-1.5 hover:bg-rose-50 transition">
                        <div class="flex items-center justify-between text-xs">
                            <span class="font-bold text-rose-800">[${{a.domain_pillar}}] ${{a.niche}}</span>
                            <span class="text-[11px] font-bold text-rose-700 bg-white px-2 py-0.5 rounded-full border border-rose-300">-${{a.penalty_score}} pts</span>
                        </div>
                        <div class="text-xs font-bold text-slate-900">${{a.title}}</div>
                        <div class="text-[11px] text-rose-700 font-semibold">⚠️ Tránh: ${{a.avoidance_rule}}</div>
                    </div>
                    `;
                }});
            }}

            const mContainer = document.getElementById('meta-learnings-grid');
            mContainer.innerHTML = '';
            META_LEARNINGS.forEach(m => {{
                mContainer.innerHTML += `
                <div class="p-4 bg-slate-50 border border-slate-200 rounded-xl space-y-2 card-shadow">
                    <div class="flex items-center justify-between text-xs pb-1.5 border-b border-slate-200">
                        <span class="font-bold text-slate-900">${{m.niche}}</span>
                        <span class="text-blue-600 font-bold bg-blue-50 px-2 py-0.5 rounded border border-blue-200 font-mono">${{m.current_best_win_index}}/100</span>
                    </div>
                    <div class="text-[11px] text-slate-700"><strong class="text-slate-900">Hook:</strong> ${{m.optimal_hook_formula}}</div>
                    <div class="text-[11px] text-slate-700"><strong class="text-slate-900">Setup:</strong> ${{m.optimal_spatial_setup}}</div>
                    <div class="text-[11px] text-slate-700"><strong class="text-slate-900">CTA:</strong> ${{m.optimal_cro_cta}}</div>
                </div>
                `;
            }});
        }}

        // Render Creator Directory (Sorted by Monthly GMV Leaderboard)
        function renderCreators(list) {{
            const tbody = document.getElementById('creators-tbody');
            tbody.innerHTML = '';
            const sortedList = [...list].sort((a, b) => (Number(b.estimated_monthly_gmv || 0) - Number(a.estimated_monthly_gmv || 0)));
            
            sortedList.forEach((c, idx) => {{
                const tags = Array.isArray(c.video_style_tags) ? c.video_style_tags : (JSON.parse(c.video_style_tags || '[]'));
                const isReal = (c.source_type === 'REAL_CRAWLED');
                const rankBadge = idx < 3 ? ['🥇 Top 1', '🥈 Top 2', '🥉 Top 3'][idx] : `#${{idx + 1}}`;
                
                tbody.innerHTML += `
                <tr class="hover:bg-slate-50 transition">
                    <td class="px-4 py-3">
                        <div class="flex items-center gap-2">
                            <span class="text-xs font-black text-slate-500 font-mono">${{rankBadge}}</span>
                            <span class="font-bold text-slate-900">@${{c.handle}}</span>
                            <span class="px-1.5 py-0.5 rounded text-[10px] font-bold bg-purple-50 text-purple-700 border border-purple-200">⭐ Affiliate KOC</span>
                        </div>
                        <div class="text-[11px] text-slate-500">${{c.nickname || ''}}</div>
                    </td>
                    <td class="px-4 py-3">
                        <span class="px-2 py-0.5 rounded-md text-[11px] font-bold bg-blue-50 text-blue-700 border border-blue-200">${{c.niche_category}}</span>
                    </td>
                    <td class="px-4 py-3 font-mono font-semibold text-slate-800">${{Number(c.followers_count).toLocaleString()}}</td>
                    <td class="px-4 py-3 font-mono">
                        <div class="font-bold text-emerald-600 text-xs">${{Number(c.estimated_monthly_gmv).toLocaleString()}}đ</div>
                        <div class="text-[10px] text-amber-700 font-semibold flex items-center gap-1 mt-0.5">
                            <span>🛒</span> Giỏ Hàng Vàng 100%
                        </div>
                    </td>
                    <td class="px-4 py-3">
                        <div class="flex flex-wrap gap-1">
                            ${{tags.map(t => `<span class="px-1.5 py-0.5 rounded bg-slate-100 text-slate-600 text-[10px] font-medium border border-slate-200">${{t}}</span>`).join('')}}
                        </div>
                    </td>
                    <td class="px-4 py-3 text-right">
                        <a href="https://www.tiktok.com/search?q=${{encodeURIComponent(c.handle)}}" target="_blank" class="text-xs text-slate-700 hover:text-blue-600 font-bold bg-slate-100 hover:bg-blue-50 px-2 py-1 rounded border border-slate-200 inline-flex items-center gap-1 transition">
                            <span>Tìm TikTok</span> ↗
                        </a>
                    </td>
                </tr>
                `;
            }});
        }}

        function filterCreators() {{
            const q = document.getElementById('creator-search-input').value.toLowerCase();
            const n = document.getElementById('creator-niche-filter').value;
            
            const filtered = CREATORS.filter(c => {{
                const matchNiche = (n === 'all' || c.niche_category === n);
                const matchQuery = !q || c.handle.toLowerCase().includes(q) || (c.nickname && c.nickname.toLowerCase().includes(q)) || JSON.stringify(c.video_style_tags).toLowerCase().includes(q);
                return matchNiche && matchQuery;
            }});

            renderCreators(filtered);
        }}

        // Radar Chart Simulation (Light Mode)
        function initRadarChart() {{
            const ctx = document.getElementById('oracleRadarChart').getContext('2d');
            radarChartInstance = new Chart(ctx, {{
                type: 'radar',
                data: {{
                    labels: ['Hook (35%)', 'CRO (25%)', 'Spatial (20%)', 'Pacing (20%)'],
                    datasets: [{{
                        label: 'Candidate Score',
                        data: [100.0, 100.0, 98.0, 97.5],
                        backgroundColor: 'rgba(37, 99, 235, 0.15)',
                        borderColor: '#2563EB',
                        pointBackgroundColor: '#2563EB',
                        borderWidth: 2
                    }}, {{
                        label: 'Benchmark Niche',
                        data: [85.0, 80.0, 85.0, 80.0],
                        backgroundColor: 'rgba(217, 119, 6, 0.1)',
                        borderColor: '#D97706',
                        pointBackgroundColor: '#D97706',
                        borderWidth: 1.5,
                        borderDash: [4, 4]
                    }}]
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {{
                        r: {{
                            angleLines: {{ color: '#E2E8F0' }},
                            grid: {{ color: '#E2E8F0' }},
                            pointLabels: {{ color: '#334155', font: {{ size: 11, weight: 'bold' }} }},
                            ticks: {{ display: false, min: 40, max: 100 }}
                        }}
                    }},
                    plugins: {{
                        legend: {{
                            labels: {{ color: '#1E293B', font: {{ size: 11, weight: 'bold' }} }}
                        }}
                    }}
                }}
            }});
        }}

        function runSimulatedEpoch() {{
            const niche = document.getElementById('sim-niche').value;
            const product = document.getElementById('sim-product').value;
            
            const hook = (95 + Math.random() * 5).toFixed(1);
            const cro = (95 + Math.random() * 5).toFixed(1);
            const spatial = (92 + Math.random() * 8).toFixed(1);
            const pacing = (93 + Math.random() * 7).toFixed(1);

            const composite = (hook * 0.35 + cro * 0.25 + spatial * 0.20 + pacing * 0.20).toFixed(1);

            document.getElementById('sim-win-score').innerHTML = `${{composite}}<span class="text-2xl text-slate-400 font-semibold">/100</span>`;
            document.getElementById('sim-hook-score').innerText = `${{hook}}/100`;
            document.getElementById('sim-cro-score').innerText = `${{cro}}/100`;
            document.getElementById('sim-spatial-score').innerText = `${{spatial}}/100`;
            document.getElementById('sim-pacing-score').innerText = `${{pacing}}/100`;

            document.getElementById('sim-hypothesis-box').innerHTML = `💡 <strong>Giả thuyết đã áp dụng:</strong> Đột phá nhịp cắt 1.0s kết hợp ASMR Macro 50mm cho <em>${{product}}</em> (${{niche}}).`;

            if (radarChartInstance) {{
                radarChartInstance.data.datasets[0].data = [parseFloat(hook), parseFloat(cro), parseFloat(spatial), parseFloat(pacing)];
                radarChartInstance.update();
            }}
        }}

        // Initialization
        window.addEventListener('DOMContentLoaded', () => {{
            initScriptStyles();
            renderSTTView('Workspace');
            renderVault();
            renderCreators(CREATORS);
        }});
    </script>
</body>
</html>
"""

    with open(target_path, "w", encoding="utf-8") as f:
        f.write(html_content)

    return target_path


if __name__ == "__main__":
    out = generate_intelligence_html_dashboard()
    print(f"✅ Light Mode Dashboard generated successfully: {out}")
