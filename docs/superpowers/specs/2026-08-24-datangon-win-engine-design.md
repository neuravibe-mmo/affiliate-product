# Design Spec: Datangon-Inspired Product Opportunity & Lifecycle Engine (`afflite.win_engine`)

**Tác giả:** Antigravity / AI Agent  
**Ngày cập nhật:** 24/08/2026  
**Trạng thái:** Approved by User (Expanded with Ads Spending, Policy Risk, Commission Economics & Exception Handlers)  
**Tích hợp:** `afflite-master`, `affiliate-marketplace` MCP server, TodyFactory Video (`http://video.localhost:8989`)

---

## 1. Tổng quan & Mục tiêu Toàn diện

Giải mã và xây dựng động cơ đánh giá & phân loại cơ hội sản phẩm Affiliate TMĐT (TikTok Shop, Shopee) đa chiều, chuẩn xác cao lấy cảm hứng từ **Datangon.com**, tích hợp:
1. **Phân loại 4 trạng thái cơ hội thị trường**:
   - 🟢 **`Vào ngay`** (Blue Ocean Growth / Early Mover Advantage)
   - 🟡 **`Đang hot`** (Peak Liquidity / High Competition)
   - 🔴 **`Né ra`** (Saturated Decay / Low Creator Yield)
   - ⚪ **`Đang giảm`** (Zombie / Inactive Drop)
2. **Đánh giá Đa chiều 8 Trụ cột**:
   - **Ad Spending & Paid GMV vs Organic GMV**: Nhà bán hàng có chạy quảng cáo không? Spending lớn không? ROAS bao nhiêu? Có phải GMV đốt tiền không?
   - **Doanh số & Quy mô Doanh thu**: Đơn 30n ($O_{30}$), GMV 30n ($GMV_{30}$).
   - **Tỷ lệ Cạnh tranh & Bão hòa Video**: Saturation Index ($S_c$), tỷ lệ video mới 30n ($R_{vid}$).
   - **Mức độ Phù hợp với Kênh / Ngành hàng**: Phân khúc giá (AOV), Category affinity.
   - **Xu hướng Tăng trưởng / Suy thoái**: Tốc độ đơn ($V$), độ dốc đơn ($\Delta D$), xu hướng video 90n.
   - **Rủi ro Vi phạm Chính sách (Policy Violation Guard)**: Quét từ cấm, ngành hàng nhạy cảm (TBYT, giảm cân cấp tốc, hàng thương hiệu cấm ủy quyền, v.v.).
   - **Tỷ lệ Hoa hồng & Kinh tế Creator**: % Hoa hồng ($C_{rate}$), tiền hoa hồng thực nhận trên mỗi đơn, RPM ước tính.
   - **Cơ chế Ước tính khi Thiếu Dữ kiện (Graceful Imputation)** & **Xử lý Ngoại lệ (Exception Handling)**: Seeding ảo, Flash Sale spike, hàng mới ra mắt < 7 ngày, chia cho 0.
3. **Cơ chế Dự phòng 3 Tầng (3-Tier Fallback)**: Vận hành mượt mà 100% khi không có / hết hạn gói FastMoss trả phí.
4. **Tích hợp sâu TodyFactory Video (`http://video.localhost:8989`)**: Tự động sinh `opportunity_evaluation` và gợi ý Hook kịch bản CRO phù hợp.

---

## 2. Mô hình 8 Trụ cột Đánh giá Sản phẩm Win (The 8-Pillar Scoring Model)

### 2.1. Danh mục Chỉ số Chi tiết:

| Trụ cột | Ký hiệu | Ý nghĩa | Cách tính / Dữ liệu gốc |
| :--- | :---: | :--- | :--- |
| **1. Tốc độ Tăng trưởng** | $V$ | Tỷ số tốc độ đơn 30n so với baseline lịch sử | $V = \frac{O_{30}}{\max(1, S_{total} / \text{tuổi tháng})}$ (hoặc FastMoss Velocity) |
| **2. Quảng cáo & Paid GMV** | $Ads_{score}$ | Đo lường mức độ phụ thuộc vào Ads vs Organic | Dựa trên $Ad\_Spend$, $ROAS$, và tỷ lệ Shop Ads videos vs Creator Organic videos |
| **3. Quy mô Doanh thu** | $Vol_{score}$ | Thanh khoản và quy mô thị trường | Chuẩn hóa theo logarit của $GMV_{30}$ và $O_{30}$ |
| **4. Cạnh tranh & Bão hòa** | $S_c$ | Tỷ lệ video cạnh tranh trên số đơn hàng | $S_c = \frac{\text{Tổng video 90n}}{\max(1, O_{30})}$, kết hợp % video mới $R_{vid}$ |
| **5. Phù hợp Kênh** | $Fit_{score}$ | Mức độ tương thích AOV và danh mục | So khớp khoảng giá và Category với hồ sơ kênh |
| **6. An toàn Chính sách** | $Safe_{score}$ | Rủi ro bị quét vi phạm / cấm gắn link | Regex scan từ khóa cấm + Category blacklist risk |
| **7. Kinh tế Hoa hồng** | $Econ_{score}$ | Thu nhập ước tính cho Creator | $P_{net} = \text{Giá} \times C_{rate}$; Đánh giá theo ngưỡng tối thiểu $\ge 20.000đ$/đơn |
| **8. Uy tín & Tỷ lệ Hoàn** | $Trust_{score}$ | Tránh ôm hàng lỗi, hoàn tiền | $Rating \ge 4.5\star$ + % đánh giá tiêu cực $< 5\%$ |

---

## 3. Ma trận Phân loại 4 Trạng thái Nâng cao (Refined 4-State Matrix)

```mermaid
flowchart TD
    Start["Sản phẩm Đầu vào"] --> PolicyCheck{"Có Vi phạm Chính sách Nghiêm trọng?"}
    
    PolicyCheck -- "CÓ (High Risk)" --> RedOcean["🔴 NÉ RA\n(Cảnh báo: Rủi ro vi phạm chính sách / Khóa giỏ hàng)"]
    
    PolicyCheck -- "AN TOÀN" --> AdsCheck{"Phụ thuộc Quảng cáo (Paid GMV > 80% & ROAS < 2.0)?"}
    
    AdsCheck -- "CÓ" --> WarningAds["🔴 NÉ RA\n(Cảnh báo: Doanh số ảo do Shop đốt Ads, KOC tự nhiên khó ăn)"]
    
    AdsCheck -- "ORGANIC TỐT" --> VelocityCheck{"Tốc độ Tăng trưởng V & Đơn 30n"}
    
    VelocityCheck -- "V >= 1.1x & Đơn tăng & Bão hòa thấp" --> Green["🟢 VÀO NGAY\n(Cơ hội đang mở: Nhu cầu tăng, ít cạnh tranh, hoa hồng tốt)"]
    VelocityCheck -- "GMV >= 1 Tỷ & Đã bán >= 50k & V >= 0.85x" --> Yellow["🟡 ĐANG HOT\n(Thị trường lớn, bán chạy — nhưng cạnh tranh cao)"]
    VelocityCheck -- "V < 1.0x & Đơn giảm & Video mới < 20%" --> Red["🔴 NÉ RA\n(Từng hot, nay quá nhiều người bán, thu nhập creator thấp)"]
    VelocityCheck -- "V < 0.10x & Đơn 30n ~ 0" --> Grey["⚪ ĐANG GIẢM\n(Đang bán chậm lại, hầu như không có đơn 30n qua)"]
```

### 3.1. Chi tiết 4 Trạng thái & Actionable Insights:

1. 🟢 **`VÀO NGAY` (Green Badge - Early Win / Blue Ocean):**
   - **Điều kiện:** $V \ge 1.10x$, $\text{Trend}_{orders} = \uparrow$, $R_{vid} \ge 20\%$ (hoặc sản phẩm mới), $Ads_{ratio} \le 50\%$ (chủ yếu organic), $Safe_{score} \ge 80$, $Rating \ge 4.2\star$.
   - **Insight:** *"Cơ hội đang mở: nhu cầu tăng, còn ít người bán — vào sớm có lợi thế."*
   - **Video Hook:** Bí mật / Mới lạ / Giải pháp thông minh ít người biết.

2. 🟡 **`ĐANG HOT` (Yellow Badge - Peak / High Competition):**
   - **Điều kiện:** $GMV_{30} \ge 1 \text{ Tỷ VNĐ}$ hoặc $O_{30} \ge 10.000 \text{ đơn}$, $S_{total} \ge 50.000$, $V \ge 0.85x$, $Safe_{score} \ge 70$.
   - **Insight:** *"Thị trường lớn, đang bán chạy — nhưng cạnh tranh cũng cao hơn."*
   - **Video Hook:** Kiểm chứng cơn sốt triệu view / So sánh trực diện.

3. 🔴 **`NÉ RA` (Red Badge - Burnout / High Risk / Saturated):**
   - **Điều kiện (thỏa mãn 1 trong các yếu tố):**
     - Đã từng hot ($S_{total} \ge 20k$), nay thoái trào ($V < 1.00x$, $\Delta D = \downarrow$, $R_{vid} < 20\%$).
     - Hoặc: Đốt Ads quá nặng ($Paid\_Ratio > 80\%$, $ROAS < 2.0$).
     - Hoặc: Rủi ro vi phạm chính sách cao ($Safe_{score} < 40$, dính từ cấm nặng).
     - Hoặc: Hoa hồng quá bèo bọt ($< 3\%$ và tiền hoa hồng $< 5.000đ$/đơn).
   - **Insight:** *"Từng hot, nay quá nhiều người bán, thu nhập mỗi creator đã thấp."* (hoặc lý do rủi ro tương ứng).

4. ⚪ **`ĐANG GIẢM` (Grey Badge - Inactive / Zombie):**
   - **Điều kiện:** $V < 0.10x$, $O_{30} < 100 \text{ đơn}$, $R_{vid} \approx 0\%$.
   - **Insight:** *"Đang bán chậm lại, gần như không có đơn trong 30 ngày qua."*

---

## 4. Logic Ước tính khi Thiếu Dữ kiện (Graceful Imputation Engine)

| Trường bị thiếu | Cơ chế Ước tính Thay thế (Proxy / Imputation) |
| :--- | :--- |
| **Thiếu Ad Spend / Paid GMV** | Ước lượng qua tỷ lệ video của chính Official Shop so với video của Creator Affiliate. Nếu $> 70\%$ video là Shop tự đăng $\rightarrow$ Khả năng cao Shop đẩy Ads. |
| **Thiếu Video mới 30n ($R_{vid}$)** | Dùng **Review Velocity**: $\text{Review mới 30 ngày} / \text{Tổng review}$. Tỷ lệ review mới phản ánh lượng người mua nhận hàng từ video gần đây. |
| **Thiếu Velocity ($V$)** | $V = \frac{O_{30}}{\max(1, S_{total} / \max(1, \text{tuổi tháng}))}$. Nếu thiếu tuổi tháng, mặc định baseline 3 tháng. |
| **Thiếu Commission % ($C_{rate}$)** | Lấy tỷ lệ hoa hồng trung bình của ngành hàng (ví dụ: Thời trang = 12%, Mỹ phẩm = 10%, Gia dụng = 8%, Điện tử = 4%). |

---

## 5. Xử lý các Trường hợp Ngoại lệ (Exception Handlers)

1. **Sản phẩm Mới toanh (< 7 ngày tuổi):**
   - Không có dữ liệu 30 ngày $\rightarrow$ Kích hoạt cờ `IS_NEW_LAUNCH`.
   - Tính tốc độ trên chu kỳ 7 ngày ($V_{7d}$), nếu tăng trưởng $> 2.0x$ $\rightarrow$ Gán nhãn `VÀO NGAY (Sản phẩm Mới Nổi)`.
2. **Bẫy Flash Sale / Seeding Đột biến (Anomaly Spike Detector):**
   - Doanh số tăng vọt trong 24-48h do giảm giá sốc nhưng sau đó tắt hẳn $\rightarrow$ Thuật toán phát hiện độ biến thiên phương sai bất thường $\rightarrow$ Không nhầm lẫn thành trend bền vững.
3. **Bẫy Đánh giá Ảo (Fake Rating / Bot Spam):**
   - Nếu $Rating = 5.0\star$ nhưng số lượng review $< 5$ hoặc toàn review 1 từ $\rightarrow$ Điều chỉnh hệ số $Trust_{score}$ về mức thận trọng (0.6x).
4. **Chia cho 0 và Giá trị Âm (Math Safety):**
   - Toàn bộ mẫu số đều bọc hàm `max(1, ...)`, giá trị ngoại lai được giới hạn `clamp(val, min, max)`.

---

## 6. Tích hợp TodyFactory Video (`http://video.localhost:8989`)

### 6.1. Metadata Injection (`project.json`):
```json
{
  "project_id": "tiktok_lamy_combo_10_goi_1972",
  "opportunity_evaluation": {
    "badge": "VÀO NGAY",
    "badge_color": "green",
    "opportunity_score": 89.2,
    "velocity_ratio": 1.16,
    "orders_30d": 27200,
    "gmv_30d_vnd": 4800000000,
    "ad_spend_assessment": "ORGANIC_DOMINANT",
    "ad_spend_28d_vnd": 8500000,
    "estimated_roas": 5.1,
    "new_videos_ratio_30d": 0.44,
    "commission_rate": 0.10,
    "policy_risk_level": "LOW_RISK",
    "insight": "Cơ hội đang mở: nhu cầu tăng, còn ít người bán — vào sớm có lợi thế.",
    "recommended_hook_type": "SECRET_NEW_DISCOVERY",
    "suggested_hook_line": "Bí mật đằng sau combo 10 gói khăn ướt LAMY đang sốt xình xịch..."
  }
}
```

---

## 7. Cấu trúc Triển khai & Kiểm thử

```
afflite/
└── win_engine/
    ├── __init__.py          # Facade: evaluate_product, scan_opportunities, audit_product
    ├── classifier.py        # 4-State decision tree & 8-pillar composite score
    ├── indicators.py        # Math calculations: Velocity, Saturation, ROAS/Ad assessment
    ├── policy_guard.py      # Regex & keyword safety scanner for TikTok/Shopee compliance
    ├── imputation.py        # Graceful fallback & proxy estimators when data is missing
    ├── exceptions.py        # Anomaly spike detection, new product < 7d handlers
    ├── formatter.py         # Rich terminal UI tables + Sparklines + HTML/JSON export
    └── cli.py               # CLI subcommands: audit, scan, explain
```
