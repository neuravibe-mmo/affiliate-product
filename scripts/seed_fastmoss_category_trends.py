#!/usr/bin/env python3
"""
Seed realistic FastMoss Category Trends dataset for VN region
"""
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from afflite.fastmoss_trends_db import (
    init_trends_db,
    start_crawl_session,
    save_category_snapshot,
    update_analytics_for_session,
    finish_crawl_session,
    DEFAULT_TRENDS_DB_PATH
)

MOCK_VN_CATEGORIES = [
    {"rank": 1, "name": "Váy & Đầm Nữ Thiết Kế", "path": "Thời Trang Nữ / Váy & Đầm", "trend": "UP", "trend_text": "+38.5%", "trend_val": 38.5, "heat": 99.4, "imps": 34200000, "likes": 1850000, "shares": 340000, "comments": 89000},
    {"rank": 2, "name": "Son Kem Lì & Son Dưỡng Đổi Màu", "path": "Chăm Sóc Sắc Đẹp / Trang Điểm Môi", "trend": "UP", "trend_text": "+24.2%", "trend_val": 24.2, "heat": 98.7, "imps": 28900000, "likes": 1420000, "shares": 290000, "comments": 76000},
    {"rank": 3, "name": "Giá Đỡ Laptop & Phụ Kiện Bàn Làm Việc", "path": "Máy Tính & Văn Phòng / Giá Đỡ", "trend": "UP", "trend_text": "+45.0%", "trend_val": 45.0, "heat": 97.2, "imps": 21500000, "likes": 980000, "shares": 210000, "comments": 54000},
    {"rank": 4, "name": "Nồi Chiên Không Dầu & Phụ Kiện Nướng", "path": "Thiết Bị Gia Dụng / Bếp", "trend": "UP", "trend_text": "+18.3%", "trend_val": 18.3, "heat": 95.8, "imps": 19400000, "likes": 870000, "shares": 180000, "comments": 42000},
    {"rank": 5, "name": "Áo Thun Unisex Form Rộng Basic", "path": "Thời Trang Nam / Áo Thun", "trend": "STABLE", "trend_text": "--", "trend_val": 0.0, "heat": 94.1, "imps": 18200000, "likes": 760000, "shares": 140000, "comments": 38000},
    {"rank": 6, "name": "Ốp Lưng Điện Thoại Magsafe Chống Va Đập", "path": "Điện Thoại & Phụ Kiện / Ốp Lưng", "trend": "UP", "trend_text": "+31.0%", "trend_val": 31.0, "heat": 93.6, "imps": 16800000, "likes": 690000, "shares": 160000, "comments": 35000},
    {"rank": 7, "name": "Bình Giữ Nhiệt Khắc Tên Cao Cấp", "path": "Đồ Gia Dụng / Bình & Ly Giữ Nhiệt", "trend": "NEW", "trend_text": "Mới", "trend_val": 0.0, "heat": 92.5, "imps": 15400000, "likes": 620000, "shares": 130000, "comments": 29000},
    {"rank": 8, "name": "Kem Chống Nắng Phổ Rộng Kiềm Dầu", "path": "Chăm Sóc Sắc Đẹp / Chăm Sóc Da", "trend": "UP", "trend_text": "+15.8%", "trend_val": 15.8, "heat": 91.9, "imps": 14800000, "likes": 580000, "shares": 115000, "comments": 27000},
    {"rank": 9, "name": "Tai Nghe Bluetooth Không Dây Pin Trâu", "path": "Thiết Bị Âm Thanh / Tai Nghe", "trend": "DOWN", "trend_text": "-4.2%", "trend_val": -4.2, "heat": 90.2, "imps": 13900000, "likes": 510000, "shares": 98000, "comments": 24000},
    {"rank": 10, "name": "Đồ Ăn Vặt / Bánh Tráng Phơi Sương Cuộn", "path": "Thực Phẩm & Đồ Uống / Đồ Ăn Vặt", "trend": "UP", "trend_text": "+52.0%", "trend_val": 52.0, "heat": 89.8, "imps": 13200000, "likes": 490000, "shares": 105000, "comments": 31000},
    {"rank": 11, "name": "Túi Xách Nữ Kẹp Nách Da Mềm Retro", "path": "Túi Xách & Ví / Túi Xách Nữ", "trend": "UP", "trend_text": "+20.4%", "trend_val": 20.4, "heat": 88.5, "imps": 12100000, "likes": 440000, "shares": 87000, "comments": 22000},
    {"rank": 12, "name": "Kệ Để Giày Dép Thông Minh Gấp Gọn", "path": "Đồ Gia Dụng / Kệ & Giá Để Đồ", "trend": "NEW", "trend_text": "Mới", "trend_val": 0.0, "heat": 87.1, "imps": 11500000, "likes": 410000, "shares": 79000, "comments": 19000},
    {"rank": 13, "name": "Sữa Rửa Mặt Tạo Bọt Dịu Nhẹ", "path": "Chăm Sóc Sắc Đẹp / Làm Sạch Da", "trend": "STABLE", "trend_text": "+1.2%", "trend_val": 1.2, "heat": 86.4, "imps": 10800000, "likes": 380000, "shares": 72000, "comments": 17000},
    {"rank": 14, "name": "Bàn Phím Cơ Không Dây Custom RGB", "path": "Máy Tính & Văn Phòng / Bàn Phím", "trend": "UP", "trend_text": "+28.7%", "trend_val": 28.7, "heat": 85.9, "imps": 10200000, "likes": 360000, "shares": 81000, "comments": 21000},
    {"rank": 15, "name": "Đèn Hoàng Hôn Decor Phòng Ngủ RGB", "path": "Đèn & Thiết Bị Chiếu Sáng / Đèn Decor", "trend": "DOWN", "trend_text": "-8.5%", "trend_val": -8.5, "heat": 83.2, "imps": 9100000, "likes": 310000, "shares": 59000, "comments": 14000}
]

def seed():
    session_id = f"sess_fm_seed_vn_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    print(f"🌱 Seeding FastMoss Category Trends to `{DEFAULT_TRENDS_DB_PATH}`...")
    start_crawl_session(session_id, region="VN")
    
    for c in MOCK_VN_CATEGORIES:
        save_category_snapshot(session_id, "VN", 1, {
            "rank_position": c["rank"],
            "category_name": c["name"],
            "category_path": c["path"],
            "trend_direction": c["trend"],
            "trend_change_text": c["trend_text"],
            "trend_change_value": c["trend_val"],
            "heat_index": c["heat"],
            "impressions": c["imps"],
            "likes": c["likes"],
            "shares": c["shares"],
            "comments": c["comments"],
            "raw_json": "{}"
        })
    
    update_analytics_for_session(session_id, region="VN")
    finish_crawl_session(session_id, 1, len(MOCK_VN_CATEGORIES), "SUCCESS", "Initial seed data for VN trends")
    print(f"✅ Seeded {len(MOCK_VN_CATEGORIES)} categories successfully!")

if __name__ == "__main__":
    seed()
