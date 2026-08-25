#!/usr/bin/env python3
"""
Automated 9:16 TikTok Affiliate Video Generator for OKCMENG Cleaning Spray (3 Scripts & Video Projects)
"""
import os
import json
import shutil
import glob

BRAIN_DIR = "/Users/todyle/.gemini/antigravity-cli/brain/27187082-3a92-4adf-afd7-2c5f1a69e064"
OUTPUT_BASE = "/Volumes/Agency/Products/videofactory_projects/aiev_okcmeng_cleaning_trio"
VF_BASE = "/Volumes/Agency/VideoFactory/video-projects/aiev_okcmeng_cleaning_trio"

os.makedirs(OUTPUT_BASE, exist_ok=True)
os.makedirs(VF_BASE, exist_ok=True)

# 1. Map generated images
scene_images = {
    "scene1": glob.glob(f"{BRAIN_DIR}/scene1_hook_toilet_stain_*.jpg")[0],
    "scene2": glob.glob(f"{BRAIN_DIR}/scene2_foam_spray_action_*.jpg")[0],
    "scene3": glob.glob(f"{BRAIN_DIR}/scene3_sparkling_clean_toilet_*.jpg")[0],
    "scene4": glob.glob(f"{BRAIN_DIR}/scene4_glass_shower_calcium_*.jpg")[0],
    "scene5": glob.glob(f"{BRAIN_DIR}/scene5_stainless_faucet_shine_*.jpg")[0],
    "scene6": glob.glob(f"{BRAIN_DIR}/scene6_flashsale_bundle_cta_*.jpg")[0],
    "hero": glob.glob(f"{BRAIN_DIR}/okcmeng_cleaner_real_*.jpg")[0]
}

# 2. Define 3 High-Converting Video Scripts (9:16 Vertical)
SCRIPTS = [
    {
        "id": "video_1_shock_foam_action",
        "title": "Kịch bản 1: Cú Sốc Bọt Tuyết Sủi Bọt Thần Tốc (Shock Visual Problem/Solution)",
        "angle": "Trực quan giật mình -> Sủi bọt tuyết tan biến vết ố trong 30 giây -> Mua 2 tặng 1",
        "duration_sec": 32,
        "target_audience": "Nội trợ, mẹ bỉm, người ở trọ nhà tắm bị ố vàng",
        "scenes": [
            {
                "scene_num": 1,
                "name": "Shocking Problem Hook",
                "start_time": 0.0,
                "end_time": 4.5,
                "duration": 4.5,
                "visual_asset": "assets/scene1.jpg",
                "visual_prompt": "Cận cảnh vết ố đen và cặn vôi cứng đầu đóng bám dưới đáy bồn cầu, zoom giật mình kịch tính.",
                "voiceover_vi": "Đừng vội đập bỏ bồn cầu hay tốn tiền triệu thuê thợ chỉ vì vết ố đen cứng đầu này!",
                "cro_subtitle": "🛑 ĐỪNG VỘI THAY BỒN CẦU MỚI!",
                "sfx_audio": "dramatic_whoosh_alarm",
                "motion": "zoom_in_dramatic"
            },
            {
                "scene_num": 2,
                "name": "Snow Foam Active Dissolve",
                "start_time": 4.5,
                "end_time": 10.5,
                "duration": 6.0,
                "visual_asset": "assets/scene2.jpg",
                "visual_prompt": "Chai xịt OKCMENG phun bọt tuyết trắng dày đặc phủ kín bề mặt, bọt sủi xì xèo tan rã mảng bám.",
                "voiceover_vi": "Chỉ cần xịt một lớp bọt tuyết OKCMENG đậm đặc, bọt sủi thông minh sẽ tự động bóc tách cặn vôi chỉ sau 30 giây mà không cần tốn sức chà xát!",
                "cro_subtitle": "❄️ BỌT TUYẾT SỦI TAN MẢNG BÁM 30S",
                "sfx_audio": "foaming_fizz_satisfying",
                "motion": "pan_down_smooth"
            },
            {
                "scene_num": 3,
                "name": "Sparkling Clean Reveal",
                "start_time": 10.5,
                "end_time": 16.5,
                "duration": 6.0,
                "visual_asset": "assets/scene3.jpg",
                "visual_prompt": "Xối nước cuốn trôi bọt tuyết, để lộ bồn cầu trắng sáng tinh tươm lấp lánh như mới mua ở showroom.",
                "voiceover_vi": "Nhìn này! Xối nhẹ nước là trôi sạch bong kin kít, sáng bóng như bồn cầu khách sạn 5 sao, không hề trầy xước men sứ.",
                "cro_subtitle": "✨ SÁNG BÓNG NHƯ MỚI - 0% TRẦY MEN",
                "sfx_audio": "sparkle_chime_water_flush",
                "motion": "slow_zoom_out"
            },
            {
                "scene_num": 4,
                "name": "Multi-surface Demo Glass",
                "start_time": 16.5,
                "end_time": 21.5,
                "duration": 5.0,
                "visual_asset": "assets/scene4.jpg",
                "visual_prompt": "Vách kính tắm từ đục ngầu cặn canxi thành trong suốt như pha lê.",
                "voiceover_vi": "Không chỉ bồn cầu, vách kính tắm đọng cặn canxi hay gạch men ố vàng xịt vào cũng sáng trong vắt!",
                "cro_subtitle": "🚿 TẨY CẶN CANXI VÁCH KÍNH TRONG SUỐT",
                "sfx_audio": "squeak_clean_wipe",
                "motion": "wipe_left_to_right"
            },
            {
                "scene_num": 5,
                "name": "Social Proof & Safety",
                "start_time": 21.5,
                "end_time": 26.5,
                "duration": 5.0,
                "visual_asset": "assets/hero.jpg",
                "visual_prompt": "Chai OKCMENG đặt trên quầy đá cẩm thạch sang trọng kèm badge 4.9 sao và 8.400 lượt bán.",
                "voiceover_vi": "Hơn 8.400 gia đình đã kiểm chứng, hương cam dịu nhẹ không nồng hắc, an toàn cho da tay.",
                "cro_subtitle": "⭐ 8.400+ ĐÁNH GIÁ 5 SAO - HƯƠNG DỊU NHẸ",
                "sfx_audio": "positive_review_ding",
                "motion": "floating_badge"
            },
            {
                "scene_num": 6,
                "name": "Flash Sale CTA",
                "start_time": 26.5,
                "end_time": 32.0,
                "duration": 5.5,
                "visual_asset": "assets/scene6.jpg",
                "visual_prompt": "Combo 2 chai OKCMENG kèm quà tặng găng tay và khăn lau, nút Mua ngay trên TikTok Shop nhấp nháy.",
                "voiceover_vi": "Duy nhất hôm nay Flash Sale MUA 2 TẶNG 1 chỉ từ 63k, nhấp ngay giỏ hàng góc trái đặt liền nhé!",
                "cro_subtitle": "🎁 MUA 2 TẶNG 1 - TỪ 63K 👉 BẤM GIỎ HÀNG",
                "sfx_audio": "cashier_urgency_bell",
                "motion": "pulse_cta_button"
            }
        ]
    },
    {
        "id": "video_2_battle_comparison",
        "title": "Kịch bản 2: So Sánh Đối Đầu Thực Tế (Battle Test: Cách Cũ vs Chai Xịt Mới)",
        "angle": "Nước tẩy cũ hắc mũi mệt mỏi vs Bọt tuyết OKCMENG xịt là sạch -> Chống độc hại gia đình",
        "duration_sec": 30,
        "target_audience": "Gia đình có trẻ nhỏ, người nhạy cảm mùi hóa chất",
        "scenes": [
            {
                "scene_num": 1,
                "name": "Comparison Battle Hook",
                "start_time": 0.0,
                "end_time": 5.0,
                "duration": 5.0,
                "visual_asset": "assets/scene1.jpg",
                "visual_prompt": "So sánh chà cọ mệt mỏi bằng bàn chải cũ vs lớp bọt xịt thế hệ mới.",
                "voiceover_vi": "Bạn vẫn đang chịu đựng mùi nước tẩy nồng nặc và còng lưng chà bồn cầu mỗi tuần?",
                "cro_subtitle": "❌ DỪNG NGAY CÁCH CỌ RỬA CŨ MỆT MỎI!",
                "sfx_audio": "battle_alert",
                "motion": "split_screen_pulse"
            },
            {
                "scene_num": 2,
                "name": "Foam Chemistry Advantage",
                "start_time": 5.0,
                "end_time": 10.0,
                "duration": 5.0,
                "visual_asset": "assets/scene2.jpg",
                "visual_prompt": "Công nghệ bọt bám dính thẳng đứng không bị chảy tuột như nước tẩy thông thường.",
                "voiceover_vi": "Đổi ngay sang chai xịt bọt tuyết OKCMENG: bọt bám chặt trên thành đứng, tự ăn mòn vết bẩn 100%.",
                "cro_subtitle": "🔬 CÔNG NGHỆ BỌT BÁM ĐỨNG CHUYÊN DỤNG",
                "sfx_audio": "satisfying_chemical_reaction",
                "motion": "macro_surface_glide"
            },
            {
                "scene_num": 3,
                "name": "Shower Glass Miracle",
                "start_time": 10.0,
                "end_time": 15.5,
                "duration": 5.5,
                "visual_asset": "assets/scene4.jpg",
                "visual_prompt": "Kéo gạt kính một đường nước sạch bóng trong suốt.",
                "voiceover_vi": "Vách kính tắm xỉn màu mấy năm chỉ cần gạt một đường là trong veo thấy rõ cả phòng tắm!",
                "cro_subtitle": "🪞 GẠT 1 ĐƯỜNG LÀ TRONG VEO NHƯ PHA LÊ",
                "sfx_audio": "crystal_squeak",
                "motion": "wipe_glass_reveal"
            },
            {
                "scene_num": 4,
                "name": "Faucet Chrome Mirror",
                "start_time": 15.5,
                "end_time": 20.5,
                "duration": 5.0,
                "visual_asset": "assets/scene5.jpg",
                "visual_prompt": "Vòi sen Inox sáng bóng như gương soi.",
                "voiceover_vi": "Vòi Inox rỉ sét xịt vào là sáng choang soi gương được luôn, không hề ăn mòn lớp mạ.",
                "cro_subtitle": "🚿 VÒI SEN INOX SÁNG BÓNG NHƯ GƯƠNG",
                "sfx_audio": "shine_ding",
                "motion": "lens_flare_sparkle"
            },
            {
                "scene_num": 5,
                "name": "Gentle Scent Feature",
                "start_time": 20.5,
                "end_time": 25.0,
                "duration": 4.5,
                "visual_asset": "assets/hero.jpg",
                "visual_prompt": "Chai xịt OKCMENG bên cạnh cây xanh và khăn bông sạch sẽ.",
                "voiceover_vi": "Mùi hương thanh mát dịu nhẹ, nhà có trẻ nhỏ hay người lớn tuổi đều an tâm tuyệt đối.",
                "cro_subtitle": "🌿 HƯƠNG DỊU AN TOÀN CHO CẢ GIA ĐÌNH",
                "sfx_audio": "zen_fresh_breeze",
                "motion": "gentle_float"
            },
            {
                "scene_num": 6,
                "name": "Combo Savings CTA",
                "start_time": 25.0,
                "end_time": 30.0,
                "duration": 5.0,
                "visual_asset": "assets/scene6.jpg",
                "visual_prompt": "Combo 2 chai giá hời 119k kèm quà tặng, giỏ hàng TikTok Shop.",
                "voiceover_vi": "Combo 2 chai đang trợ giá cực sâu, bấm ngay góc trái để nhận ưu đãi hôm nay!",
                "cro_subtitle": "🛒 GIÁ TRỢ GIÁ TỐT NHẤT 👉 NHẤP VÀO GIỎ HÀNG",
                "sfx_audio": "click_buy_bell",
                "motion": "bounce_arrow_down"
            }
        ]
    },
    {
        "id": "video_3_multi_surface_challenge",
        "title": "Kịch bản 3: Thử Thách 1 Chai Dọn Sạch Toàn Bộ Nhà Tắm (Multi-Surface Challenge)",
        "angle": "1 Chai xử lý 3 khu vực khó nhất: Bồn cầu + Vách kính + Vòi sen Inox -> Tiết kiệm tiền triệu",
        "duration_sec": 31,
        "target_audience": "Chủ nhà, người dọn nhà đón tết / cuối tuần, người thích tiện lợi",
        "scenes": [
            {
                "scene_num": 1,
                "name": "3-in-1 Challenge Hook",
                "start_time": 0.0,
                "end_time": 4.5,
                "duration": 4.5,
                "visual_asset": "assets/hero.jpg",
                "visual_prompt": "Cầm chai OKCMENG đối mặt phòng tắm bẩn 3 khu vực: bồn cầu, kính, vòi sen.",
                "voiceover_vi": "Thử thách dọn sạch bóng cả nhà tắm trong đúng 5 phút chỉ với DUY NHẤT một chai xịt này!",
                "cro_subtitle": "⚡ THỬ THÁCH DỌN SẠCH NHÀ TẮM 5 PHÚT!",
                "sfx_audio": "countdown_tick_energetic",
                "motion": "fast_zoom_in"
            },
            {
                "scene_num": 2,
                "name": "Area 1 Toilet Clean",
                "start_time": 4.5,
                "end_time": 10.0,
                "duration": 5.5,
                "visual_asset": "assets/scene2.jpg",
                "visual_prompt": "Xịt bọt tuyết bồn cầu sủi bọt trắng xóa và xối nước sạch bóng.",
                "voiceover_vi": "Khu vực 1: Bồn cầu ố vàng - xịt bọt tuyết 30 giây rồi xả nước, trắng tinh tươm không tì vết!",
                "cro_subtitle": "1️⃣ BỒN CẦU Ố VÀNG ➔ TRẮNG SẠCH 30S",
                "sfx_audio": "whoosh_success",
                "motion": "cut_fast"
            },
            {
                "scene_num": 3,
                "name": "Area 2 Glass Clear",
                "start_time": 10.0,
                "end_time": 15.5,
                "duration": 5.5,
                "visual_asset": "assets/scene4.jpg",
                "visual_prompt": "Xịt lên vách kính đọng vôi, lau qua sáng loáng như mới.",
                "voiceover_vi": "Khu vực 2: Vách kính tắm đóng cặn vôi lâu năm - lau nhẹ một lượt là trong vắt như không có kính!",
                "cro_subtitle": "2️⃣ VÁCH KÍNH CẶN VÔI ➔ TRONG SUỐT PHA LÊ",
                "sfx_audio": "shine_magic_chime",
                "motion": "wipe_transition"
            },
            {
                "scene_num": 4,
                "name": "Area 3 Faucet Glow",
                "start_time": 15.5,
                "end_time": 21.0,
                "duration": 5.5,
                "visual_asset": "assets/scene5.jpg",
                "visual_prompt": "Xịt lên vòi sen Inox và gạch men, xối nước bóng loáng phản chiếu.",
                "voiceover_vi": "Khu vực 3: Sen vòi Inox và sàn gạch ố mốc - phủ bọt xả nước là bóng loáng soi gương được luôn!",
                "cro_subtitle": "3️⃣ SEN VÒI INOX ➔ BÓNG LOÁNG SOI GƯƠNG",
                "sfx_audio": "water_splash_bright",
                "motion": "slow_pan_up"
            },
            {
                "scene_num": 5,
                "name": "Value Savings Proposition",
                "start_time": 21.0,
                "end_time": 26.0,
                "duration": 5.0,
                "visual_asset": "assets/scene3.jpg",
                "visual_prompt": "Toàn cảnh nhà tắm sang trọng sạch sẽ thơm mát như khách sạn.",
                "voiceover_vi": "Khỏi cần mua 4 5 loại chai lọ lỉnh kỉnh tốn kém, 1 chai OKCMENG là giải quyết tất cả.",
                "cro_subtitle": "💡 1 CHAI THAY THẾ 5 LOẠI TẨY RỬA KHÁC",
                "sfx_audio": "success_tada",
                "motion": "wide_showcase"
            },
            {
                "scene_num": 6,
                "name": "Urgent Promotion CTA",
                "start_time": 26.0,
                "end_time": 31.0,
                "duration": 5.0,
                "visual_asset": "assets/scene6.jpg",
                "visual_prompt": "Combo 2 chai 500ml kèm quà tặng, hiệu ứng bàn tay chỉ vào giỏ hàng TikTok.",
                "voiceover_vi": "Mua combo 2 chai nhận ngay quà tặng và freeship tận nhà, bấm giỏ hàng đặt ngay nhé!",
                "cro_subtitle": "🔥 FREESHIP + QUÀ TẶNG 👉 ĐẶT NGAY TẠI GIỎ HÀNG",
                "sfx_audio": "urgent_bell_call",
                "motion": "pulse_glow"
            }
        ]
    }
]

# 3. Create Project Folders and HTML5 Video Factory composition assets
for s in SCRIPTS:
    p_id = s["id"]
    p_dir = os.path.join(OUTPUT_BASE, p_id)
    vf_dir = os.path.join(VF_BASE, p_id)
    
    for target in [p_dir, vf_dir]:
        os.makedirs(os.path.join(target, "assets"), exist_ok=True)
        os.makedirs(os.path.join(target, "renders"), exist_ok=True)
        os.makedirs(os.path.join(target, "tts"), exist_ok=True)
        
        # Copy real 9:16 images to assets/
        for img_k, img_path in scene_images.items():
            dest = os.path.join(target, f"assets/{img_k}.jpg")
            shutil.copyfile(img_path, dest)
            
        # Write project.json
        proj_meta = {
            "project_id": p_id,
            "project_name": s["title"],
            "aspect_ratio": "9:16",
            "resolution": {"width": 1080, "height": 1920},
            "fps": 30,
            "duration_seconds": s["duration_sec"],
            "target_platform": "TikTok Shop Vietnam",
            "product": {
                "name": "Dung dịch xịt bọt tuyết tẩy rửa bồn cầu & cặn canxi OKCMENG 500ml",
                "price_single": 63000,
                "price_combo_2": 119000,
                "commission_rate": 0.22,
                "expected_commission_per_order": 26180,
                "policy_safe": True
            },
            "script": s
        }
        with open(os.path.join(target, "project.json"), "w", encoding="utf-8") as f:
            json.dump(proj_meta, f, ensure_ascii=False, indent=2)
            
        # Write scenes manifest
        with open(os.path.join(target, "scenes_manifest.json"), "w", encoding="utf-8") as f:
            json.dump(s["scenes"], f, ensure_ascii=False, indent=2)
            
        # Write Vietnamese OmniVoice TTS Transcript
        tts_data = {
            "voice_profile": "OmniVoice_VN_South_Female_Warm_Energy",
            "speaking_rate": 1.15,
            "pitch": "+0Hz",
            "segments": [
                {
                    "scene": sc["scene_num"],
                    "start": sc["start_time"],
                    "end": sc["end_time"],
                    "text_vietnamese": sc["voiceover_vi"],
                    "subtitle": sc["cro_subtitle"],
                    "sfx": sc["sfx_audio"]
                }
                for sc in s["scenes"]
            ]
        }
        with open(os.path.join(target, "tts/voiceover.json"), "w", encoding="utf-8") as f:
            json.dump(tts_data, f, ensure_ascii=False, indent=2)
            
        # Write HTML5 HyperFrames 9:16 Animatic Composition File
        scenes_html = ""
        for sc in s["scenes"]:
            scenes_html += f"""
            <div class="scene" id="scene-{sc['scene_num']}" style="animation-duration: {sc['duration']}s;">
                <img src="../{sc['visual_asset']}" class="scene-bg" alt="{sc['name']}"/>
                <div class="gradient-overlay"></div>
                <div class="badge-header">
                    <span class="badge-pill">🔥 TOP BÁN CHẠY #1</span>
                    <span class="badge-roas">⚡ SẠCH BONG 30S</span>
                </div>
                <div class="cro-caption-box">
                    <h2 class="cro-text">{sc['cro_subtitle']}</h2>
                    <p class="voiceover-sub">{sc['voiceover_vi']}</p>
                </div>
            </div>
            """
            
        comp_html = f"""<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <title>{s['title']}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            background: #000;
            width: 1080px;
            height: 1920px;
            overflow: hidden;
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
        }}
        .video-container {{
            position: relative;
            width: 1080px;
            height: 1920px;
            background: #090d16;
        }}
        .scene {{
            position: absolute;
            top: 0; left: 0;
            width: 100%; height: 100%;
            opacity: 0;
            transition: opacity 0.5s ease-in-out;
        }}
        .scene.active {{ opacity: 1; }}
        .scene-bg {{
            width: 100%;
            height: 100%;
            object-fit: cover;
            animation: kenburns 6s infinite alternate ease-in-out;
        }}
        @keyframes kenburns {{
            0% {{ transform: scale(1.0); }}
            100% {{ transform: scale(1.08); }}
        }}
        .gradient-overlay {{
            position: absolute;
            top: 0; left: 0; width: 100%; height: 100%;
            background: linear-gradient(180deg, rgba(0,0,0,0.4) 0%, rgba(0,0,0,0) 30%, rgba(0,0,0,0.1) 60%, rgba(0,0,0,0.85) 100%);
        }}
        .badge-header {{
            position: absolute;
            top: 80px; left: 50px; right: 50px;
            display: flex; justify-content: space-between; align-items: center;
            z-index: 10;
        }}
        .badge-pill {{
            background: linear-gradient(90deg, #ff0055, #ff5500);
            color: #fff;
            font-size: 32px;
            font-weight: 900;
            padding: 14px 28px;
            border-radius: 40px;
            box-shadow: 0 8px 24px rgba(255, 0, 85, 0.4);
        }}
        .badge-roas {{
            background: rgba(15, 23, 42, 0.85);
            border: 2px solid #38bdf8;
            color: #38bdf8;
            font-size: 28px;
            font-weight: bold;
            padding: 12px 24px;
            border-radius: 40px;
        }}
        .cro-caption-box {{
            position: absolute;
            bottom: 120px; left: 50px; right: 50px;
            background: rgba(10, 15, 29, 0.88);
            border: 3px solid #ff0055;
            backdrop-filter: blur(16px);
            padding: 36px;
            border-radius: 32px;
            text-align: center;
            box-shadow: 0 16px 40px rgba(0,0,0,0.6);
            z-index: 10;
        }}
        .cro-text {{
            color: #ffea00;
            font-size: 42px;
            font-weight: 900;
            line-height: 1.3;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-bottom: 16px;
            text-shadow: 0 4px 12px rgba(0,0,0,0.8);
        }}
        .voiceover-sub {{
            color: #ffffff;
            font-size: 32px;
            line-height: 1.4;
            font-weight: 600;
        }}
    </style>
</head>
<body>
    <div class="video-container">
        {scenes_html}
    </div>
    <script>
        // Automatic Scene Carousel Driver
        const scenes = document.querySelectorAll('.scene');
        let cur = 0;
        if (scenes.length > 0) scenes[0].classList.add('active');
        
        function nextScene() {{
            scenes[cur].classList.remove('active');
            cur = (cur + 1) % scenes.length;
            scenes[cur].classList.add('active');
        }}
        setInterval(nextScene, 5000);
    </script>
</body>
</html>"""
        with open(os.path.join(target, "composition.html"), "w", encoding="utf-8") as f:
            f.write(comp_html)

print("🎉 Đã tạo thành công 3 bộ Project Video AI TikTok Affiliate chuẩn 9:16 tại:")
print(f"  • {OUTPUT_BASE}")
print(f"  • {VF_BASE}")
