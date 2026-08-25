#!/usr/bin/env python3
"""
Seed Data Ingestion for Top Creators in 5 Target Male-Oriented Niches
Niches:
1. Tech & Smart Gadgets
2. Workspace, PC & Ergonomics
3. Smart Home & Appliances
4. Cleaning, Gadget Care & Maintenance
5. Food, Beverages & Kitchen Tech
"""
import os
import json
from typing import Optional

from .db import (
    init_creator_intel_db,
    save_creator,
    save_video,
    save_keyframe,
    save_niche_benchmark
)
from .agy_analyzer import analyze_video_frames_with_agy


def populate_creator_intelligence_knowledge_base(db_path: Optional[str] = None) -> None:
    init_creator_intel_db(db_path)

    # 1. Niche Benchmarks
    niches = [
        {
            "niche_key": "Tech",
            "niche_display_name": "Công nghệ & Thiết bị thông minh",
            "target_persona": "Nam giới đam mê công nghệ, thích đồ EDC, phụ kiện sạc nhanh GaN, tai nghe ANC, smartwatch",
            "top_hook_archetypes": ["Shock-Claim", "Curiosity-Gap", "Before-After"],
            "dominant_lighting": "Cinematic Dual-Tone RGB (Cyan & Amber)",
            "dominant_camera_angle": "Dynamic Handheld Eye-level with Snappy Zoom In",
            "optimal_asl_sec": 1.0,
            "top_selling_product_types": ["Củ sạc nhanh GaN 65W/100W", "Tai nghe chống ồn ANC", "Pin sạc dự phòng trong suốt", "Dock sạc 3 trong 1", "Đồng hồ thông minh thể thao"],
            "avg_video_duration_sec": 42.0
        },
        {
            "niche_key": "Workspace",
            "niche_display_name": "Máy tính & Thiết bị văn phòng / Setup góc làm việc",
            "target_persona": "Dân văn phòng, lập trình viên, designer nam muốn setup góc làm việc tối giản, công thái học",
            "top_hook_archetypes": ["Mistake-Warning", "Curiosity-Gap", "Transformation"],
            "dominant_lighting": "Warm Cozy Ambient Backlight (4000K) + Screenbar Lamp",
            "dominant_camera_angle": "45° Over-The-Shoulder Down to Desk & Macro Keyboard Shot",
            "optimal_asl_sec": 1.2,
            "top_selling_product_types": ["Bàn nâng hạ tự động", "Ghế công thái học Ergonomic", "Bàn phím cơ Custom ASMR", "Đèn treo màn hình chống mỏi mắt", "Giá đỡ màn hình đôi Monitor Arm"],
            "avg_video_duration_sec": 48.0
        },
        {
            "niche_key": "SmartHome",
            "niche_display_name": "Sản phẩm gia dụng & Tiện ích thông minh",
            "target_persona": "Nam giới sống tự lập hoặc gia đình trẻ muốn tự động hoá việc nhà bằng thiết bị thông minh",
            "top_hook_archetypes": ["Problem-Agitate", "Transformation", "Curiosity-Gap"],
            "dominant_lighting": "High-Key Soft Natural Daylight with 5600K Diffuser",
            "dominant_camera_angle": "Floor-level POV Tracking & Eye-level Wide Shot",
            "optimal_asl_sec": 1.4,
            "top_selling_product_types": ["Robot hút bụi lau nhà tự giặt giẻ", "Máy tăm nước sóng siêu âm", "Bàn chải điện Sonic", "Máy lọc không khí mini", "Máy pha cafe espresso bỏ túi"],
            "avg_video_duration_sec": 45.0
        },
        {
            "niche_key": "Cleaning",
            "niche_display_name": "Vệ sinh nhà cửa & Chăm sóc thiết bị",
            "target_persona": "Đàn ông gọn gàng, thích chăm sóc thiết bị công nghệ sạch sẽ, thích xem video dọn dẹp ASMR",
            "top_hook_archetypes": ["ASMR-Trigger", "Before-After", "Problem-Agitate"],
            "dominant_lighting": "Crisp Direct Macro Ring Light + High Contrast Studio",
            "dominant_camera_angle": "Extreme Macro 50mm Close-Up & Top-Down 90°",
            "optimal_asl_sec": 1.1,
            "top_selling_product_types": ["Bộ kit vệ sinh bàn phím tai nghe 7 trong 1", "Bình xịt vệ sinh màn hình nano", "Máy hút bụi cầm tay đệm giường UV", "Máy xịt rửa áp lực cao mini", "Gel vệ sinh kẽ phím xe hơi"],
            "avg_video_duration_sec": 38.0
        },
        {
            "niche_key": "FoodBeverage",
            "niche_display_name": "Đồ ăn uống & FMCG tiện lợi nam giới",
            "target_persona": "Nam giới bận rộn, người tập gym, thích cà phê tiện lợi, đồ ăn vặt đóng gói chất lượng cao",
            "top_hook_archetypes": ["Curiosity-Gap", "ASMR-Trigger", "Value-Drop"],
            "dominant_lighting": "Moody Cinematic Warm Golden Hour Side Light",
            "dominant_camera_angle": "Top-down 90° Flatlay & 45° Hero Pour Angle",
            "optimal_asl_sec": 1.3,
            "top_selling_product_types": ["Cà phê Cold Brew túi lọc tiện lợi", "Bình giữ nhiệt Titan 24h", "Hạt dinh dưỡng Granola cho nam gym", "Gói sốt ướp thịt nướng nhanh 10 phút", "Nồi nấu cháo chậm đa năng"],
            "avg_video_duration_sec": 40.0
        }
    ]

    for n in niches:
        save_niche_benchmark(n, db_path)

    # 2. Creators and Top 10 Videos
    creators_seed = [
        # --- TECH NICHE ---
        {
            "creator": {
                "creator_id": "cr_tech_001",
                "handle": "khang_tech_tips",
                "nickname": "Khang Tech Review",
                "gender_persona": "male",
                "niche_category": "Tech",
                "avatar_url": "https://p16-sign-va.tiktokcdn.com/tos-maliva-avt-0068/khang_tech.jpeg",
                "bio": "Mê đồ công nghệ độc lạ | Chia sẻ mẹo & phụ kiện đáng tiền | Nam 9x",
                "followers_count": 1250000,
                "estimated_monthly_gmv": 850000000.0,
                "video_style_tags": ["high_energy", "fast_pace", "edc_gear", "gadget_test"]
            },
            "videos": [
                {"vid": "v_tech_01", "title": "Củ sạc GaN 65W nhỏ bằng quả trứng gà nhưng sạc được cả MacBook!", "views": 1850000, "likes": 125000, "gmv": 145000000.0, "prod": "Củ sạc GaN Ugreen 65W", "price": 450000},
                {"vid": "v_tech_02", "title": "Top 3 phụ kiện EDC anh em nam giới nhất định phải có trong balo", "views": 1420000, "likes": 98000, "gmv": 112000000.0, "prod": "Combo Balo EDC & Cáp Đa Năng", "price": 320000},
                {"vid": "v_tech_03", "title": "Tai nghe chống ồn ANC giá sinh viên nhưng đè bẹp tai nghe tiền triệu?", "views": 2100000, "likes": 164000, "gmv": 180000000.0, "prod": "Tai nghe Baseus Bowie ANC", "price": 590000},
                {"vid": "v_tech_04", "title": "Pin sạc dự phòng trong suốt chuẩn Cyberpunk cực ngầu cho anh em", "views": 980000, "likes": 76000, "gmv": 88000000.0, "prod": "Sạc dự phòng Shargeek Storm 20000mAh", "price": 890000},
                {"vid": "v_tech_05", "title": "Dock sạc từ tính 3 trong 1 dọn sạch dây cáp trên bàn ngủ", "views": 1150000, "likes": 89000, "gmv": 95000000.0, "prod": "Dock sạc MagSafe 3in1", "price": 420000},
                {"vid": "v_tech_06", "title": "Cáp sạc hiển thị công suất W theo thời gian thực: Đừng để bị lừa sạc chậm", "views": 870000, "likes": 64000, "gmv": 68000000.0, "prod": "Cáp Type C to C 100W Led Display", "price": 120000},
                {"vid": "v_tech_07", "title": "Máy thổi bụi điện tử đa năng cầm tay thay thế bình xịt nén khí", "views": 1340000, "likes": 92000, "gmv": 105000000.0, "prod": "Máy thổi bụi Tubo Jet 100000RPM", "price": 350000},
                {"vid": "v_tech_08", "title": "Đồng hồ thông minh pin trâu 14 ngày chống nước bơi lội thoải mái", "views": 760000, "likes": 51000, "gmv": 72000000.0, "prod": "Smartwatch Amazfit Active", "price": 1890000},
                {"vid": "v_tech_09", "title": "Chiếc móc khoá đa năng tích hợp mở bia, dao gọt, đèn pin siêu sáng", "views": 1650000, "likes": 130000, "gmv": 82000000.0, "prod": "Móc khoá đa năng EDC Titanium", "price": 150000},
                {"vid": "v_tech_10", "title": "Giá đỡ điện thoại xoay 360 độ bằng kim loại nguyên khối cực đầm", "views": 920000, "likes": 69000, "gmv": 61000000.0, "prod": "Giá đỡ điện thoại xoay khớp cơ khí", "price": 99000}
            ]
        },
        # --- WORKSPACE NICHE ---
        {
            "creator": {
                "creator_id": "cr_work_001",
                "handle": "gear_vn_setup",
                "nickname": "Minh Setup Góc Làm Việc",
                "gender_persona": "male",
                "niche_category": "Workspace",
                "avatar_url": "https://p16-sign-va.tiktokcdn.com/tos-maliva-avt-0068/minh_setup.jpeg",
                "bio": "Minimal Desk Setup | Công thái học & Bàn phím cơ | Nâng cấp không gian làm việc",
                "followers_count": 480000,
                "estimated_monthly_gmv": 620000000.0,
                "video_style_tags": ["minimalist", "asmr_thock", "dark_mode", "aesthetic_lighting"]
            },
            "videos": [
                {"vid": "v_work_01", "title": "Đèn treo màn hình chống chói mắt: Món đồ đáng tiền nhất trên bàn làm việc", "views": 1320000, "likes": 110000, "gmv": 156000000.0, "prod": "Đèn màn hình Baseus i-wok 3", "price": 480000},
                {"vid": "v_work_02", "title": "3 lỗi đi dây cáp khiến góc làm việc của bạn bừa bộn và cách giấu dây 100%", "views": 1680000, "likes": 145000, "gmv": 98000000.0, "prod": "Khay giấu dây kim loại kẹp bàn", "price": 190000},
                {"vid": "v_work_03", "title": "Âm thanh gõ phím cơ nhôm CNC gasket mount này thực sự gây nghiện", "views": 2450000, "likes": 210000, "gmv": 185000000.0, "prod": "Bàn phím cơ Rainy75 CNC", "price": 2100000},
                {"vid": "v_work_04", "title": "Nâng cấp bàn làm việc với thảm lót bàn da PU chống nước kích thước lớn", "views": 890000, "likes": 65000, "gmv": 74000000.0, "prod": "Thảm Deskmat Da 90x45cm", "price": 160000},
                {"vid": "v_work_05", "title": "Ghế công thái học lưng đôi đỡ thắt lưng: Cứu tinh cho anh em ngồi 8 tiếng", "views": 1120000, "likes": 84000, "gmv": 240000000.0, "prod": "Ghế Ergonomic Sihoo M57", "price": 3490000},
                {"vid": "v_work_06", "title": "Giá đỡ màn hình Human Motion: Giải phóng 80% không gian mặt bàn", "views": 950000, "likes": 73000, "gmv": 128000000.0, "prod": "Monitor Arm Human Motion T6 Pro", "price": 750000},
                {"vid": "v_work_07", "title": "Kê tay bàn phím bằng gỗ óc chó tự nhiên chống mỏi cổ tay", "views": 620000, "likes": 48000, "gmv": 45000000.0, "prod": "Kê tay gỗ Walnut nguyên khối", "price": 220000},
                {"vid": "v_work_08", "title": "Hub chuyển đổi 8 trong 1 Type-C xuất 2 màn hình 4K cho laptop", "views": 780000, "likes": 56000, "gmv": 89000000.0, "prod": "Hub Orico Type C 8 in 1", "price": 550000},
                {"vid": "v_work_09", "title": "Loa Bluetooth để bàn thiết kế Retro trong suốt phối đèn LED theo nhạc", "views": 1400000, "likes": 115000, "gmv": 92000000.0, "prod": "Loa để bàn Cyber Sound Retro", "price": 380000},
                {"vid": "v_work_10", "title": "Đồng hồ LED để bàn hiển thị thời tiết, WiFi và thông số GPU máy tính", "views": 1050000, "likes": 82000, "gmv": 84000000.0, "prod": "Màn hình phụ mini AIDA64", "price": 320000}
            ]
        },
        # --- SMARTHOME NICHE ---
        {
            "creator": {
                "creator_id": "cr_home_001",
                "handle": "home_smart_life",
                "nickname": "Gia Dụng Thông Minh",
                "gender_persona": "male",
                "niche_category": "SmartHome",
                "avatar_url": "https://p16-sign-va.tiktokcdn.com/tos-maliva-avt-0068/home_smart.jpeg",
                "bio": "Review thiết bị nhà thông minh | Tự động hoá cuộc sống tiện ích cho nam giới",
                "followers_count": 890000,
                "estimated_monthly_gmv": 780000000.0,
                "video_style_tags": ["problem_solution", "lifestyle", "gadget_demo", "high_conversion"]
            },
            "videos": [
                {"vid": "v_home_01", "title": "Máy tăm nước cầm tay sóng siêu âm: Dùng 1 lần là vứt luôn tăm tre", "views": 2200000, "likes": 178000, "gmv": 195000000.0, "prod": "Máy tăm nước h2ofloss HF-6P", "price": 490000},
                {"vid": "v_home_02", "title": "Robot hút bụi tự giặt giẻ sấy khô: Giải phóng đôi tay cho anh em độc thân", "views": 1750000, "likes": 134000, "gmv": 320000000.0, "prod": "Robot Dreame L10s Ultra", "price": 8900000},
                {"vid": "v_home_03", "title": "Bàn chải điện Sonic rung 40000 lần/phút sạch bóng mảng bám cà phê", "views": 1450000, "likes": 105000, "gmv": 138000000.0, "prod": "Bàn chải điện USmile Y1S", "price": 650000},
                {"vid": "v_home_04", "title": "Máy pha cafe Espresso mini cầm tay tạo lớp Crema dày mịn trong 1 phút", "views": 1900000, "likes": 152000, "gmv": 165000000.0, "prod": "Máy pha cafe Staresso Mirage", "price": 1450000},
                {"vid": "v_home_05", "title": "Máy sấy giày khử khuẩn ozone: Cứu tinh mùa mưa nồm ẩm không hôi chân", "views": 1100000, "likes": 88000, "gmv": 92000000.0, "prod": "Máy sấy giày thông minh Deerma", "price": 280000},
                {"vid": "v_home_06", "title": "Ổ cắm hẹn giờ thông minh điều khiển qua điện thoại tự ngắt sạc an toàn", "views": 850000, "likes": 61000, "gmv": 54000000.0, "prod": "Ổ cắm Tuya Smart WiFi", "price": 115000},
                {"vid": "v_home_07", "title": "Máy lọc không khí để bàn ngủ mini hút lông thú cưng và bụi mịn", "views": 1250000, "likes": 96000, "gmv": 110000000.0, "prod": "Máy lọc không khí Levoit Core Mini", "price": 990000},
                {"vid": "v_home_08", "title": "Đèn cảm ứng chuyển động gắn cầu thang và tủ quần áo không cần đi dây", "views": 980000, "likes": 74000, "gmv": 67000000.0, "prod": "Combo 3 Đèn LED Cảm Ứng", "price": 149000},
                {"vid": "v_home_09", "title": "Máy cạo râu mini bằng hợp kim bỏ túi sắc bén chống nước tuyệt đối", "views": 1600000, "likes": 126000, "gmv": 140000000.0, "prod": "Máy cạo râu mini Enchen", "price": 220000},
                {"vid": "v_home_10", "title": "Cân điện tử thông minh đo 12 chỉ số mỡ cơ nước kết nối app điện thoại", "views": 910000, "likes": 68000, "gmv": 78000000.0, "prod": "Cân sức khoẻ thông minh Xiaomi 2", "price": 290000}
            ]
        },
        # --- CLEANING NICHE ---
        {
            "creator": {
                "creator_id": "cr_clean_001",
                "handle": "cleantok_tech_vn",
                "nickname": "Chăm Sóc Đồ Công Nghệ",
                "gender_persona": "male",
                "niche_category": "Cleaning",
                "avatar_url": "https://p16-sign-va.tiktokcdn.com/tos-maliva-avt-0068/cleantok_tech.jpeg",
                "bio": "ASMR dọn dẹp vệ sinh | Chăm sóc laptop, tai nghe, bàn phím sạch như mới",
                "followers_count": 530000,
                "estimated_monthly_gmv": 490000000.0,
                "video_style_tags": ["satisfying_asmr", "macro_close_up", "clean_aesthetic", "high_share"]
            },
            "videos": [
                {"vid": "v_clean_01", "title": "ASMR vệ sinh chiếc tai nghe bám bẩn 1 năm bằng bộ kit đa năng 7in1", "views": 3200000, "likes": 280000, "gmv": 210000000.0, "prod": "Bộ kit vệ sinh tai nghe & bàn phím 7in1", "price": 49000},
                {"vid": "v_clean_02", "title": "Bình xịt vệ sinh màn hình 2 trong 1 lau sạch bóng dấu vân tay dầu mỡ", "views": 1850000, "likes": 142000, "gmv": 115000000.0, "prod": "Bình xịt lau màn hình phủ nhung", "price": 69000},
                {"vid": "v_clean_03", "title": "Máy hút bụi cầm tay đệm giường có đèn UV diệt khuẩn và ve bọ", "views": 1600000, "likes": 125000, "gmv": 178000000.0, "prod": "Máy hút đệm giường Deerma CM800", "price": 550000},
                {"vid": "v_clean_04", "title": "Gel vệ sinh dẻo gom sạch bụi bẩn khe điều hoà và bàn phím máy tính", "views": 1200000, "likes": 89000, "gmv": 52000000.0, "prod": "Hộp Gel vệ sinh Super Clean", "price": 35000},
                {"vid": "v_clean_05", "title": "Cây lau nhà tự vắt thông minh tách nước bẩn nước sạch 100%", "views": 1400000, "likes": 105000, "gmv": 135000000.0, "prod": "Bộ lau nhà thông minh Parroti", "price": 380000},
                {"vid": "v_clean_06", "title": "Xịt nano chống bám nước và bùn đất cho giày sneaker trắng của nam", "views": 1750000, "likes": 139000, "gmv": 98000000.0, "prod": "Bình xịt nano chống thấm Eykosi", "price": 85000},
                {"vid": "v_clean_07", "title": "Máy xịt rửa áp lực cao mini pin cầm tay rửa xe máy và ban công", "views": 1950000, "likes": 150000, "gmv": 190000000.0, "prod": "Máy rửa xe pin cầm tay Dekton", "price": 790000},
                {"vid": "v_clean_08", "title": "Bọt tẩy rửa đa năng đánh tan cặn canxi vách kính nhà tắm sáng bóng", "views": 1300000, "likes": 98000, "gmv": 82000000.0, "prod": "Chai xịt tẩy cặn canxi Denkmit", "price": 110000},
                {"vid": "v_clean_09", "title": "Hộp hút ẩm tủ quần áo và kệ giày chống mốc mùi mùa nồm", "views": 820000, "likes": 59000, "gmv": 48000000.0, "prod": "Set 5 hộp hút ẩm than hoạt tính", "price": 75000},
                {"vid": "v_clean_10", "title": "Khăn lau sợi microfiber siêu mềm không để lại bụi vải khi lau xe", "views": 690000, "likes": 47000, "gmv": 38000000.0, "prod": "Combo 5 khăn microfiber 40x40cm", "price": 55000}
            ]
        },
        # --- FOOD & BEVERAGE NICHE ---
        {
            "creator": {
                "creator_id": "cr_food_001",
                "handle": "bep_nam_chill",
                "nickname": "Bếp Nam & Cold Brew",
                "gender_persona": "male",
                "niche_category": "FoodBeverage",
                "avatar_url": "https://p16-sign-va.tiktokcdn.com/tos-maliva-avt-0068/bep_nam.jpeg",
                "bio": "Góc pha chế & Nấu ăn nhanh cho nam | Cold brew, snack hạt dinh dưỡng | Chill vibe",
                "followers_count": 620000,
                "estimated_monthly_gmv": 540000000.0,
                "video_style_tags": ["cozy_vibe", "asmr_cooking", "coffee_lover", "quick_recipe"]
            },
            "videos": [
                {"vid": "v_food_01", "title": "Tự ủ Cold Brew cà phê tại nhà bằng túi lọc tiện lợi uống cả tuần chỉ 5k/ly", "views": 2100000, "likes": 165000, "gmv": 160000000.0, "prod": "Set Cà phê Cold Brew Túi Lọc Arabica", "price": 149000},
                {"vid": "v_food_02", "title": "Bình giữ nhiệt Titan nguyên khối giữ đá 24 tiếng không đọng sương", "views": 1550000, "likes": 118000, "gmv": 142000000.0, "prod": "Bình giữ nhiệt LocknLock 800ml", "price": 380000},
                {"vid": "v_food_03", "title": "Hạt ngũ cốc Granola nướng mật ong ăn sáng 2 phút tràn đầy năng lượng", "views": 1250000, "likes": 92000, "gmv": 108000000.0, "prod": "Hũ Granola Siêu Hạt 500g", "price": 125000},
                {"vid": "v_food_04", "title": "Sốt ướp thịt nướng tiêu đen chuẩn vị nhà hàng ướp 10 phút là nướng được", "views": 1400000, "likes": 106000, "gmv": 89000000.0, "prod": "Chai Sốt Ướp BBQ Barona 500g", "price": 45000},
                {"vid": "v_food_05", "title": "Bình lắc Shaker thông minh kèm banh lò xo đánh tan bột Whey không vón cục", "views": 980000, "likes": 74000, "gmv": 64000000.0, "prod": "Bình Shaker Pro 700ml 3 ngăn", "price": 89000},
                {"vid": "v_food_06", "title": "Trà đào cam sả túi lọc tự pha chuẩn vị quán tiết kiệm gấp 10 lần", "views": 1100000, "likes": 83000, "gmv": 76000000.0, "prod": "Set Trà Đào Cam Sả Tự Pha 10 ly", "price": 99000},
                {"vid": "v_food_07", "title": "Thịt bò khô sợi cay mềm nhắm bia cuối tuần cực cuốn cùng bạn bè", "views": 1350000, "likes": 99000, "gmv": 112000000.0, "prod": "Bò Khô Sợi Thượng Hạng 300g", "price": 165000},
                {"vid": "v_food_08", "title": "Nồi nấu chậm mini tự nấu cháo hầm canh qua đêm sáng dậy có ăn ngay", "views": 1600000, "likes": 120000, "gmv": 135000000.0, "prod": "Nồi Nấu Chậm Bear 0.8L", "price": 390000},
                {"vid": "v_food_09", "title": "Hộp cơm cắm điện hâm nóng 3 ngăn mang đi làm nóng hổi như vừa nấu", "views": 1050000, "likes": 79000, "gmv": 88000000.0, "prod": "Hộp Cơm Cắm Điện Inox 304", "price": 280000},
                {"vid": "v_food_10", "title": "Bột điện giải bù nước hương chanh leo cho nam tập gym không bị chuột rút", "views": 750000, "likes": 53000, "gmv": 58000000.0, "prod": "Hộp Bột Điện Giải Hydration 20 gói", "price": 180000}
            ]
        }
    ]

    for item in creators_seed:
        c_data = item["creator"]
        save_creator(c_data, db_path)

        for v in item["videos"]:
            v_id = v["vid"]
            video_record = {
                "video_id": v_id,
                "creator_id": c_data["creator_id"],
                "video_url": f"https://www.tiktok.com/@{c_data['handle']}/video/{v_id}",
                "title": v["title"],
                "duration_seconds": 45.0,
                "view_count": v["views"],
                "like_count": v["likes"],
                "comment_count": int(v["likes"] * 0.05),
                "share_count": int(v["likes"] * 0.12),
                "save_count": int(v["likes"] * 0.18),
                "estimated_sales_gmv": v["gmv"],
                "conversion_score": round((v["gmv"] / max(v["views"], 1)) * 1000, 2),
                "linked_product_name": v["prod"],
                "linked_product_price": v["price"],
                "published_at": "2026-08-15T10:00:00Z"
            }
            save_video(video_record, db_path)

            # Seed Keyframe records
            roles = [
                ("hook_0.5s", 0.5),
                ("hook_1.5s", 1.5),
                ("hook_3.0s", 3.0),
                ("problem_demo", 11.0),
                ("solution_hero", 24.0),
                ("cta_outro", 42.5)
            ]
            for role, ts in roles:
                save_keyframe({
                    "keyframe_id": f"kf_{v_id}_{role}",
                    "video_id": v_id,
                    "frame_role": role,
                    "timestamp_sec": ts,
                    "local_image_path": f"assets/creator_intel/{c_data['handle']}/{v_id}_{role}.jpg",
                    "width": 1080,
                    "height": 1920
                }, db_path)

            # Analyze intelligence with heuristics/AGY
            analyze_video_frames_with_agy(
                video_id=v_id,
                keyframes=[],
                title=v["title"],
                niche=c_data["niche_category"],
                db_path=db_path
            )


if __name__ == "__main__":
    populate_creator_intelligence_knowledge_base()
    print("Creator intelligence database successfully seeded with 5 top creators and 50 winning videos!")
