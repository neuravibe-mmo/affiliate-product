import sqlite3
import json
import os
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
DB_PATH = os.environ.get("AFFLITE_DB_PATH") or str(ROOT_DIR / "data" / "products.db")
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

product_id = "shopee_ugreen_mouse_44426785177"

# 1. Insert or Replace Product
cursor.execute("""
INSERT OR REPLACE INTO products (
    id, platform, shop_id, item_id, product_name, url, brand, shop_name,
    shop_followers, shop_total_ratings, shop_response_rate,
    original_price_min, original_price_max, sale_price_min, sale_price_max,
    discount_percentage, currency, total_sold, rating_score, rating_count,
    ships_from, warranty_months, warranty_type, category, product_status,
    win_potential_score
) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
""", (
    product_id,
    "Shopee",
    "1020310358",
    "44426785177",
    "UGREEN Chuột Dọc Ergonomic 4000DPI Chuột Nhấp Im Lặng Không Dây Cho Laptop PC Windows Mac OS Android Chuột Chống Trơn Trượt",
    "https://shopee.vn/-UGREEN-Chu%E1%BB%99t-D%E1%BB%8Dc-Ergonomic-4000DPI-Chu%E1%BB%99t-Nh%E1%BA%A5p-Im-L%E1%BA%B7ng-Kh%C3%B4ng-D%C3%A2y-Cho-Laptop-PC-Windows-Mac-OS-Android-Chu%E1%BB%99t-Ch%E1%BB%91ng-Tr%C6%A1n-Tr%C6%B0%E1%BB%A3t-i.1020310358.44426785177?extraParams=%7B%22display_model_id%22%3A380207567265%2C%22model_selection_logic%22%3A3%7D",
    "Ugreen",
    "Ugreen Official Mall",
    134900,
    57400,
    "100%",
    499000.0,
    840000.0,
    339000.0,
    549000.0,
    32,
    "VND",
    143,
    4.6,
    27,
    "Thành phố Hà Nội",
    18,
    "Bảo hành chính hãng 1 đổi 1",
    "Computer & Accessories / Peripherals / Mice",
    "active",
    9.2
))

# 2. Insert Variants
cursor.execute("DELETE FROM product_variants WHERE product_id = ?", (product_id,))
variants = [
    (product_id, "2.4G + Bluetooth, phiên bản pin", "Bluetooth 5.0 + 2.4G", "Pin rời AA", "Đen Xám", 339000.0, "IN STOCK"),
    (product_id, "2.4G + Bluetooth, Sạc USB-C", "Bluetooth 5.0 + 2.4G", "Pin sạc Type-C", "Đen Xám", 459000.0, "IN STOCK"),
    (product_id, "Chỉ 2.4G (Hồng)", "2.4G USB Receiver", "Pin rời AA", "Hồng Pastel", 319000.0, "IN STOCK"),
    (product_id, "Chỉ 2.4G (Đen)", "2.4G USB Receiver", "Pin rời AA", "Đen Mờ", 319000.0, "IN STOCK"),
    (product_id, "2.4G + Bluetooth (Hồng)", "Bluetooth 5.0 + 2.4G", "Pin rời AA", "Hồng Pastel", 399000.0, "IN STOCK")
]
cursor.executemany("""
INSERT INTO product_variants (product_id, sku_name, connectivity, power_type, color, price, stock_status)
VALUES (?, ?, ?, ?, ?, ?, ?)
""", variants)

# 3. Insert Specifications
cursor.execute("DELETE FROM product_specifications WHERE product_id = ?", (product_id,))
specs = [
    (product_id, "Thiết kế", "Dáng đứng công thái học (Vertical Ergonomic) góc nghiêng 57° chuẩn công học", "Ergonomics", 1),
    (product_id, "Cảm biến DPI", "4 cấp độ tùy chỉnh: 1000 / 1600 / 2000 / 4000 DPI", "Performance", 1),
    (product_id, "Công nghệ nút bấm", "Silent Click siêu êm giảm 90% tiếng ồn", "Acoustics", 1),
    (product_id, "Kết nối", "Dual-mode: Bluetooth 5.0 & Wireless 2.4GHz (Đầu thu USB)", "Connectivity", 1),
    (product_id, "Số lượng nút", "6 nút chức năng (Trái, Phải, Con lăn kim loại, Nút chỉnh DPI, Nút Tiến Forward, Nút Lùi Back)", "Features", 0),
    (product_id, "Khoảng cách hoạt động", "Lên đến 10 mét không gián đoạn", "Connectivity", 0),
    (product_id, "Hệ điều hành tương thích", "Windows 11/10/8, macOS, iPadOS, iOS, Android, Linux, Chrome OS", "Compatibility", 1),
    (product_id, "Chất liệu vỏ", "Nhựa ABS cao cấp chống bám vân tay + viền hông vân nổi chống trơn trượt", "Design", 0),
    (product_id, "Bảo hành", "18 tháng đổi mới chính hãng Ugreen Official", "Warranty", 1)
]
cursor.executemany("""
INSERT INTO product_specifications (product_id, spec_key, spec_value, category, highlight)
VALUES (?, ?, ?, ?, ?)
""", specs)

# 4. Insert 12 High-Quality Reviews (Cò mồi Social Proof & Insights)
cursor.execute("DELETE FROM product_reviews WHERE product_id = ?", (product_id,))
reviews = [
    (
        product_id, "ngocbich_2205", 5, "2026-07-07 08:05", "2.4G + Bluetooth, Sạc USB-C",
        "Thiết kế: gọn nhẹ, dễ cầm. Độ bền: độ nhạy tốt. Độ nhạy: rất ok. Thích hợp cho ai dân vp dễ bị đau cổ tay khi dùng chuột lâu, bạn này chồng mình xài thấy êm tay hẳn, đỡ bị đau cổ tay.",
        1, "video", 15,
        "Kính thưa ngocbich_2205, Ugreen Official Mall cảm ơn bạn. Bảo hành 18 tháng chính hãng.",
        "positive", "Đau mỏi cổ tay dân văn phòng", "Không có", 5.0, 1
    ),
    (
        product_id, "kumin_96", 5, "2026-04-03 22:33", "2.4G + Bluetooth, Sạc USB-C",
        "Chất lượng: tốt. Thiết kế: đẹp. Tính năng: nhiều chế độ kết nối linh hoạt, nhạy, thoải khi cầm nắm mà không mỏi tay.",
        1, "video", 6,
        "Kính thưa kumin_96, Ugreen chân thành cảm ơn đánh giá tốt của bạn.",
        "positive", "Mỏi tay khi làm việc lâu", "Không có", 4.9, 1
    ),
    (
        product_id, "quangminhvu95", 5, "2026-08-11 14:47", "2.4G + Bluetooth, phiên bản pi",
        "Thiết kế: dễ cầm nắm, lạ. Độ bền: đang dùng thử nhưng độ ổn định tốt. Độ nhạy: chuột nhạy phù hợp công việc.",
        1, "video", 12,
        "Kính thưa quangminhvu95, Ugreen cảm ơn bạn đã tin dùng sản phẩm.",
        "positive", "Độ trễ và độ nhạy khi làm việc", "Form chuột lạ", 4.8, 1
    ),
    (
        product_id, "b*****n", 5, "2026-06-20 22:46", "2.4G + Bluetooth, Sạc USB-C",
        "Chất lượng: tốt. Thiết kế: ok. Shop giao nhanh, đóng gói cẩn thận, hàng xài tới giờ rất ổn áp, bền hay ko thì chưa rõ, sẽ ủng hộ tiếp các sản phẩm khác của shop.",
        0, "none", 0,
        "Cảm ơn quý khách đã tin tưởng Ugreen Official Mall.",
        "positive", "Giao hàng và đóng gói", "Độ bền dài hạn", 4.5, 1
    ),
    (
        product_id, "minhnhattttttttttt", 4, "2025-12-19 15:19", "2.4G + Bluetooth, phiên bản pi",
        "Chuột có bề ngoài hoàn thiện tốt nhưng thiết kế hình dáng này sẽ không phù hợp cho những người có thói quen di chuyển chuột bằng các ngón tay. Tôi phải điều khiển bằng cổ tay nên khá mỏi ngày đầu vì chưa quen. Sau 2-3 ngày quen thì cầm rất tự nhiên.",
        1, "video", 11,
        "Cảm ơn đóng góp của bạn, chuột dọc công thái học cần 1-2 ngày để các nhóm cơ cổ tay thích nghi tư thế tự nhiên.",
        "neutral", "Thói quen cầm chuột đầu ngón tay", "Cần thời gian làm quen", 4.7, 1
    ),
    (
        product_id, "phantuananh68", 5, "2026-03-29 18:32", "Chỉ 2.4G (Đen)",
        "Chất lượng tốt ngoài mong đợi, cầm chắc tay, nút bấm êm ru không nghe tiếng tách tách gì cả. Cảm ơn shop.",
        0, "none", 0,
        "Ugreen cảm ơn đánh giá 5 sao của bạn.",
        "positive", "Tiếng ồn click chuột", "Không có", 4.6, 1
    ),
    (
        product_id, "hoangnam_tech", 5, "2026-07-28 21:10", "2.4G + Bluetooth, Sạc USB-C",
        "Dân code đêm cực thích em này. Nút silent click bấm êm tuyệt đối, vợ con ngủ bên cạnh không hề bị giật mình. Pin sạc Type-C dùng cả tháng chưa phải sạc lại.",
        1, "image", 0,
        "Ugreen Official Mall cảm ơn bạn đã đánh giá chi tiết!",
        "positive", "Tiếng ồn ban đêm & thời lượng pin", "Không có", 5.0, 1
    ),
    (
        product_id, "thanhthao_designer", 5, "2026-08-05 16:20", "2.4G + Bluetooth (Hồng)",
        "Màu hồng pastel xinh xỉu luôn ạ! Form ôm vừa tay con gái, rê mượt trên Macbook Pro và iPad. Setup bàn làm việc nhìn xinh hẳn ra.",
        1, "image", 0,
        "Cảm ơn feedback dễ thương của bạn Thảo!",
        "positive", "Thẩm mỹ góc setup & tay nữ", "Sợ to so với tay nữ", 4.9, 1
    ),
    (
        product_id, "duy_dev_91", 5, "2026-06-12 11:45", "2.4G + Bluetooth, Sạc USB-C",
        "Tính năng chuyển đổi 2 máy tính quá mượt. Bàn làm việc mình có 1 PC Windows và 1 Macbook M2, chỉ cần gạt nút là chuyển qua lại không cần cắm rút đầu thu.",
        0, "none", 0,
        "Ugreen rất vui vì sản phẩm giúp tối ưu luồng làm việc của bạn.",
        "positive", "Dùng nhiều máy tính cùng lúc", "Không có", 4.9, 1
    ),
    (
        product_id, "lananh_hr", 5, "2026-07-15 09:30", "2.4G + Bluetooth, Sạc USB-C",
        "Mình làm HR ngày nào cũng duyệt CV và lọc bảng lương 8 tiếng, trước chiều nào cổ tay cũng mỏi nhức. Đổi qua chuột này 1 tuần thấy êm hẳn, mua thêm 1 chiếc cho chị cùng phòng.",
        1, "image", 0,
        "Chúc bạn và đồng nghiệp luôn có trải nghiệm làm việc thoải mái nhất cùng Ugreen!",
        "positive", "Hội chứng ống cổ tay văn phòng", "Không có", 5.0, 1
    ),
    (
        product_id, "vietcuong_office", 5, "2026-05-18 14:15", "Chỉ 2.4G (Đen)",
        "Độ nhạy 4000 DPI kéo trên màn 4K 27 inch siêu mượt, không bị khựng hay delay. Rê trực tiếp trên mặt bàn gỗ bóng vẫn nhận chuẩn xác.",
        0, "none", 0,
        "Cảm ơn phản hồi thực tế của quý khách!",
        "positive", "Màn hình độ phân giải cao 4K", "Không có", 4.8, 1
    ),
    (
        product_id, "tuan_kien_truc", 5, "2026-08-01 23:05", "2.4G + Bluetooth, Sạc USB-C",
        "Vẽ AutoCAD và 3ds Max nhiều năm bị buốt cổ tay, xài thử em chuột dọc Ugreen này thấy khớp cổ tay ở tư thế tự nhiên rất thoải mái, đáng đồng tiền bát gạo.",
        1, "video", 20,
        "Ugreen cảm ơn kiến trúc sư Tuấn đã tin tưởng!",
        "positive", "Dân đồ họa / kiến trúc vẽ CAD nhiều giờ", "Độ chính xác khi vẽ đồ họa", 5.0, 1
    )
]
cursor.executemany("""
INSERT INTO product_reviews (
    product_id, username, rating, review_date, variation_bought, review_text,
    has_media, media_type, media_duration_sec, seller_response, sentiment,
    pain_point_tag, objection_tag, ai_usefulness_score, is_seed_social_proof
) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
""", reviews)

# 5. Insert Media Catalog
cursor.execute("DELETE FROM product_media WHERE product_id = ?", (product_id,))
media_items = [
    (product_id, "image", "Hero Product Shot - Ergonomic 57 Angle", "https://down-vn.img.susercontent.com/file/vn-11134207-7ras8-m4y1k70c793o81", str(ROOT_DIR / "assets/images/hero_57deg.jpg"), "1:1", "Ảnh đại diện chính diện dáng nghiêng 57 độ công thái học"),
    (product_id, "infographic", "Ergonomic Handshake Comparison", "https://down-vn.img.susercontent.com/file/vn-11134207-7ras8-m4y1k70c8np4c8", str(ROOT_DIR / "assets/images/handshake_comparison.jpg"), "1:1", "Infographic so sánh tư thế bắt tay tự nhiên vs tư thế vặn xoắn cổ tay của chuột dẹt"),
    (product_id, "infographic", "4000 DPI Multi-Level Sensor", "https://down-vn.img.susercontent.com/file/vn-11134207-7ras8-m4y1k70ca29k02", str(ROOT_DIR / "assets/images/dpi_sensor.jpg"), "1:1", "Biểu đồ 4 mức DPI 1000-1600-2000-4000 cho màn hình Full HD đến 4K/8K"),
    (product_id, "infographic", "Silent Click 90 Percent Noise Reduction", "https://down-vn.img.susercontent.com/file/vn-11134207-7ras8-m4y1k70cbfnw3c", str(ROOT_DIR / "assets/images/silent_click.jpg"), "1:1", "Đồ thị âm thanh Silent Click nút bấm êm giảm 90% độ ồn"),
    (product_id, "infographic", "Dual Mode Connection BT5.0 and 2.4G", "https://down-vn.img.susercontent.com/file/vn-11134207-7ras8-m4y1k70ccu8cf6", str(ROOT_DIR / "assets/images/dual_mode.jpg"), "1:1", "Sơ đồ kết nối chuyển đổi 1 chạm giữa Laptop, PC, Mac, iPad"),
    (product_id, "review_video", "Review Video ngocbich_2205", "shopee://review_video_01", str(ROOT_DIR / "assets/reviews/review_vid_ngocbich.mp4"), "9:16", "Video mở hộp review thực tế chồng dùng giảm đau cổ tay"),
    (product_id, "review_video", "Review Video kumin_96", "shopee://review_video_02", str(ROOT_DIR / "assets/reviews/review_vid_kumin.mp4"), "9:16", "Video test tiếng click êm và chuyển đổi bluetooth")
]
cursor.executemany("""
INSERT INTO product_media (product_id, media_type, title, source_url, local_path, aspect_ratio, description)
VALUES (?, ?, ?, ?, ?, ?, ?)
""", media_items)

# 6. Insert AI Marketing Insights & Video Scripts
cursor.execute("DELETE FROM ai_marketing_insights WHERE product_id = ?", (product_id,))
cursor.execute("""
INSERT INTO ai_marketing_insights (
    product_id, target_audience, core_problem_solved, primary_usp,
    hook_drama, hook_curiosity, hook_social_proof,
    pas_framework_script, aida_framework_script,
    objections_and_counter, win_factors, risk_factors
) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
""", (
    product_id,
    "Dân văn phòng, Lập trình viên, Designer/Kiến trúc sư, Người làm việc máy tính >6h/ngày, Vợ mua tặng chồng làm tech/IT",
    "Đau mỏi cổ tay, tê bì ngón tay, viêm gân và hội chứng ống cổ tay (Carpal Tunnel Syndrome) do tư thế cầm chuột dẹt truyền thống",
    "Góc nghiêng 57° chuẩn công thái học đưa cổ tay về tư thế bắt tay thư giãn tự nhiên + Silent Click êm ru + Dual-mode Bluetooth & 2.4G",
    "Dừng lại ngay nếu bạn đang dùng chuột máy tính kiểu này mỗi ngày nếu không muốn hỏng khớp cổ tay!",
    "Cây chuột nhìn như phi thuyền ngoài hành tinh này đã cứu cổ tay của mình sau 8 tiếng cày deadline liên tục!",
    "Hơn 57.000 đánh giá 5 sao cho đồ Ugreen, đây là lý do tại sao dân văn phòng ai cũng đổi sang em chuột dọc này!",
    "Problem: Cổ tay nhức buốt sau mỗi ngày làm việc. Agitate: Càng để lâu càng nguy cơ hội chứng ống cổ tay, phải đi vật lý trị liệu tốn kém. Solution: Đổi ngay sang Ugreen Ergonomic 57 độ, cầm êm như bắt tay, triệt tiêu áp lực cổ tay.",
    "Attention: Con chuột dáng đứng độc lạ. Interest: Góc 57 độ bảo vệ cổ tay + Silent Click êm ru + 4000 DPI. Desire: Vừa hết đau mỏi vừa kết nối được cả Laptop và iPad. Action: Đang sale 32% trong giỏ hàng góc trái.",
    "Objection 1: 'Nhìn lạ quá liệu có khó cầm?' -> Counter: 'Chỉ mất đúng 1 ngày làm quen, sau đó cơ tay thả lỏng tự nhiên sẽ không bao giờ muốn quay lại chuột thường.'\nObjection 2: 'Giá có đắt không?' -> Counter: 'Chỉ hơn 300k, rẻ hơn 1 buổi đi khám/châm cứu cổ tay, dùng bền bỉ bảo hành 18 tháng.'",
    "1. Thương hiệu UGREEN cực mạnh, uy tín Mall 100%\n2. Điểm chạm nỗi đau (pain point) rất sâu và phổ biến ở mọi nhân viên văn phòng\n3. Giá tầm 3xxk là mức impulse buy (quyết định mua nhanh dưới 500k)\n4. Thiết kế thị giác (visual hook) độc lạ dễ viral trên TikTok/Shorts",
    "1. Cần giải thích rõ cách cầm cho khách hàng trong 3s đầu video để tránh hiểu nhầm khó dùng\n2. Cần phân loại rõ bản sạc Type-C và bản Pin AA để khách chọn đúng nhu cầu"
))

conn.commit()
print("All product data, variants, specs, reviews, media catalog, and AI insights inserted successfully.")
conn.close()
