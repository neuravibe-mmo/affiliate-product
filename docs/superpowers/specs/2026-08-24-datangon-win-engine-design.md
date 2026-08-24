# Design Spec: Datangon-Inspired Product Opportunity & Lifecycle Engine (`afflite.win_engine`)

**Tác giả:** Antigravity / AI Agent  
**Ngày lập:** 24/08/2026  
**Trạng thái:** Approved by User  
**Tích hợp:** `afflite-master`, `affiliate-marketplace` MCP server, TodyFactory Video (`http://video.localhost:8989`)

---

## 1. Tổng quan & Mục tiêu

Giải mã và xây dựng lại động cơ đánh giá và phân loại cơ hội sản phẩm Affiliate TMĐT (TikTok Shop, Shopee) lấy cảm hứng từ hệ thống **Datangon.com**, giải quyết triệt để bài toán:
1. **Phân loại chính xác 4 trạng thái cơ hội thị trường**:
   - 🟢 **`Vào ngay`** (Blue Ocean Growth / Early Mover Advantage)
   - 🟡 **`Đang hot`** (Peak Liquidity / High Competition)
   - 🔴 **`Né ra`** (Saturated Decay / Low Creator Yield)
   - ⚪ **`Đang giảm`** (Zombie / Inactive Drop)
2. **Cơ chế dự phòng 3 tầng (3-Tier Fallback)**: Đảm bảo vận hành mượt mà 100% ngay cả khi hết hạn hoặc không có gói dữ liệu FastMoss trả phí.
3. **Tích hợp sâu TodyFactory Video (`http://video.localhost:8989`)**: Tự động sinh `opportunity_badge`, `velocity_ratio`, `market_insight` và cấu hình **Góc quay & Hook kịch bản CRO** phù hợp theo từng vòng đời sản phẩm.

---

## 2. Mô hình Chỉ số Thị trường (Market Indicators & Mathematical Vectors)

### 2.1. Các Biến số Đầu vào:
- $O_{30}$: Số đơn hàng trong 30 ngày qua (`đơn 30n`).
- $GMV_{30}$: Doanh thu 30 ngày (`GMV 30n`).
- $S_{total}$: Tổng số lượng đã bán từ trước đến nay (`Đã bán`).
- $V$: Tỷ số tốc độ tăng trưởng (**Velocity Ratio**, e.g. `1.25x`, `0.87x`, `0.02x`).
- $R_{vid}$: Tỷ lệ video mới tạo trong 30 ngày (`video mới 30n %`).
- $C_{rate}$: Tỷ lệ hoa hồng liên kết (`% hoa hồng`).
- $Rating$: Điểm đánh giá sao trung bình ($4.0 - 5.0\star$).
- $\text{Trend}_{orders}$: Xu hướng biến động đơn hàng 30n (Dốc lên $\uparrow$, Ngang $\rightarrow$, Dốc xuống $\downarrow$).
- $\text{Trend}_{videos}$: Đường cong xu hướng phát sinh video 90n (Mới nhú, Đỉnh đồi, Lao dốc, Phẳng đáy).

### 2.2. Chỉ số Phái sinh:
1. **Công thức Tốc độ Tăng trưởng $V$ (khi thiếu số liệu gốc):**
   $$V = \frac{O_{30}}{\max\left(1, \frac{S_{total}}{\max(1, \text{tuổi đời SP tính theo tháng})}\right)}$$
2. **Chỉ số Bão hòa Creator ($S_c$ - Saturation Index):**
   $$S_c = \frac{\text{Tổng lượng video cạnh tranh}}{\max(1, O_{30})}$$
   - $S_c < 0.05$: Ít video, nhiều đơn $\rightarrow$ Cực dễ ăn hoa hồng cho creator mới.
   - $S_c > 0.20$: Quá nhiều video tranh giành số đơn hạn chế $\rightarrow$ Doanh thu trung bình trên mỗi video sụt giảm mạnh.

---

## 3. Ma trận Phân loại 4 Trạng thái (Rule Matrix)

| Trạng thái | Điều kiện Toán học | Câu Nhận định Hành động (Actionable Insight) | Góc Hook Video Đề xuất |
| :--- | :--- | :--- | :--- |
| 🟢 **`Vào ngay`** | • $V \ge 1.10x$<br>• $\text{Trend}_{orders} = \uparrow$<br>• $R_{vid} \ge 20\%$ HOẶC $S_{total} < 50.000$<br>• $Rating \ge 4.2\star$ | *"Cơ hội đang mở: nhu cầu tăng, còn ít người bán — vào sớm có lợi thế."* | **Bí mật / Mới lạ:** *"Món đồ tiện ích mới toanh giải quyết vấn đề X mà 99% mọi người chưa biết..."* |
| 🟡 **`Đang hot`** | • $GMV_{30} \ge 1.000.000.000 \text{ VNĐ}$ HOẶC $O_{30} \ge 10.000$<br>• $S_{total} \ge 50.000$<br>• $V \ge 0.85x$ | *"Thị trường lớn, đang bán chạy — nhưng cạnh tranh cũng cao hơn."* | **Kiểm chứng Cơn sốt:** *"Tại sao món này bán chạy hơn 50.000 cái trong tháng qua? Có thực sự tốt như đồn?"* |
| 🔴 **`Né ra`** | • $S_{total} \ge 20.000$<br>• $V < 1.00x$ VÀ $\text{Trend}_{orders} = \downarrow$<br>• $R_{vid} < 20\%$ (đặc biệt $< 10\%$)<br>• $S_c$ bão hòa cao | *"Từng hot, nay quá nhiều người bán, thu nhập mỗi creator đã thấp."* | **Cảnh báo Bão hòa:** Hạn chế đầu tư video trừ khi có góc biến tấu hoàn toàn đột phá. |
| ⚪ **`Đang giảm`** | • $V < 0.10x$ ($0.00x - 0.02x$)<br>• $O_{30} < 100 \text{ đơn}$ (hầu như không có đơn)<br>• $R_{vid} \approx 0\%$ | *"Đang bán chậm lại, gần như không có đơn trong 30 ngày qua."* | Không khuyến nghị tạo video. |

---

## 4. Cơ chế Dự phòng 3 Tầng (3-Tier Graceful Degradation Fallback)

```mermaid
flowchart TD
    Req["Yêu cầu Phân loại Sản phẩm"] --> CheckFM{"Có dữ liệu FastMoss trả phí?"}
    
    CheckFM -- "CÓ" --> Tier1["🟢 Tier 1: Full Precision\n• 30d GMV & 30d Orders chính xác\n• % Video mới 30n & Đường cong Video 90n\n• Saturation Index chuẩn xác"]
    
    CheckFM -- "HẾT HẠN / KHÔNG" --> CheckNative{"Có dữ liệu TikTok Shop / Shopee?"}
    
    CheckNative -- "CÓ" --> Tier2["🟡 Tier 2: Native E-commerce Fallback (Miễn phí 100%)\n• V = Đơn 30n / Trung bình tháng\n• Dùng Review Velocity làm Proxy cho Video Freshness\n• Lấy hoa hồng từ Affiliate Catalog"]
    
    CheckNative -- "KHÔNG" --> Tier3["🔵 Tier 3: SQLite Cache / Minimal Heuristics\n• Đọc snapshot lưu trong SQLite\n• Trích xuất thông tin tối thiểu (Rating, Total Sold)"]
```

1. **Tier 1 (FastMoss Live/DB Data):** Sử dụng đầy đủ 100% metrics chi tiết (30d GMV, 30d orders, % video mới, sparklines).
2. **Tier 2 (TikTok Shop / Shopee Native Fallback):**
   - Lấy `sold_monthly` và `total_sold` từ Shopee / TikTok Shop API / Crawlers miễn phí.
   - Sử dụng **Review Velocity ($\Delta R_{30d} / R_{total}$)** làm đại lượng Proxy thay thế cho $R_{vid}$.
3. **Tier 3 (Offline Snapshot Cache):** Đọc bản ghi lưu trữ trước đó trong SQLite (`data/products.db`), gắn nhãn nguồn `[Cached/Proxy]`.

---

## 5. Tích hợp TodyFactory Video (`http://video.localhost:8989`)

### 5.1. Cấu trúc Metadata Video Project (`project.json`):
```json
{
  "project_id": "tiktok_lamy_combo_10_goi_1972",
  "product_title": "[GÓI TO] (Live) Combo 10 gói 100 tờ khăn ướt LAMY",
  "opportunity_evaluation": {
    "badge": "VÀO NGAY",
    "badge_color": "green",
    "opportunity_score": 88.5,
    "velocity_ratio": 1.16,
    "orders_30d": 27200,
    "gmv_30d_vnd": 4800000000,
    "new_videos_ratio_30d": 0.44,
    "commission_rate": 0.10,
    "insight": "Cơ hội đang mở: nhu cầu tăng, còn ít người bán — vào sớm có lợi thế.",
    "recommended_hook_type": "SECRET_NEW_DISCOVERY",
    "suggested_hook_line": "Bí mật đằng sau combo 10 gói khăn ướt LAMY đang sốt xình xịch..."
  }
}
```

### 5.2. Luồng Bridge Tự động:
* Hàm `afflite.video_factory_bridge.create_videofactory_project` sẽ tự động gọi `afflite.win_engine.classifier.evaluate_product` để inject khối `opportunity_evaluation` vào project.
* Web UI tại `http://video.localhost:8989` sẽ hiển thị badge nổi bật cùng các chỉ số trực quan.

---

## 6. Cấu trúc Module Code & Giao diện

```
afflite/
├── win_engine/
│   ├── __init__.py          # Export evaluate_product, classify_lifecycle, scan_opportunities
│   ├── classifier.py        # Thuật toán ma trận 4 trạng thái & tính điểm Opportunity Score
│   ├── indicators.py        # Tính toán Velocity, Saturation Index, Proxy Fallbacks
│   ├── formatter.py         # Trình hiển thị Rich Console table + Sparklines + JSON/HTML
│   └── cli.py               # Subcommands CLI: audit, scan, explain
├── video_factory_bridge.py  # Nâng cấp inject opportunity evaluation vào VideoFactory
└── mcp_server.py            # Đăng ký MCP tool: evaluate_product_opportunity, get_winning_recommendations
```

### 6.1. CLI Commands:
- `afflite win-engine audit <product_id_or_url>`: Đánh giá chi tiết 1 sản phẩm kèm bảng màu Rich và nhận định hành động.
- `afflite win-engine scan --category "Nhà cửa" --status "Vào ngay"`: Quét và lọc danh sách sản phẩm cơ hội cao trong database.

### 6.2. MCP Tools:
- `evaluate_product_opportunity(product_id: str, platform: str)`: Trả về JSON đánh giá 4 trạng thái, điểm cơ hội và hook video.
- `get_winning_recommendations(category: str, limit: int)`: Lọc top sản phẩm `Vào ngay` để AI agent lên lịch dựng video tự động.

---

## 7. Kế hoạch Kiểm thử (Testing Strategy)

1. **Ground Truth Test Suite (`tests/test_win_engine.py`):**
   - Test ca 🟢 **`Vào ngay`**: Khăn ướt LAMY ($V = 1.16x, O_{30} = 27.2K, R_{vid} = 44\%$).
   - Test ca 🟡 **`Đang hot`**: Khăn giấy TopGia ($O_{30} = 346.5K, GMV = 22.5T, V = 0.87x$).
   - Test ca 🔴 **`Né ra`**: Nước tẩy bồn cầu Flashman ($S_{total} = 1.7M, V = 0.92x, R_{vid} = 1\%$).
   - Test ca ⚪ **`Đang giảm`**: Đèn đội đầu D1-SK ($V = 0.02x, R_{vid} = 0\%, O_{30} = 0$).
2. **Fallback Resilience Test:**
   - Test phân loại chính xác khi khuyết trường dữ liệu FastMoss (sử dụng Review Velocity và dữ liệu sàn thuần).
3. **VideoFactory Bridge Integration Test:**
   - Kiểm tra `project.json` được sinh ra chứa đầy đủ các trường `opportunity_evaluation`.
