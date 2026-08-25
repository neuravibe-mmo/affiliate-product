#!/usr/bin/env python3
"""
Product-SKU Scriptwriting Styles & Skill Archetypes Engine
Provides 5 specialized CRO scriptwriting frameworks formatted for
OmniVoice TTS (Vietnamese voiceover) & Google Flow (Veo 3.1 visual prompts).
"""
import json
from typing import Dict, Any, List, Optional

SCRIPT_STYLE_REGISTRY = {
    "tech_teardown": {
        "style_id": "tech_teardown",
        "name": "Kỹ Sư So Kèo & Đập Hộp Thần Tốc (The Tech Spec & Teardown Specialist)",
        "target_niches": ["Tech", "Gadgets", "Audio", "Power", "EDC"],
        "tone_vibe": "Nhanh, dứt khoát, logic, số liệu thực tế, phá vỡ neo giá cao",
        "optimal_asl_sec": 1.0,
        "bgm_genre": "Tech Cyber Phonk / Electro Bass",
        "bgm_tempo_bpm": 128,
        "lighting_setup": "Cinematic Dual-Tone RGB (Teal #00F0FF & Amber #FF7700)",
        "camera_rig": "Dynamic Handheld Eye-level with Fast Snap Zooms & Orbit",
        "target_products": ["Củ sạc GaN 65W/100W", "Tai nghe ANC", "Pin dự phòng trong suốt", "Dock sạc 3in1", "Smartwatch thể thao", "Móc khoá EDC"]
    },
    "workspace_aesthetic": {
        "style_id": "workspace_aesthetic",
        "name": "Minimalist Dark-Mode & ASMR Thock (The Aesthetic Desk Architect)",
        "target_niches": ["Workspace", "Keyboards", "Ergonomics", "Desk Setup", "PC"],
        "tone_vibe": "Trầm ấm, thư thái, cảm hứng thẩm mỹ nam tính, xúc giác & thính giác ASMR",
        "optimal_asl_sec": 1.2,
        "bgm_genre": "Cozy Lo-Fi Tech Beats",
        "bgm_tempo_bpm": 115,
        "lighting_setup": "Warm Softbox 4000K + LED Neon Backlight Cam Ấm + Cyan Screenbar",
        "camera_rig": "45-degree Over-The-Shoulder down to Desk & Macro 50mm f/1.8",
        "target_products": ["Bàn nâng hạ tự động", "Ghế công thái học Ergonomic", "Bàn phím cơ nhôm CNC", "Đèn màn hình chống chói", "Monitor arm", "Thảm deskmat da"]
    },
    "smarthome_automator": {
        "style_id": "smarthome_automator",
        "name": "Giải Phóng Đôi Tay Cho Đàn Ông Độc Thân (The 1-Touch Home Automator)",
        "target_niches": ["SmartHome", "Appliances", "Living", "Automations"],
        "tone_vibe": "Thực tế, giải quyết nỗi đau việc nhà, 1 chạm tự động hoá, tiết kiệm thời gian",
        "optimal_asl_sec": 1.4,
        "bgm_genre": "Commercial Upbeat House",
        "bgm_tempo_bpm": 124,
        "lighting_setup": "Scandinavian High-Key Soft Daylight 5600K Diffuser",
        "camera_rig": "Floor-level Low Angle Tracking & Eye-level Wide Living Room",
        "target_products": ["Robot hút bụi tự giặt giẻ", "Máy tăm nước sóng siêu âm", "Bàn chải điện Sonic", "Máy sấy giày ozone", "Ổ cắm thông minh WiFi", "Máy cạo râu mini"]
    },
    "cleaning_satisfying": {
        "style_id": "cleaning_satisfying",
        "name": "Thoả Mãn Thị Giác Trước & Sau (The Satisfying CleanTok Master)",
        "target_niches": ["Cleaning", "Maintenance", "Car Detailing", "Gadget Care"],
        "tone_vibe": "Gây sốc trước sự bẩn thỉu -> Quy trình làm sạch ASMR -> Sạch bóng kin kít đầy dopamine",
        "optimal_asl_sec": 1.1,
        "bgm_genre": "Ambient Minimal Chillstep",
        "bgm_tempo_bpm": 110,
        "lighting_setup": "Direct High-CRI Ring Light on Matte Black Silicon Pad",
        "camera_rig": "Top-Down 90-degree Flatlay & Extreme Macro 1:1 Focus Pull",
        "target_products": ["Bộ kit vệ sinh 7in1", "Bình xịt lau màn hình nano", "Máy hút đệm UV", "Máy rửa xe mini pin", "Gel dẻo hút bụi", "Xịt nano chống nước giày"]
    },
    "food_barista": {
        "style_id": "food_barista",
        "name": "Cafe Chill Tại Gia & Dinh Dưỡng Nhanh (The Bachelor Chef & Barista)",
        "target_niches": ["Food", "Beverages", "Gym Nutrition", "Coffee", "Quick Meal"],
        "tone_vibe": "Cozy ấm cúng, phong cách sống độc lập, 2 phút chuẩn quán, tiết kiệm gấp 10 lần",
        "optimal_asl_sec": 1.3,
        "bgm_genre": "Cozy Acoustic Coffeehouse Lo-Fi",
        "bgm_tempo_bpm": 105,
        "lighting_setup": "Moody Cinematic Warm Golden Hour 90-degree Side Light",
        "camera_rig": "Top-down 90° Flatlay & 45° Hero Pour Slow Motion",
        "target_products": ["Set cà phê Cold Brew túi lọc", "Bình giữ nhiệt Titan", "Granola siêu hạt", "Bình shaker thông minh", "Sốt ướp BBQ tiêu đen", "Nồi nấu chậm mini"]
    }
}


def generate_cro_script_by_style(
    product_name: str,
    price_vnd: float,
    style_id: str = "workspace_aesthetic",
    creator_name: str = "Minh Setup"
) -> Dict[str, Any]:
    style = SCRIPT_STYLE_REGISTRY.get(style_id, SCRIPT_STYLE_REGISTRY["workspace_aesthetic"])
    price_str = f"{price_vnd:,.0f}đ" if price_vnd > 0 else "ưu đãi độc quyền"

    if style_id == "tech_teardown":
        scenes = [
            {
                "scene_num": 1,
                "role": "hook",
                "duration_sec": 3.0,
                "shot_type": "Pattern Interrupt / Size & Power Shock",
                "voiceover_vi": f"[shock_tone] Nhỏ đúng bằng quả trứng gà nhưng chiếc {product_name} này cân trọn cả dàn thiết bị!",
                "visual_prompt_veo": f"Extreme macro close-up of {product_name} held firmly in masculine hand, dynamic punch-in zoom, dual-tone cyan and amber neon lighting, matte texture detail, 8k cinematic shot on iPhone 15 Pro.",
                "caption": f"⚡ CÔNG NGHỆ THẾ HỆ MỚI: {product_name.upper()}",
                "sfx_cues": ["whoosh_heavy", "sub_bass_drop"]
            },
            {
                "scene_num": 2,
                "role": "problem_agitation",
                "duration_sec": 6.0,
                "shot_type": "Frustration B-Roll / Tangled Mess",
                "voiceover_vi": "Đi làm hay du lịch mà balo lúc nào cũng cồng kềnh cả đống củ sạc to nặng vừa nóng vừa sạc chậm.",
                "visual_prompt_veo": "Over-the-shoulder shot of traveler unpacking tangled bulky black charging bricks and cables with visible frustration, warm desk lamp.",
                "caption": "⚠️ BỎ NGAY NHỮNG CỦ SẠC TO NẶNG LỖI THỜI",
                "sfx_cues": ["bag_zipper", "desk_knock"]
            },
            {
                "scene_num": 3,
                "role": "product_reveal",
                "duration_sec": 7.0,
                "shot_type": "Hero Product Spin & Port Teardown",
                "voiceover_vi": f"Chiếc {product_name} này trang bị chip kiểm soát nhiệt độ thông minh, tự điều phối công suất tối đa.",
                "visual_prompt_veo": f"Smooth 360-degree orbit gliding shot around {product_name}, ports glowing with subtle blue power LED, transparent cyberpunk chassis.",
                "caption": f"💡 CHIP KIỂM SOÁT THÔNG MINH — AN TOÀN TUYỆT ĐỐI",
                "sfx_cues": ["tech_power_up", "ui_beep"]
            },
            {
                "scene_num": 4,
                "role": "feature_demo",
                "duration_sec": 10.0,
                "shot_type": "Real-time Metering & High-Speed Charging",
                "voiceover_vi": "Cắm cùng lúc 3 thiết bị từ laptop, máy tính bảng đến điện thoại vẫn giữ nguyên công suất sạc nhanh không hề bị ngắt quãng.",
                "visual_prompt_veo": "Snapping USB-C cable into device, digital power meter showing rapid climb to peak wattage, cool-to-touch thermal test.",
                "caption": "🔋 SẠC NHANH ĐỒNG THỜI 3 THIẾT BỊ KHÔNG NÓNG",
                "sfx_cues": ["cable_snap", "charging_chime"]
            },
            {
                "scene_num": 5,
                "role": "social_proof_price_anchor",
                "duration_sec": 10.0,
                "shot_type": "Side-by-Side Comparison & Market Proof",
                "voiceover_vi": f"Hơn 30.000 anh em công nghệ đã tin dùng, giá chỉ {price_str} thay vì phải mua đồ hãng tiền triệu.",
                "visual_prompt_veo": "Split screen comparing compact size next to genuine OEM brick, floating 5-star rating badge and verified buyer counter.",
                "caption": f"🏆 TOP 1 EDC BÁN CHẠY — GIÁ CHỈ TỪ {price_str}",
                "sfx_cues": ["rating_ding", "cash_register"]
            },
            {
                "scene_num": 6,
                "role": "cro_cta",
                "duration_sec": 9.0,
                "shot_type": "Urgency Trigger & Yellow Cart Point",
                "voiceover_vi": "Đang có mã giảm 50k độc quyền trong giỏ hàng góc trái, anh em bấm săn ngay trước khi hết suất trợ giá nhé!",
                "visual_prompt_veo": "Creator hand points authoritatively toward lower-left corner of vertical screen where TikTok yellow cart icon glows with discount badge.",
                "caption": "👉 BẤM VÀO GIỎ HÀNG GÓC TRÁI SĂN VOUCHER NGAY",
                "sfx_cues": ["cart_ding_pop", "sparkle_chime"]
            }
        ]

    elif style_id == "smarthome_automator":
        scenes = [
            {
                "scene_num": 1,
                "role": "hook",
                "duration_sec": 3.0,
                "shot_type": "1-Touch Lifehack Demonstration",
                "voiceover_vi": f"[confident_tone] Đàn ông độc thân đi làm về mệt thì để chiếc {product_name} này lo sạch trong 5 phút!",
                "visual_prompt_veo": f"Floor-level camera shot of bare masculine foot tapping 1-button smart start, sleek {product_name} glides smoothly across hardwood floor in modern Scandinavian living room.",
                "caption": f"🏠 CỨU TINH VIỆC NHÀ CHO ANH EM ĐỘC THÂN",
                "sfx_cues": ["power_on_chime", "sub_bass_drop"]
            },
            {
                "scene_num": 2,
                "role": "problem_agitation",
                "duration_sec": 6.0,
                "shot_type": "Tired Evening Chore Frustration",
                "voiceover_vi": "Sau 8 tiếng cày deadline mệt nhoài mà còn phải cầm chổi quét nhà lau sàn vừa tốn sức vừa bực mình.",
                "visual_prompt_veo": "Man slumps onto living room sofa, looking at dusty corners and pet hair on the floor with exhausted expression, warm natural daylight.",
                "caption": "⚠️ ĐỪNG LÃNG PHÍ 1 TIẾNG MỖI NGÀY ĐỂ LAU DỌN",
                "sfx_cues": ["sigh_audio", "clock_ticking"]
            },
            {
                "scene_num": 3,
                "role": "product_reveal",
                "duration_sec": 7.0,
                "shot_type": "Full Automation Feature Showcase",
                "voiceover_vi": f"Chiếc {product_name} này tự động nhận diện phòng, tự giặt giẻ và sấy khô bằng khí nóng hoàn toàn.",
                "visual_prompt_veo": f"High-key 5600K lighting, {product_name} docks automatically into clean white base station, internal water recycling mechanism smoothly animating.",
                "caption": f"✨ TỰ ĐỘNG HOÁ 100% — KHÔNG CHẠM TAY VÀO BỤI BẨN",
                "sfx_cues": ["motor_hum_clean", "water_flow"]
            },
            {
                "scene_num": 4,
                "role": "feature_demo",
                "duration_sec": 10.0,
                "shot_type": "Extreme Cleaning Test (Coffee & Dirt)",
                "voiceover_vi": "Lực hút siêu mạnh đánh bay mọi vết cà phê khô, tóc rối và bụi mịn trong đúng 1 đường di chuyển duy nhất.",
                "visual_prompt_veo": "Extreme close-up split before vs after: dirty sticky floor on left instantly converted to mirror-gloss reflection on right.",
                "caption": "⚡ SẠCH BÓNG KIN KÍT CHỈ VỚI 1 ĐƯỜNG LƯỚT",
                "sfx_cues": ["suction_pop", "clean_swipe"]
            },
            {
                "scene_num": 5,
                "role": "social_proof_price_anchor",
                "duration_sec": 10.0,
                "shot_type": "App Control & Verified Customer Proof",
                "voiceover_vi": f"Hơn 15.000 gia đình trẻ đã chấm 5 sao tuyệt đối, giá đang trợ giá chỉ {price_str}.",
                "visual_prompt_veo": "Phone screen showing 1-touch app schedule map, surrounded by floating positive customer feedback quotes and 5-star ratings.",
                "caption": f"🌟 15.000+ KHÁCH HÀNG ĐÃ MUA VÀ ĐÁNH GIÁ 5 SAO",
                "sfx_cues": ["app_notification", "rating_ding"]
            },
            {
                "scene_num": 6,
                "role": "cro_cta",
                "duration_sec": 9.0,
                "shot_type": "Yellow Cart Point & Flash Voucher",
                "voiceover_vi": "Shop đang tặng kèm bộ phụ kiện thay thế trong giỏ hàng góc trái, anh em bấm vào nhận ngay kẻo hết nhé!",
                "visual_prompt_veo": "Creator smiles, pointing index finger down-left to TikTok yellow shopping cart icon with animated voucher badge pulsing.",
                "caption": "👉 BẤM GIỎ HÀNG GÓC TRÁI NHẬN COMBO PHỤ KIỆN",
                "sfx_cues": ["cart_ding_pop", "sparkle_chime"]
            }
        ]

    elif style_id == "cleaning_satisfying":
        scenes = [
            {
                "scene_num": 1,
                "role": "hook",
                "duration_sec": 3.0,
                "shot_type": "Visual Shock / Extreme Dirt Macro",
                "voiceover_vi": f"[shock_tone] Cứ nghĩ đồ của mình sạch cho đến khi dùng chiếc {product_name} này chọc vào!",
                "visual_prompt_veo": f"Extreme macro 1:1 close-up of dirty gadget mesh, high-contrast ring light on matte black silicon pad, tool tip pulls out black compacted dust in 1 satisfying stroke.",
                "caption": "😱 KINH HOÀNG BỤI BẨN SAU 1 NĂM KHÔNG VỆ SINH",
                "sfx_cues": ["camera_shutter", "static_crackle"]
            },
            {
                "scene_num": 2,
                "role": "problem_agitation",
                "duration_sec": 6.0,
                "shot_type": "Device Degradation & Hygiene Warning",
                "voiceover_vi": "Bụi bẩn bám kẹt lâu ngày khiến âm thanh rè nghẹt, kẹt switch và làm giảm 50% tuổi thọ linh kiện.",
                "visual_prompt_veo": "Close-up showing muffled earphone sound waves and sticky mechanical keyboard switches struggling to actuate.",
                "caption": "⚠️ BỤI BẨN LÀ NGUYÊN NHÂN SỐ 1 GÂY HỎNG THIẾT BỊ",
                "sfx_cues": ["muffled_sound", "buzz_fail"]
            },
            {
                "scene_num": 3,
                "role": "product_reveal",
                "duration_sec": 7.0,
                "shot_type": "Modular Multi-Tool Spread",
                "voiceover_vi": f"Trọn bộ {product_name} tích hợp đầy đủ đầu chọc silicon, chổi quét mật độ cao và bình xịt nano.",
                "visual_prompt_veo": f"Top-down 90-degree flatlay of {product_name} expanding its multi-tools neatly like a Swiss Army knife, precision alignment.",
                "caption": f"🛠️ TRỌN BỘ ĐA NĂNG TẤT CẢ TRONG 1",
                "sfx_cues": ["tool_unfold", "sparkle_chime"]
            },
            {
                "scene_num": 4,
                "role": "feature_demo",
                "duration_sec": 10.0,
                "shot_type": "Satisfying ASMR Scrub & Wipe",
                "voiceover_vi": "Chổi quét siêu mềm luồn sâu từng kẽ hở quét sạch bụi mà không để lại vết xước, xịt lau nano sáng bóng.",
                "visual_prompt_veo": "Macro camera tracking soft bristle brush gliding through keycap rows, dust vanishing into thin air, ultra crisp 60fps.",
                "caption": "✨ ASMR QUÉT SẠCH 100% BỤI BẨN TRONG 2 PHÚT",
                "sfx_cues": ["brush_scrub_asmr", "spray_mist_hiss"]
            },
            {
                "scene_num": 5,
                "role": "social_proof_price_anchor",
                "duration_sec": 10.0,
                "shot_type": "CleanTok Viral Proof & Unbeatable Price",
                "voiceover_vi": f"Hàng triệu lượt xem trên CleanTok, giá chỉ {price_str} bằng đúng cốc trà đá dùng cả năm.",
                "visual_prompt_veo": "Split-screen before vs after with glowing crystal clean reflection, floating TikTok viral counter badge.",
                "caption": f"🏆 VIRAL TRIỆU VIEW — GIÁ CHỈ {price_str}",
                "sfx_cues": ["rating_ding", "coin_drop"]
            },
            {
                "scene_num": 6,
                "role": "cro_cta",
                "duration_sec": 9.0,
                "shot_type": "Yellow Cart Point & Buy 1 Get 1",
                "voiceover_vi": "Mua 1 được full combo ngay tại giỏ hàng góc trái, anh em bấm vào làm sạch thiết bị ngay nhé!",
                "visual_prompt_veo": "Hand points down-left toward TikTok yellow shopping cart icon with animated free shipping tag.",
                "caption": "👉 BẤM GIỎ HÀNG GÓC TRÁI SĂN COMBO FREESHIP",
                "sfx_cues": ["cart_ding_pop", "sparkle_chime"]
            }
        ]

    elif style_id == "food_barista":
        scenes = [
            {
                "scene_num": 1,
                "role": "hook",
                "duration_sec": 3.0,
                "shot_type": "Sensory ASMR Pour & Crema Shock",
                "voiceover_vi": f"[cozy_tone] Tự pha một ly {product_name} thơm nức mỗi sáng, ngon chuẩn quán mà tốn có 5k!",
                "visual_prompt_veo": f"Moody warm golden hour lighting, 45-degree hero shot of thick rich cold brew coffee pouring slowly over crystal clear ice cube, clinking sound, condensation glass.",
                "caption": f"☕ COLD BREW TẠI NHÀ: NGON CHUẨN QUÁN 5K/LY",
                "sfx_cues": ["ice_cube_clink_asmr", "coffee_pour_drip"]
            },
            {
                "scene_num": 2,
                "role": "problem_agitation",
                "duration_sec": 6.0,
                "shot_type": "Expensive Coffee Shop Pain Point",
                "voiceover_vi": "Mỗi ngày tốn 50k mua cà phê ngoài tiệm vừa tốn tiền triệu mỗi tháng lại hay bị đắng gắt cồn cào ruột.",
                "visual_prompt_veo": "Man looks at expensive coffee shop paper cup bill with furrowed brows, cluttered dark desk background.",
                "caption": "⚠️ TỐN TIỀN TRIỆU MỖI THÁNG CHO CÀ PHÊ NGOÀI TIỆM",
                "sfx_cues": ["cash_register_drain", "sigh_audio"]
            },
            {
                "scene_num": 3,
                "role": "product_reveal",
                "duration_sec": 7.0,
                "shot_type": "Premium Ingredients & Roast Showcase",
                "voiceover_vi": f"Túi lọc {product_name} 100% hạt Arabica Cầu Đất nguyên chất, rang mộc chuẩn vị không tẩm hương liệu.",
                "visual_prompt_veo": "Top-down 90-degree flatlay of dark roast coffee beans and biodegradable dip bag on rustic wooden cutting board, rich natural texture.",
                "caption": f"🌿 100% HẠT ARABICA CẦU ĐẤT RANG MỘC THƯỢNG HẠNG",
                "sfx_cues": ["beans_rustle", "aroma_breath"]
            },
            {
                "scene_num": 4,
                "role": "feature_demo",
                "duration_sec": 10.0,
                "shot_type": "2-Minute Overnight Brew & Sip ASMR",
                "voiceover_vi": "Chỉ cần thả túi lọc vào bình đổ nước để tủ lạnh qua đêm, sáng dậy có cà phê êm mượt uống cả tuần.",
                "visual_prompt_veo": "Slow motion sliding glass jar into sleek modern refrigerator, morning transition taking it out with rich amber coffee liquid glowing.",
                "caption": "⏱️ Ủ 1 LẦN UỐNG CẢ TUẦN — TIỆN LỢI 2 PHÚT",
                "sfx_cues": ["fridge_door", "liquid_swirl", "satisfying_sigh"]
            },
            {
                "scene_num": 5,
                "role": "social_proof_price_anchor",
                "duration_sec": 10.0,
                "shot_type": "Office Productivity & Community Review",
                "voiceover_vi": f"Cả nghìn anh em văn phòng đã rủ nhau mua cả set 3 túi, giá đang ưu đãi chỉ {price_str}.",
                "visual_prompt_veo": "Man sipping coffee with satisfied smile while working smoothly on laptop, floating positive customer star reviews.",
                "caption": f"🏆 TOP 1 CÀ PHÊ TIỆN LỢI — GIÁ CHỈ {price_str}",
                "sfx_cues": ["rating_ding", "keyboard_tap"]
            },
            {
                "scene_num": 6,
                "role": "cro_cta",
                "duration_sec": 9.0,
                "shot_type": "Yellow Cart Point & Free Tumbler Gift",
                "voiceover_vi": "Đang có deal tặng kèm bình ủ thuỷ tinh trong giỏ hàng góc trái, anh em bấm vào chốt đơn ngay nhé!",
                "visual_prompt_veo": "Hand points down-left toward TikTok yellow shopping cart icon with animated gift tumbler icon flashing.",
                "caption": "👉 BẤM GIỎ HÀNG GÓC TRÁI NHẬN TẶNG BÌNH Ủ",
                "sfx_cues": ["cart_ding_pop", "sparkle_chime"]
            }
        ]

    else: # Default: workspace_aesthetic
        scenes = [
            {
                "scene_num": 1,
                "role": "hook",
                "duration_sec": 3.0,
                "shot_type": "ASMR Sound & Minimalist Workspace Hook",
                "voiceover_vi": f"[deep_tone] Âm thanh gõ phím cơ {product_name} này có làm anh em nghiện cả ngày không?",
                "visual_prompt_veo": f"Extreme macro 50mm f/1.8 close-up on CNC aluminum chassis of {product_name}, hands typing smoothly, warm 4000K softbox light with cyan screenbar backlight, pristine dark-wood desk.",
                "caption": f"🎧 ĐEO TAI NGHE & CẢM NHẬN ÂM THANH NÀY: {product_name.upper()}",
                "sfx_cues": ["thock_click_asmr", "sub_bass_drop"]
            },
            {
                "scene_num": 2,
                "role": "problem_agitation",
                "duration_sec": 6.0,
                "shot_type": "Cheap Plastic Keyboard Pain Point",
                "voiceover_vi": "Dùng mấy chiếc bàn phím nhựa văn phòng lọc cọc vừa nhanh mỏi cổ tay vừa mất hết cảm hứng sáng tạo khi làm việc.",
                "visual_prompt_veo": "Man grimaces at cheap hollow-sounding plastic keyboard with wobbly keycaps and messy cables, dull fluorescent lighting.",
                "caption": "⚠️ BỎ NGAY BÀN PHÍM NHỰA LỌC CỌC GÂY MỎI TAY",
                "sfx_cues": ["plastic_rattle_fail", "sigh_audio"]
            },
            {
                "scene_num": 3,
                "role": "product_reveal",
                "duration_sec": 7.0,
                "shot_type": "Over-The-Shoulder Gliding Reveal",
                "voiceover_vi": f"Chiếc {product_name} nhôm CNC nguyên khối này sẽ nâng tầm toàn bộ góc làm việc của anh em.",
                "visual_prompt_veo": f"45-degree gliding over-the-shoulder shot, revealing {product_name} resting symmetrically on charcoal leather deskmat next to ceramic coffee cup.",
                "caption": f"✨ HOÀN THIỆN NHÔM CNC NGUYÊN KHỐI SIÊU ĐẦM",
                "sfx_cues": ["magnetic_snap", "sparkle_chime"]
            },
            {
                "scene_num": 4,
                "role": "feature_demo",
                "duration_sec": 10.0,
                "shot_type": "Gasket Mount & Custom Switch Teardown",
                "voiceover_vi": "Cấu trúc Gasket mount 5 lớp tiêu âm cực êm, kết nối 3 chế độ không dây chuyển đổi mượt mà giữa máy tính và iPad.",
                "visual_prompt_veo": "Exploded 3D layer animation of 5-layer acoustic dampening foams and custom pre-lubed switches compressing smoothly.",
                "caption": "⚡ CẤU TRÚC GASKET MOUNT 5 LỚP TIÊU ÂM ĐỈNH CAO",
                "sfx_cues": ["switch_thock_pure", "bluetooth_ding"]
            },
            {
                "scene_num": 5,
                "role": "social_proof_price_anchor",
                "duration_sec": 10.0,
                "shot_type": "Designer/Coder Workspace Social Proof",
                "voiceover_vi": f"Hơn 10.000 lập trình viên và designer đã tin dùng, giá ưu đãi đợt này chỉ {price_str}.",
                "visual_prompt_veo": "Cinematic wide shot of pristine dark-mode workstation with glowing dual screens and floating 5-star customer review quotes.",
                "caption": f"🏆 LỰA CHỌN SỐ 1 CỦA DÂN LẬP TRÌNH & THIẾT KẾ — {price_str}",
                "sfx_cues": ["rating_ding", "whoosh_soft"]
            },
            {
                "scene_num": 6,
                "role": "cro_cta",
                "duration_sec": 9.0,
                "shot_type": "Yellow Cart Point & Warranty Callout",
                "voiceover_vi": "Đang có flash sale giảm 30% kèm bảo hành 1 đổi 1 trong giỏ hàng góc trái, anh em bấm săn ngay nhé!",
                "visual_prompt_veo": "Creator hand points authoritatively down-left toward TikTok yellow shopping cart icon with animated voucher badge pulsing.",
                "caption": "👉 BẤM GIỎ HÀNG GÓC TRÁI NHẬN VOUCHER FLASH SALE",
                "sfx_cues": ["cart_ding_pop", "sparkle_chime"]
            }
        ]

    return {
        "product_name": product_name,
        "price_vnd": price_vnd,
        "style_id": style_id,
        "style_name": style["name"],
        "creator_persona": creator_name,
        "total_duration_sec": 45.0,
        "optimal_asl_sec": style["optimal_asl_sec"],
        "bgm_info": {
            "genre": style["bgm_genre"],
            "tempo_bpm": style["bgm_tempo_bpm"]
        },
        "spatial_lighting_specs": style["lighting_setup"],
        "camera_rig_specs": style["camera_rig"],
        "scenes": scenes
    }
