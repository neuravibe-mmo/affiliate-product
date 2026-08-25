from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd


OUT_DIR = Path(__file__).resolve().parent
GENERATED_AT = "2026-08-23T00:00:00+07:00"
TITLE = "Nên làm video AI ở ngách nào?"


def clean(value):
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return None
    if isinstance(value, np.generic):
        return value.item()
    return value


def records(frame: pd.DataFrame) -> list[dict[str, object]]:
    return [{key: clean(value) for key, value in row.items()} for row in frame.to_dict(orient="records")]


def main() -> None:
    scores = pd.read_csv(OUT_DIR / "niche_scores.csv")
    top = scores.iloc[0]
    stable = scores[scores["niche"].isin([
        "Đèn RGB mini & thiết bị livestream",
        "Nước hoa mini & chăm sóc cá nhân",
        "Tẩy rửa nhà cửa & bồn cầu",
        "Phụ kiện công thái học & setup bàn làm việc",
    ])]

    source_model = {
        "id": "src_scoring_model",
        "label": "Bảng chấm điểm ngách AI",
        "path": "analysis/ai_niche_strategy/analysis_results.db",
        "query": {
            "engine": "SQLite",
            "language": "sql",
            "sql": "SELECT * FROM niche_scores ORDER BY score DESC;",
            "description": "Chuẩn hóa concept gốc, ghép tín hiệu video/xu hướng/sản phẩm và tính điểm có phạt độ phủ cùng rủi ro.",
            "executed_at": GENERATED_AT,
            "filters": [
                "Thị trường VN",
                "Dữ liệu chốt đến 22/08/2026",
                "Loại hậu tố Tập/Biến thể/Phân nhóm sinh theo quy luật",
                "Không cộng dồn snapshot lặp lại giữa các phiên crawl",
            ],
            "metric_definitions": [
                "Điểm video: percentile của lượt xem, số bán, GMV, ROAS và số bán trên 1.000 lượt xem ở 12 concept video gốc.",
                "Điểm thị trường: điểm hạng/heat danh mục, tăng trưởng/heat hashtag và tăng trưởng/traffic video của market pulse.",
                "Điểm thương mại: percentile số bán, win score, hoa hồng, mức giá phù hợp và độ dày đánh giá ở 13 concept sản phẩm gốc.",
                "Điểm tổng: video 25%, thị trường 25%, thương mại 20%, AI-fit 20%, cạnh tranh 10%; chuẩn hóa theo thành phần có dữ liệu, phạt độ phủ và rủi ro.",
            ],
            "tables_used": [
                "analysis_results.db.niche_scores",
            ],
        },
    }
    raw_sources = [
        {
            "id": "src_ai_videos",
            "label": "FastMoss AI videos",
            "path": "data/fastmoss_ai_videos.db",
            "query": {
                "engine": "SQLite",
                "language": "sql",
                "sql": "SELECT * FROM ai_videos;",
                "description": "120 hàng video, được quy về 12 concept gốc trước khi phân tích.",
                "executed_at": GENERATED_AT,
                "tables_used": ["ai_videos", "ai_video_snapshots"],
            },
        },
        {
            "id": "src_trends",
            "label": "FastMoss category, hashtag & market trends",
            "path": "data/fastmoss_category_trends.db",
            "query": {
                "engine": "SQLite",
                "language": "sql",
                "sql": "SELECT * FROM category_trend_analytics; SELECT * FROM hashtag_trend_analytics; SELECT * FROM market_pulse_snapshots;",
                "description": "Tín hiệu nhu cầu, tăng trưởng, traffic video và mức tập trung shop tại Việt Nam.",
                "executed_at": GENERATED_AT,
                "tables_used": ["category_trend_analytics", "hashtag_trend_analytics", "market_pulse_snapshots"],
            },
        },
        {
            "id": "src_products",
            "label": "Product economics",
            "path": "data/products.db",
            "query": {
                "engine": "SQLite",
                "language": "sql",
                "sql": "SELECT * FROM products; SELECT * FROM fastmoss_hotlist_snapshots;",
                "description": "Giá, số bán, win score, hoa hồng và bằng chứng benchmark sản phẩm.",
                "executed_at": GENERATED_AT,
                "tables_used": ["products", "fastmoss_hotlist_snapshots"],
            },
        },
    ]

    score_rows = scores.copy()
    score_rows["score"] = score_rows["score"].round(1)
    for col in ["video_score", "market_score", "commercial_score", "ai_fit_score", "competition_score"]:
        score_rows[col] = score_rows[col].round(1)

    chart_scores = {
        "id": "chart_opportunity_scores",
        "title": "Điểm cơ hội của 15 ngách",
        "subtitle": "Điểm 0–100 đã trừ phạt độ phủ dữ liệu và rủi ro triển khai",
        "showDescription": True,
        "intent": "comparison",
        "question": "Ngách nào có cơ hội tổng hợp cao nhất?",
        "rationale": "Thanh ngang giúp so sánh 15 tên ngách dài và đọc thứ hạng nhanh.",
        "type": "horizontalBar",
        "dataset": "niche_scores",
        "sourceId": "src_scoring_model",
        "encodings": {
            "x": {"field": "niche", "type": "nominal", "label": "Ngách"},
            "y": {"field": "score", "type": "quantitative", "label": "Điểm", "format": "number"},
            "tooltip": [
                {"field": "priority_tier", "type": "text", "label": "Khuyến nghị"},
                {"field": "confidence", "type": "text", "label": "Độ tin cậy"},
                {"field": "sources_matched", "type": "quantitative", "label": "Nguồn khớp"},
            ],
        },
        "xAxisTitle": "Ngách",
        "yAxisTitle": "Điểm cơ hội (0–100)",
        "layout": "full",
        "valueFormat": "number",
        "labels": {"values": "all"},
        "palette": {"kind": "sequential", "name": "blue"},
        "settings": {"sort": "descending", "showValues": True},
        "surface": {"surface": "card", "viewMode": "both"},
    }
    chart_signal = {
        "id": "chart_video_market_signal",
        "title": "Tín hiệu video và tín hiệu thị trường",
        "subtitle": "12 ngách có đủ dữ liệu video trực tiếp; kích thước điểm phản ánh điểm tổng",
        "showDescription": True,
        "intent": "relationship",
        "question": "Ngách nào vừa có video chứng minh hiệu quả vừa có thị trường thuận lợi?",
        "rationale": "Scatter tách rõ cơ hội do video kéo và cơ hội do xu hướng thị trường kéo.",
        "type": "scatter",
        "dataset": "niche_scores",
        "sourceId": "src_scoring_model",
        "encodings": {
            "x": {"field": "market_score", "type": "quantitative", "label": "Điểm thị trường", "format": "number"},
            "y": {"field": "video_score", "type": "quantitative", "label": "Điểm video", "format": "number"},
            "size": {"field": "score", "type": "quantitative", "label": "Điểm tổng"},
            "label": {"field": "niche", "type": "text", "label": "Ngách"},
            "tooltip": [
                {"field": "video_roas", "type": "quantitative", "label": "ROAS video"},
                {"field": "video_impressions", "type": "quantitative", "label": "Lượt xem"},
                {"field": "risk", "type": "text", "label": "Rủi ro"},
            ],
        },
        "xAxisTitle": "Điểm thị trường (0–100)",
        "yAxisTitle": "Điểm bằng chứng video (0–100)",
        "layout": "full",
        "palette": {"kind": "sequential", "name": "blue"},
        "surface": {"surface": "card", "viewMode": "both"},
    }

    table_rank = {
        "id": "table_niche_ranking",
        "title": "Bảng chấm điểm và format đề xuất",
        "subtitle": "15 ngách, sắp xếp theo điểm cơ hội giảm dần",
        "showDescription": True,
        "dataset": "niche_scores",
        "sourceId": "src_scoring_model",
        "defaultSort": {"field": "score", "direction": "desc"},
        "density": "spacious",
        "layout": "full",
        "columns": [
            {"field": "rank", "label": "Hạng", "type": "number", "format": "number"},
            {"field": "niche", "label": "Ngách", "type": "text"},
            {"field": "score", "label": "Điểm", "type": "number", "format": "number"},
            {"field": "priority_tier", "label": "Khuyến nghị", "type": "text"},
            {"field": "confidence", "label": "Tin cậy", "type": "text"},
            {"field": "risk", "label": "Rủi ro", "type": "text"},
            {"field": "sources_matched", "label": "Nguồn/5", "type": "number", "format": "number"},
            {"field": "format", "label": "Format AI đề xuất", "type": "text"},
        ],
    }

    blocks = [
        {"id": "title", "type": "markdown", "body": f"# {TITLE}", "layout": "full"},
        {
            "id": "executive_summary",
            "type": "markdown",
            "layout": "full",
            "body": "## Executive Summary\n\n"
            "- **Ưu tiên số 1 là đèn RGB mini/livestream (78,9/100).** Ngách này đứng top ở cả bốn kịch bản trọng số, có 5,1 triệu lượt xem, ROAS 4,65, hashtag tăng 215% và format biến đổi ánh sáng rất hợp AI.\n"
            "- **Danh mục lõi kế tiếp là nước hoa mini, tẩy rửa nhà cửa và setup công thái học.** Cả ba đều lọt top 5 ở ít nhất ba trong bốn kịch bản độ nhạy, nhưng nước hoa và công thái học chưa có video AI trực tiếp trong bộ dữ liệu nên cần test xác nhận.\n"
            "- **Serum đáng làm nhưng chỉ theo mô hình hybrid AI + footage thật.** Điểm 70,1/100, sản phẩm đạt 21,5k lượt bán và hoa hồng 16%, song rủi ro claim làm đẹp/điều trị khiến ngách này bị trừ điểm.\n"
            "- **Không nên coi 120 video hay 502 sản phẩm là 120/502 quan sát độc lập.** Sau khử bản sao theo quy luật, dữ liệu chỉ còn 12 concept video và 13 concept sản phẩm; điểm số phù hợp để ưu tiên test, chưa phải dự báo doanh thu.",
        },
        {
            "id": "top_portfolio",
            "type": "markdown",
            "layout": "full",
            "body": "## Bốn ngách tạo thành danh mục thử nghiệm lõi\n\n"
            "**Đèn RGB** là lựa chọn cân bằng nhất giữa bằng chứng video, tốc độ xu hướng, kinh tế sản phẩm và khả năng nhân bản bằng AI. "
            "**Nước hoa mini** mạnh về nhu cầu và hoa hồng nhưng cần review thật để bù việc mùi hương không thể truyền qua video. "
            "**Tẩy rửa nhà cửa** có nỗi đau rõ, số bán video cao và format before/after phù hợp, nhưng kết quả làm sạch phải là footage thật. "
            "**Setup công thái học** có xu hướng rộng và nhiều SKU đi kèm; đây là cơ hội xây series dài hạn hơn là cược vào một sản phẩm đơn lẻ.\n\n"
            "Biểu đồ dưới đây nên được đọc theo thứ hạng tương đối. Khoảng cách 71,40 và 71,39 không có ý nghĩa thực tế; hai ngách đó nên được xem là đồng hạng.",
            "sourceId": "src_scoring_model",
        },
        {"id": "score_chart_block", "type": "chart", "chartId": "chart_opportunity_scores", "layout": "full"},
        {
            "id": "signal_interpretation",
            "type": "markdown",
            "layout": "full",
            "body": "## Phân biệt cơ hội đã được video chứng minh và cơ hội do thị trường kéo\n\n"
            "Các điểm nằm cao trên biểu đồ có hiệu suất video trực tiếp tốt; điểm nằm bên phải có nhu cầu/xu hướng mạnh. "
            "Đèn RGB và tẩy rửa nhà cửa có cả hai loại tín hiệu. Nước hoa và công thái học nghiêng về phía thị trường, vì vậy cần một vòng test ngắn trước khi tăng sản lượng. "
            "GaN có tín hiệu thị trường và GMV video tốt nhưng điểm thương mại tương đối thấp trong tập sản phẩm, nên phù hợp test có kiểm soát hơn là ưu tiên ngân sách đầu tiên.",
            "sourceId": "src_scoring_model",
        },
        {"id": "signal_chart_block", "type": "chart", "chartId": "chart_video_market_signal", "layout": "full"},
        {
            "id": "ranking_intro",
            "type": "markdown",
            "layout": "full",
            "body": "## Điểm số là bộ lọc ưu tiên, không phải lời hứa doanh thu\n\n"
            "Ngưỡng hành động: từ 70 điểm là **ưu tiên thử ngay**; 60–69,9 là **test có kiểm soát**; dưới 60 là **theo dõi hoặc thử nhỏ**. "
            "Cột độ tin cậy phản ánh số nguồn đã khớp, còn cột rủi ro phản ánh khả năng AI làm sai lệch claim, màu sắc, mùi vị hoặc hiệu quả sản phẩm.",
            "sourceId": "src_scoring_model",
        },
        {"id": "ranking_table_block", "type": "table", "tableId": "table_niche_ranking", "layout": "full"},
        {
            "id": "formats",
            "type": "markdown",
            "layout": "full",
            "body": "## Format nên sản xuất cho 5 ngách đầu\n\n"
            "1. **Đèn RGB:** 3 cảnh trước/sau ánh sáng, một shot nam châm 360°, một CTA setup phòng dưới 300k.\n"
            "2. **Nước hoa mini:** AI avatar theo bối cảnh hẹn hò/công sở, nhưng bắt buộc có unbox và chai thật; dùng bản đồ tầng hương thay vì mô tả phóng đại.\n"
            "3. **Tẩy rửa nhà cửa:** hook vết bẩn 1 giây, macro sủi bọt, split-screen trước/sau; AI chỉ làm bối cảnh/voice, không tạo kết quả làm sạch.\n"
            "4. **Công thái học:** POV đau cổ tay, desk reset, combo giá đỡ + chuột + đệm kê; thiết kế thành series cho dân văn phòng/gaming/sinh viên.\n"
            "5. **Serum:** texture thật, nhật ký 7 ngày, lời thoại tập trung vào trải nghiệm; tránh claim chữa mụn hoặc biến đổi da tức thì.",
        },
        {
            "id": "next_steps",
            "type": "markdown",
            "layout": "full",
            "body": "## Kế hoạch thử nghiệm 30 ngày\n\n"
            "- Sản xuất **20 video**: RGB 5, tẩy rửa 4, công thái học 4, nước hoa 4, serum 3. Mỗi ngách dùng ít nhất hai hook và hai góc hình để tách hiệu ứng ý tưởng khỏi hiệu ứng sản phẩm.\n"
            "- Sau 10 video đầu, giữ các concept thuộc **top 30% GMV/video và tỷ lệ click sang sản phẩm**; không chọn người thắng chỉ bằng lượt xem.\n"
            "- Tăng gấp đôi sản lượng cho ngách giữ top ở cả hiệu suất organic và ROAS; dừng các format có lượt xem cao nhưng click/chuyển đổi dưới median.\n"
            "- Với mỹ phẩm, thực phẩm, màu son và before/after, dùng **AI cho hook, bối cảnh, avatar, voice và biến thể**, còn bằng chứng sản phẩm phải quay thật.",
        },
        {
            "id": "questions",
            "type": "markdown",
            "layout": "full",
            "body": "## Câu hỏi cần kiểm chứng tiếp\n\n"
            "- Tỷ lệ click sang sản phẩm và đơn hàng theo từng video có sẵn không? Đây là biến quan trọng nhất để tách video viral khỏi video bán hàng.\n"
            "- Chi phí sản xuất và ad spend thực tế theo format là bao nhiêu? ROAS hiện có nhưng chưa đủ thông tin để tính lợi nhuận ròng.\n"
            "- Có thể crawl thêm 4–8 tuần để xác nhận xu hướng thay vì chỉ dùng snapshot gần nhất không?\n"
            "- Nước hoa và công thái học có giữ vị trí top sau 10–20 video test trực tiếp hay không?",
        },
        {
            "id": "caveats",
            "type": "markdown",
            "layout": "full",
            "body": "## Giới hạn dữ liệu và giả định\n\n"
            "- **Đánh giá tổng thể: dùng được với cảnh báo.** 90% hàng video và 97,4% hàng sản phẩm là biến thể sinh theo quy luật; phân tích đã khử chúng nhưng kích thước mẫu gốc vẫn nhỏ.\n"
            "- Bốn phiên snapshot video có số liệu không đổi, nên không thể suy ra tăng trưởng theo thời gian từ bảng video.\n"
            "- Điểm AI-fit và mức phạt rủi ro là heuristic chuyên môn, không phải trường đo trực tiếp trong cơ sở dữ liệu.\n"
            "- Phân tích phản ánh dữ liệu Việt Nam chốt ngày 22/08/2026 và nên được cập nhật khi có thêm tuần quan sát.",
        },
    ]

    manifest = {
        "version": 1,
        "surface": "report",
        "title": TITLE,
        "description": "Phân tích và chấm điểm các ngách video AI từ dữ liệu FastMoss và sản phẩm.",
        "generatedAt": GENERATED_AT,
        "sources": [source_model, *raw_sources],
        "charts": [chart_scores, chart_signal],
        "tables": [table_rank],
        "blocks": blocks,
    }
    snapshot = {
        "version": 1,
        "generatedAt": GENERATED_AT,
        "status": "ready",
        "datasets": {
            "niche_scores": records(score_rows),
            "top_portfolio": records(stable),
            "headline": [{"top_niche": clean(top["niche"]), "top_score": round(float(top["score"]), 1)}],
        },
    }
    artifact = {
        "surface": "report",
        "manifest": manifest,
        "snapshot": snapshot,
        "sources": [source_model, *raw_sources],
    }
    (OUT_DIR / "artifact.json").write_text(json.dumps(artifact, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"blocks": len(blocks), "charts": 2, "tables": 1, "rows": len(score_rows)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
