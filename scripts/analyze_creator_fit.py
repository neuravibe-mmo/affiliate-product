#!/usr/bin/env python3
import json

creators_evaluated = [
    {
        "handle": "him_zhen9",
        "name": "HIM ở ‘thời-không’ khác ✨ (@him_zhen9)",
        "niche": "Food, FMCG & Đồ tiện ích gia đình",
        "style": "POV Đời thường / Quay cận cảnh tay / Voiceover tự sự",
        "introvert_score": 98,
        "affiliate_score": 95,
        "conversion_power": "CỰC CAO (14.8k đơn/video bánh tráng, 8.1k đơn khăn pet)",
        "price_tier": "Bình dân (<100k - 195k)",
        "fit_verdict": "🔥 HOÀN HẢO (TOP 1 CHO FMCG & TIỆN ÍCH)",
        "reasons": [
            "100% video là POV/Faceless, tập trung vào góc máy cận cảnh bàn ăn, đôi tay thao tác, âm thanh ASMR giòn rụm và giọng dẫn đời thường.",
            "Bán đa ngành hàng: Từ đồ ăn vặt (bánh tráng Catsky, xốt Tanzy) đến đồ gia dụng (khăn lau pet, gối chữ U, túi chống nước Dorota).",
            "Không livestream bán hàng, thuần chuyển đổi qua video ngắn gắn giỏ hàng vàng."
        ]
    },
    {
        "handle": "riviulv1",
        "name": "Rì viu Lv1 (@riviulv1)",
        "niche": "Tech Gadgets, Phụ kiện & Đồ tiện ích nhỏ",
        "style": "POV Mặt bàn / Macro góc quay tay / Voiceover nhanh, dứt khoát",
        "introvert_score": 96,
        "affiliate_score": 94,
        "conversion_power": "RẤT CAO (5.8k đơn cáp sạc, 2.1k đơn cường lực)",
        "price_tier": "Bình dân & Tầm trung (50k - 400k)",
        "fit_verdict": "🔥 HOÀN HẢO (TOP 1 CHO TECH & GADGETS)",
        "reasons": [
            "Format bàn làm việc tối giản (Desk Flat-lay / Macro), không lộ mặt.",
            "Tập trung bẻ gãy nỗi đau tức thì: sạc nóng máy, dây đứt ngầm, dán cường lực lệch bụi.",
            "Tốc độ ra đòn nhanh, nhịp điệu dứt khoát, gắn giỏ hàng tự nhiên."
        ]
    },
    {
        "handle": "kienreview90",
        "name": "Kiên Review (@kienreview90)",
        "niche": "Kiểm chứng sự thật quảng cáo (Gia dụng, Tiện ích, Đồ lạ)",
        "style": "Màn hình chia đôi (Split-Screen) / Trải nghiệm thực chứng",
        "introvert_score": 75,
        "affiliate_score": 90,
        "conversion_power": "HUYỀN THOẠI (Triệu view, độ tin cậy tuyệt đối)",
        "price_tier": "Đa dạng (30k - 500k)",
        "fit_verdict": "⭐ THÍCH HỢP CHO DÒNG VIDEO 'THỰC HƯ QUẢNG CÁO'",
        "reasons": [
            "Công thức Split-screen: Nửa dưới là video quảng cáo ảo, nửa trên là tay/người thực tế test.",
            "Hook bẻ gãy nghi ngờ cực mạnh ('Trên mạng quảng cáo thế này, mua về xem có đúng không').",
            "Có thể áp dụng dưới dạng Faceless (chỉ cần quay tay test công năng)."
        ]
    },
    {
        "handle": "gear_vn_setup",
        "name": "Minh Setup Góc Làm Việc (@gear_vn_setup)",
        "niche": "Workspace, Bàn phím cơ & Đồ decor",
        "style": "B-roll Cinematic / ASMR Thocky / Mood ánh sáng ấm",
        "introvert_score": 95,
        "affiliate_score": 88,
        "conversion_power": "TỐT (480M GMV/28d, 4.1k đơn/tháng)",
        "price_tier": "Tầm trung (150k - 800k)",
        "fit_verdict": "✨ PHÙ HỢP CHO DÒNG SETUP WORKSPACE",
        "reasons": [
            "Không bao giờ xuất hiện khuôn mặt; chỉ quay các góc bàn, gõ phím cơ, bật đèn thanh treo screenbar.",
            "Tập trung kích thích cảm xúc thẩm mỹ và sự thỏa mãn thị giác/thính giác."
        ]
    },
    {
        "handle": "home_smart_life",
        "name": "Gia Dụng Thông Minh (@home_smart_life)",
        "niche": "Tẩy rửa, Đồ tiện ích gia đình & Nhà bếp",
        "style": "Before/After Visual Shock / Demo tác dụng nhanh",
        "introvert_score": 99,
        "affiliate_score": 92,
        "conversion_power": "CAO (620M GMV/28d, 5.9k đơn)",
        "price_tier": "Bình dân (<150k)",
        "fit_verdict": "🧼 PHÙ HỢP CHO DÒNG TẨY RỬA & GIA DỤNG NHỎ",
        "reasons": [
            "Format 100% không người: Xịt bọt lên cặn bẩn -> 3 giây sau gạt sạch bóng loáng.",
            "Giá trị chuyển đổi trực quan cực cao, kích thích mua bốc đồng vì thấy kết quả ngay lập tức."
        ]
    }
]

print(json.dumps(creators_evaluated, indent=2, ensure_ascii=False))
