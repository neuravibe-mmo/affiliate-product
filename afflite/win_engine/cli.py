"""
CLI Interface for afflite win-engine commands: audit, scan, explain.
"""
import sys
import json
from typing import Optional
from .classifier import evaluate_product
from .formatter import render_terminal_product_card, export_opportunity_json, export_opportunity_markdown

def audit_product_cli(product_id_or_query: str, json_out: bool = False):
    """Audits a single product from SQLite database or query and prints the evaluation card."""
    from afflite.resolver import resolve_product_in_db
    from afflite.db import get_connection
    
    prod = resolve_product_in_db(product_id_or_query)
    if not prod:
        print(f"❌ Không tìm thấy sản phẩm '{product_id_or_query}' trong SQLite database.")
        sys.exit(1)
        
    eval_res = evaluate_product(prod)
    
    if json_out:
        print(export_opportunity_json(eval_res))
    else:
        print(render_terminal_product_card(eval_res))

def scan_opportunities_cli(
    category: Optional[str] = None,
    status_filter: Optional[str] = None,
    min_velocity: float = 1.0,
    limit: int = 15
):
    """Scans SQLite database products and filters winning opportunities."""
    from afflite.db import get_connection
    conn = get_connection()
    cursor = conn.cursor()
    
    query = "SELECT * FROM products"
    params = []
    if category:
        query += " WHERE category LIKE ?"
        params.append(f"%{category}%")
    query += " ORDER BY total_sold DESC LIMIT 200"
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    
    if not rows:
        print("ℹ️ Chưa có dữ liệu sản phẩm trong SQLite. Hãy chạy crawl hoặc import dữ liệu trước.")
        return

    results = []
    for row in rows:
        eval_res = evaluate_product(dict(row))
        if status_filter and eval_res["badge"].upper() != status_filter.upper():
            continue
        if eval_res["velocity_ratio"] < min_velocity:
            continue
        results.append(eval_res)

    results.sort(key=lambda x: x["opportunity_score"], reverse=True)
    results = results[:limit]

    print(f"\n🚀 ĐÃ TÌM THẤY {len(results)} SẢN PHẨM PHÙ HỢP (Bộ lọc: Status='{status_filter or 'ALL'}', Min Velocity={min_velocity}x):\n")
    
    for res in results:
        print(render_terminal_product_card(res))
        print()

def explain_logic_cli():
    """Prints documentation on the Datangon 4-State Lifecycle & 8-Pillar Matrix."""
    explanation = """
========================================================================================
📊 GIẢI MÃ ĐỘNG CƠ ĐÁNH GIÁ CƠ HỘI SẢN PHẨM WIN (DATANGON-STYLE 8-PILLAR ENGINE)
========================================================================================

1. 🟢 [VÀO NGAY] (Early Mover / Blue Ocean Win):
   • Tốc độ tăng trưởng V >= 1.10x (1.11x - 1.63x+)
   • Đơn 30 ngày dốc lên (↑), % Video mới 30n cao (20% - 69%)
   • Saturation Sc thấp (ít đối thủ tranh giành), Rating >= 4.2★
   • Hook gợi ý: Bí mật / Mới lạ / Giải pháp thông minh chưa ai khai thác.

2. 🟡 [ĐANG HOT] (Peak Demand / High Competition):
   • Quy mô cực lớn: GMV 30n >= 1 Tỷ VNĐ hoặc Đơn 30n >= 10.000
   • Đã bán lịch sử >= 50.000, V >= 0.85x duy trì thanh khoản
   • Hook gợi ý: Kiểm chứng cơn sốt triệu view / So sánh sản phẩm.

3. 🔴 [NÉ RA] (Saturated Decay / Low Creator Yield / Policy Risk):
   • Từng bán nhiều (> 20.000) nhưng đơn 30n sụt giảm mạnh, V < 1.00x
   • % Video mới < 10% (creator đã rời bỏ), cạnh tranh bão hòa
   • Hoặc: Shop đốt Ads quá nặng (Paid > 80%, ROAS < 2.0)
   • Hoặc: Rủi ro vi phạm chính sách cấm/hàng nhái/thổi phồng công dụng.

4. ⚪ [ĐANG GIẢM] (Zombie / Inactive Drop):
   • V < 0.10x (gần như 0.00x - 0.02x), Đơn 30n ~ 0, Trend phẳng đáy.
========================================================================================
"""
    print(explanation)
