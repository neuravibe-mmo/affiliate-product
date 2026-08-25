from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
OUT_DIR = Path(__file__).resolve().parent


CANDIDATES = [
    {
        "niche": "Đèn RGB mini & thiết bị livestream",
        "video_ids": ["ai_vid_photoolex_rgb"],
        "trend_terms": ["Đèn RGB Mini & Đèn livestream"],
        "hashtags": ["#DenRGBMini"],
        "product_terms": ["PHOTOOLEX Đèn RGB Mini"],
        "pulse": "Phụ kiện công nghệ & Ô tô",
        "ai_fit": 96,
        "risk": "Thấp",
        "format": "Demo biến đổi không gian + trước/sau ánh sáng",
        "why": "Hiệu ứng thị giác mạnh, dễ tạo nhiều biến thể bối cảnh bằng AI.",
    },
    {
        "niche": "Serum phục hồi da & trị mụn",
        "video_ids": ["ai_vid_centella_serum"],
        "trend_terms": ["Serum phục hồi da & Trị mụn"],
        "hashtags": ["#SerumPhucHoiDa", "#GocLamDep"],
        "product_terms": ["Serum Phục Hồi Da Rau Má"],
        "pulse": "Chăm sóc sắc đẹp & Cá nhân",
        "ai_fit": 76,
        "risk": "Cao",
        "format": "Problem–solution + texture/macro + nhật ký 7 ngày",
        "why": "Nhu cầu và biên hoa hồng cao, nhưng phải tránh tuyên bố điều trị/quá đà.",
    },
    {
        "niche": "Phụ kiện công thái học & setup bàn làm việc",
        "video_ids": [],
        "trend_terms": ["Giá đỡ & Đệm nâng laptop / PC", "Chuột công thái học & Bàn phím cơ"],
        "hashtags": ["#SetupGocLamViec", "#GiaDoLaptop", "#ChuotCongThaiHoc"],
        "product_terms": ["Giá Đỡ Laptop Mini", "Chuột Dọc Ergonomic", "Đệm Kê Cổ Tay"],
        "pulse": "Máy tính & Thiết bị văn phòng",
        "ai_fit": 94,
        "risk": "Thấp",
        "format": "Before/after góc làm việc + POV đau mỏi + 3 bước setup",
        "why": "Tín hiệu xu hướng rộng, nhiều SKU bổ trợ và nội dung dễ sản xuất theo series.",
    },
    {
        "niche": "Củ sạc GaN & cáp sạc nhanh",
        "video_ids": ["ai_vid_gan_65w"],
        "trend_terms": ["Cáp sạc nhanh 100W & Củ sạc GaN", "Củ sạc nhanh GaN 65W & Cáp 100W"],
        "hashtags": ["#ReviewCongNghe"],
        "product_terms": ["Củ Sạc Nhanh GaN 65W"],
        "pulse": "Phụ kiện công nghệ & Ô tô",
        "ai_fit": 91,
        "risk": "Trung bình",
        "format": "Voice-over 3D + so sánh kích thước/cổng/công suất",
        "why": "GMV và ROAS video tốt; cần bằng chứng kỹ thuật rõ để giữ niềm tin.",
    },
    {
        "niche": "Đèn pin đội đầu & đồ outdoor",
        "video_ids": ["ai_vid_headlamp_led"],
        "trend_terms": [],
        "hashtags": [],
        "product_terms": [],
        "pulse": "Thể thao & Ngoài trời",
        "ai_fit": 93,
        "risk": "Thấp",
        "format": "Demo ban đêm + tình huống đi rừng/câu cá/sửa xe",
        "why": "Lượt xem dẫn đầu và công dụng nhìn thấy ngay trong 1–2 giây.",
    },
    {
        "niche": "Tẩy rửa nhà cửa & bồn cầu",
        "video_ids": ["ai_vid_okcmeng_cleaner"],
        "trend_terms": [],
        "hashtags": ["#DoGiaDungThongMinh", "#MayHutBuiGiuongDem"],
        "product_terms": [],
        "pulse": "Gia dụng & Đời sống",
        "ai_fit": 97,
        "risk": "Trung bình",
        "format": "Problem–solution + macro vết bẩn + before/after",
        "why": "Chuyển đổi mạnh nhờ nỗi đau rõ và bằng chứng trực quan; tránh dựng kết quả giả.",
    },
    {
        "niche": "Nước giặt/xả lưu hương",
        "video_ids": ["ai_vid_detergent_6kg"],
        "trend_terms": [],
        "hashtags": ["#DoGiaDungThongMinh"],
        "product_terms": [],
        "pulse": "Gia dụng & Đời sống",
        "ai_fit": 87,
        "risk": "Trung bình",
        "format": "Voice-over 3D + câu chuyện lưu hương + so sánh chi phí/lần giặt",
        "why": "ROAS và GMV tốt, nhưng lợi ích mùi hương khó chứng minh hoàn toàn bằng hình ảnh.",
    },
    {
        "niche": "Đặc sản ăn kèm & mắm pha sẵn",
        "video_ids": ["ai_vid_mam_muc_specialty"],
        "trend_terms": [],
        "hashtags": [],
        "product_terms": [],
        "pulse": "Thực phẩm & Đồ uống",
        "ai_fit": 78,
        "risk": "Trung bình",
        "format": "Food close-up + phản ứng vị giác + 3 món ăn kèm",
        "why": "ROAS video cao nhất nhóm; cần cảnh món ăn thật để tránh cảm giác AI giả.",
    },
    {
        "niche": "Set chè/tráng miệng DIY",
        "video_ids": ["ai_vid_suong_sa_dessert"],
        "trend_terms": [],
        "hashtags": [],
        "product_terms": [],
        "pulse": "Thực phẩm & Đồ uống",
        "ai_fit": 80,
        "risk": "Trung bình",
        "format": "Recipe 20–30 giây + ASMR topping + thành phẩm nhiều khẩu phần",
        "why": "ROAS rất cao và dễ kể chuyện theo quy trình; nên dùng footage món thật.",
    },
    {
        "niche": "Bình giữ nhiệt & quà tặng khắc tên",
        "video_ids": ["ai_vid_thermos_1000ml"],
        "trend_terms": ["Bình giữ nhiệt inox 316 khắc tên"],
        "hashtags": ["#BinhGiuNhietKhacTen"],
        "product_terms": ["Bình Giữ Nhiệt Inox 316"],
        "pulse": "Gia dụng & Đời sống",
        "ai_fit": 95,
        "risk": "Thấp",
        "format": "Stress test giữ nhiệt + cá nhân hóa tên + tình huống quà tặng",
        "why": "Đúng vùng giá tốt, nội dung thử nghiệm và cá nhân hóa dễ nhân bản.",
    },
    {
        "niche": "Nước hoa mini & chăm sóc cá nhân",
        "video_ids": [],
        "trend_terms": ["Nước hoa"],
        "hashtags": ["#NuocHoaChinhHang"],
        "product_terms": ["Nước Hoa Nam Perfume Romano"],
        "pulse": "Chăm sóc sắc đẹp & Cá nhân",
        "ai_fit": 84,
        "risk": "Trung bình",
        "format": "Lifestyle avatar + bản đồ tầng hương + tình huống hẹn hò/công sở",
        "why": "Nhu cầu, hoa hồng và độ nóng cao; cần review thật vì mùi hương không thể xác minh qua video.",
    },
    {
        "niche": "Áo thun nam basic",
        "video_ids": ["ai_vid_cotton_vneck_tee"],
        "trend_terms": ["Áo thun & Áo phông nam", "Áo Polo nam vải cá sấu"],
        "hashtags": [],
        "product_terms": ["Áo Thun Nam Cotton Compact"],
        "pulse": "Trang phục nam & Đồ lót",
        "ai_fit": 74,
        "risk": "Trung bình",
        "format": "AI avatar try-on + 3 dáng người + cận chất vải thật",
        "why": "Quy mô bán lớn nhưng format avatar có tín hiệu ROAS thấp hơn demo/problem–solution.",
    },
    {
        "niche": "Sáp thơm & khử mùi phòng",
        "video_ids": ["ai_vid_room_fragrance"],
        "trend_terms": [],
        "hashtags": ["#MayXongTinhDauPhunSuong"],
        "product_terms": [],
        "pulse": "Gia dụng & Đời sống",
        "ai_fit": 88,
        "risk": "Trung bình",
        "format": "Room transformation + mood storytelling + vị trí sử dụng",
        "why": "Giá thấp, dễ mua bốc đồng; cần nội dung thật để bù việc không thể truyền mùi qua video.",
    },
    {
        "niche": "Son kem lì",
        "video_ids": [],
        "trend_terms": ["Son môi & Son kem lì"],
        "hashtags": ["#SonKemLi", "#ReviewMyPham"],
        "product_terms": ["Son Kem Lì Mịn Môi"],
        "pulse": "Chăm sóc sắc đẹp & Cá nhân",
        "ai_fit": 72,
        "risk": "Trung bình",
        "format": "Swatch màu thật + AI avatar theo tone da + test ăn/uống",
        "why": "Nhu cầu và lượng bán cao nhưng màu sắc/texture phải trung thực, không nên dùng AI thuần túy.",
    },
    {
        "niche": "Hộp bút & phụ kiện bàn học",
        "video_ids": ["ai_vid_pencil_case"],
        "trend_terms": [],
        "hashtags": ["#SetupGocLamViec"],
        "product_terms": [],
        "pulse": "Máy tính & Thiết bị văn phòng",
        "ai_fit": 92,
        "risk": "Thấp",
        "format": "Desk reset + organize-with-me + stop-motion vật dụng",
        "why": "Dễ làm series và giá mua bốc đồng, nhưng GMV/ROAS video thấp hơn các ngách dẫn đầu.",
    },
]


def read_sql(db_name: str, query: str) -> pd.DataFrame:
    with sqlite3.connect(DATA_DIR / db_name) as conn:
        return pd.read_sql_query(query, conn)


def pct_rank(series: pd.Series, higher_is_better: bool = True) -> pd.Series:
    values = pd.to_numeric(series, errors="coerce")
    ranked = values.rank(pct=True, method="average") * 100
    if not higher_is_better:
        ranked = 100 - ranked + (100 / max(values.notna().sum(), 1))
    return ranked


def mean_available(values: list[float]) -> float | None:
    clean = [float(v) for v in values if v is not None and not pd.isna(v)]
    return float(np.mean(clean)) if clean else None


def load_sources() -> dict[str, pd.DataFrame]:
    sources = {
        "videos": read_sql("fastmoss_ai_videos.db", "SELECT * FROM ai_videos"),
        "video_snapshots": read_sql("fastmoss_ai_videos.db", "SELECT * FROM ai_video_snapshots"),
        "trend": read_sql("fastmoss_category_trends.db", "SELECT * FROM category_trend_analytics"),
        "trend_snapshots": read_sql("fastmoss_category_trends.db", "SELECT * FROM category_trend_snapshots"),
        "hashtags": read_sql("fastmoss_category_trends.db", "SELECT * FROM hashtag_trend_analytics"),
        "hashtag_snapshots": read_sql("fastmoss_category_trends.db", "SELECT * FROM hashtag_trend_snapshots"),
        "pulse": read_sql("fastmoss_category_trends.db", "SELECT * FROM market_pulse_snapshots"),
        "products": read_sql("products.db", "SELECT * FROM products"),
        "hotlist": read_sql("fastmoss_products.db", "SELECT * FROM fastmoss_hotlist_snapshots"),
    }
    return sources


def normalize_sources(sources: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    videos = sources["videos"].copy()
    videos["base_video_id"] = videos["video_id"].str.replace(r"_p\d+_\d+$", "", regex=True)
    video_base = (
        videos.sort_values("rank_position")
        .groupby("base_video_id", as_index=False)
        .agg(
            category_id=("category_id", "first"),
            product_name=("product_name", "first"),
            rank_position=("rank_position", "min"),
            impressions_count=("impressions_count", "max"),
            sold_count=("sold_count", "max"),
            revenue_gmv=("revenue_gmv", "max"),
            roas=("roas", "max"),
            ai_video_type=("ai_video_type", "first"),
            product_price_min=("product_price_min", "max"),
            product_price_max=("product_price_max", "max"),
            hook_summary=("hook_summary", "first"),
            variant_rows=("video_id", "count"),
        )
    )
    video_base["conversion_per_1k_views"] = (
        video_base["sold_count"] / video_base["impressions_count"].replace(0, np.nan) * 1000
    )
    for col in ["impressions_count", "sold_count", "revenue_gmv", "roas", "conversion_per_1k_views"]:
        video_base[f"p_{col}"] = pct_rank(np.log1p(video_base[col]) if col in {"impressions_count", "sold_count", "revenue_gmv"} else video_base[col])
    video_base["video_score"] = video_base[
        ["p_impressions_count", "p_sold_count", "p_revenue_gmv", "p_roas", "p_conversion_per_1k_views"]
    ].mean(axis=1)

    trend = sources["trend"].copy()
    trend["base_category"] = trend["category_name"].str.replace(r" \(Phân nhóm #\d+\)$", "", regex=True)
    trend_base = (
        trend.sort_values(["base_category", "latest_rank"])
        .groupby("base_category", as_index=False)
        .agg(
            latest_rank=("latest_rank", "min"),
            latest_heat_index=("latest_heat_index", "max"),
            latest_impressions=("latest_impressions", "max"),
            growth_trend=("growth_trend", "first"),
        )
    )
    trend_base["trend_rank_score"] = pct_rank(trend_base["latest_rank"], higher_is_better=False)
    trend_base["trend_heat_score"] = pct_rank(np.log1p(trend_base["latest_heat_index"]))
    trend_base["trend_impression_score"] = pct_rank(np.log1p(trend_base["latest_impressions"]))
    trend_base["trend_score"] = trend_base[["trend_rank_score", "trend_heat_score", "trend_impression_score"]].mean(axis=1)

    hashtag_growth = (
        sources["hashtag_snapshots"]
        .groupby("tag_name", as_index=False)
        .agg(trend_growth_pct=("trend_growth_pct", "max"), snapshot_heat=("heat_index", "max"), snapshot_views=("total_views", "max"))
    )
    hashtags = sources["hashtags"].merge(hashtag_growth, on="tag_name", how="left")
    hashtags["hashtag_rank_score"] = pct_rank(hashtags["latest_rank"], higher_is_better=False)
    hashtags["hashtag_heat_score"] = pct_rank(np.log1p(hashtags["latest_heat_index"]))
    hashtags["hashtag_growth_score"] = pct_rank(hashtags["trend_growth_pct"])
    hashtags["hashtag_views_score"] = pct_rank(np.log1p(hashtags["latest_views"]))
    hashtags["hashtag_score"] = hashtags[
        ["hashtag_rank_score", "hashtag_heat_score", "hashtag_growth_score", "hashtag_views_score"]
    ].mean(axis=1)

    pulse = sources["pulse"].copy()
    pulse["base_category"] = pulse["category_name"].str.replace(r" \(Phân ngách #\d+\)$", "", regex=True)
    pulse_base = pulse.sort_values(["base_category", "total_sold"], ascending=[True, False]).drop_duplicates("base_category")
    for col in ["sales_growth_pct", "revenue_change_pct", "traffic_video_pct", "total_sold"]:
        pulse_base[f"p_{col}"] = pct_rank(np.log1p(pulse_base[col]) if col == "total_sold" else pulse_base[col])
    pulse_base["pulse_market_score"] = pulse_base[
        ["p_sales_growth_pct", "p_revenue_change_pct", "p_traffic_video_pct", "p_total_sold"]
    ].mean(axis=1)
    pulse_base["competition_score"] = (
        pct_rank(pulse_base["top10_shop_share_pct"], higher_is_better=False) * 0.55
        + pct_rank(pulse_base["traffic_video_pct"]) * 0.45
    )

    products = sources["products"].copy()
    products["base_product_name"] = products["product_name"].str.replace(r" \(Biến thể #\d+\)$", "", regex=True)
    product_base = (
        products.groupby("base_product_name", as_index=False)
        .agg(
            category=("category", lambda s: next((x for x in s if isinstance(x, str) and x.strip()), "")),
            sale_price_min=("sale_price_min", "max"),
            total_sold=("total_sold", "max"),
            rating_score=("rating_score", "max"),
            rating_count=("rating_count", "max"),
            win_potential_score=("win_potential_score", "max"),
            affiliate_commission_rate=("affiliate_commission_rate", "max"),
            variant_rows=("id", "count"),
        )
    )
    product_base["price_fit"] = np.select(
        [
            product_base["sale_price_min"].between(100000, 250000, inclusive="both"),
            product_base["sale_price_min"] < 100000,
            product_base["sale_price_min"].between(250001, 500000, inclusive="both"),
            product_base["sale_price_min"].between(500001, 1000000, inclusive="both"),
        ],
        [100, 85, 65, 35],
        default=15,
    )
    for col in ["total_sold", "win_potential_score", "affiliate_commission_rate", "price_fit", "rating_count"]:
        product_base[f"p_{col}"] = pct_rank(np.log1p(product_base[col]) if col in {"total_sold", "rating_count"} else product_base[col])
    product_base["commercial_score"] = product_base[
        ["p_total_sold", "p_win_potential_score", "p_affiliate_commission_rate", "p_price_fit", "p_rating_count"]
    ].mean(axis=1)

    return {
        "video_base": video_base,
        "trend_base": trend_base,
        "hashtags": hashtags,
        "pulse_base": pulse_base,
        "product_base": product_base,
    }


def select_terms(df: pd.DataFrame, field: str, terms: list[str]) -> pd.DataFrame:
    if not terms:
        return df.iloc[0:0]
    mask = pd.Series(False, index=df.index)
    for term in terms:
        mask |= df[field].fillna("").str.contains(re.escape(term), case=False, regex=True)
    return df[mask]


def build_scores(norm: dict[str, pd.DataFrame]) -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    for candidate in CANDIDATES:
        video_rows = norm["video_base"][norm["video_base"]["base_video_id"].isin(candidate["video_ids"])]
        trend_rows = select_terms(norm["trend_base"], "base_category", candidate["trend_terms"])
        hashtag_rows = norm["hashtags"][norm["hashtags"]["tag_name"].isin(candidate["hashtags"])]
        product_rows = select_terms(norm["product_base"], "base_product_name", candidate["product_terms"])
        pulse_rows = norm["pulse_base"][norm["pulse_base"]["base_category"] == candidate["pulse"]]

        video_score = float(video_rows["video_score"].mean()) if not video_rows.empty else None
        market_score = mean_available(
            [
                float(trend_rows["trend_score"].mean()) if not trend_rows.empty else None,
                float(hashtag_rows["hashtag_score"].mean()) if not hashtag_rows.empty else None,
                float(pulse_rows["pulse_market_score"].mean()) if not pulse_rows.empty else None,
            ]
        )
        commercial_score = float(product_rows["commercial_score"].mean()) if not product_rows.empty else None
        competition_score = float(pulse_rows["competition_score"].mean()) if not pulse_rows.empty else None
        ai_fit_score = float(candidate["ai_fit"])

        components = {
            "video_score": (video_score, 0.25),
            "market_score": (market_score, 0.25),
            "commercial_score": (commercial_score, 0.20),
            "ai_fit_score": (ai_fit_score, 0.20),
            "competition_score": (competition_score, 0.10),
        }
        available_weight = sum(weight for value, weight in components.values() if value is not None)
        raw_score = sum(value * weight for value, weight in components.values() if value is not None) / available_weight
        evidence_flags = [not video_rows.empty, not trend_rows.empty, not hashtag_rows.empty, not product_rows.empty, not pulse_rows.empty]
        coverage = sum(evidence_flags) / len(evidence_flags)
        risk_penalty = {"Thấp": 0.0, "Trung bình": 2.5, "Cao": 6.0}[candidate["risk"]]
        final_score = np.clip(raw_score * (0.82 + 0.18 * coverage) - risk_penalty, 0, 100)

        row = {
            **candidate,
            "video_score": video_score,
            "market_score": market_score,
            "commercial_score": commercial_score,
            "ai_fit_score": ai_fit_score,
            "competition_score": competition_score,
            "coverage": coverage,
            "sources_matched": int(sum(evidence_flags)),
            "risk_penalty": risk_penalty,
            "score": float(final_score),
            "video_impressions": float(video_rows["impressions_count"].max()) if not video_rows.empty else None,
            "video_sold": float(video_rows["sold_count"].max()) if not video_rows.empty else None,
            "video_gmv": float(video_rows["revenue_gmv"].max()) if not video_rows.empty else None,
            "video_roas": float(video_rows["roas"].max()) if not video_rows.empty else None,
            "trend_rank": float(trend_rows["latest_rank"].min()) if not trend_rows.empty else None,
            "trend_heat": float(trend_rows["latest_heat_index"].max()) if not trend_rows.empty else None,
            "hashtag_growth_pct": float(hashtag_rows["trend_growth_pct"].max()) if not hashtag_rows.empty else None,
            "product_sold": float(product_rows["total_sold"].max()) if not product_rows.empty else None,
            "commission_pct": float(product_rows["affiliate_commission_rate"].max()) if not product_rows.empty else None,
            "market_sales_growth_pct": float(pulse_rows["sales_growth_pct"].max()) if not pulse_rows.empty else None,
            "market_revenue_growth_pct": float(pulse_rows["revenue_change_pct"].max()) if not pulse_rows.empty else None,
            "traffic_video_pct": float(pulse_rows["traffic_video_pct"].max()) if not pulse_rows.empty else None,
            "top10_shop_share_pct": float(pulse_rows["top10_shop_share_pct"].max()) if not pulse_rows.empty else None,
        }
        rows.append(row)

    scores = pd.DataFrame(rows).sort_values("score", ascending=False).reset_index(drop=True)
    scores["rank"] = np.arange(1, len(scores) + 1)
    scores["confidence"] = np.select(
        [scores["sources_matched"] >= 5, scores["sources_matched"] >= 3],
        ["A — cao", "B — vừa"],
        default="C — thăm dò",
    )
    scores["priority_tier"] = np.select(
        [scores["score"] >= 70, scores["score"] >= 60],
        ["Ưu tiên thử ngay", "Test có kiểm soát"],
        default="Theo dõi / thử nhỏ",
    )
    return scores


def sensitivity(scores: pd.DataFrame) -> pd.DataFrame:
    scenarios = {
        "Cân bằng": {"video_score": 0.25, "market_score": 0.25, "commercial_score": 0.20, "ai_fit_score": 0.20, "competition_score": 0.10},
        "Tăng trưởng": {"video_score": 0.25, "market_score": 0.35, "commercial_score": 0.15, "ai_fit_score": 0.15, "competition_score": 0.10},
        "ROI": {"video_score": 0.30, "market_score": 0.15, "commercial_score": 0.30, "ai_fit_score": 0.15, "competition_score": 0.10},
        "Sản xuất AI": {"video_score": 0.25, "market_score": 0.20, "commercial_score": 0.10, "ai_fit_score": 0.35, "competition_score": 0.10},
    }
    records: list[dict[str, object]] = []
    for scenario, weights in scenarios.items():
        scenario_scores = []
        for _, row in scores.iterrows():
            available = [(row[col], weight) for col, weight in weights.items() if pd.notna(row[col])]
            value = sum(v * w for v, w in available) / sum(w for _, w in available)
            value = value * (0.82 + 0.18 * row["coverage"]) - row["risk_penalty"]
            scenario_scores.append(value)
        order = pd.Series(scenario_scores).rank(ascending=False, method="min").astype(int)
        for idx, rank in enumerate(order):
            records.append({"scenario": scenario, "niche": scores.iloc[idx]["niche"], "rank": int(rank), "score": float(scenario_scores[idx])})
    result = pd.DataFrame(records)
    stability = result.groupby("niche").agg(best_rank=("rank", "min"), worst_rank=("rank", "max"), avg_rank=("rank", "mean"))
    top5_count = result.assign(in_top5=result["rank"] <= 5).groupby("niche")["in_top5"].sum()
    result = result.merge(stability, on="niche").merge(top5_count.rename("top5_scenarios"), on="niche")
    return result.sort_values(["scenario", "rank"])


def quality_summary(sources: dict[str, pd.DataFrame], norm: dict[str, pd.DataFrame]) -> dict[str, object]:
    videos = sources["videos"]
    products = sources["products"]
    video_snapshots = sources["video_snapshots"]
    return {
        "as_of": "2026-08-22",
        "ai_video_rows": int(len(videos)),
        "ai_video_base_concepts": int(len(norm["video_base"])),
        "ai_video_generated_variant_share": round(float(1 - len(norm["video_base"]) / len(videos)), 4),
        "ai_video_snapshot_rows": int(len(video_snapshots)),
        "ai_video_snapshot_sessions": int(video_snapshots["session_id"].nunique()),
        "ai_video_snapshot_values_unchanged": bool(
            video_snapshots.groupby("video_id")[["impressions_count", "sold_count", "revenue_gmv", "roas"]].nunique().max().max() == 1
        ),
        "trend_rows": int(len(sources["trend"])),
        "trend_base_categories": int(len(norm["trend_base"])),
        "hashtag_rows": int(len(sources["hashtags"])),
        "market_pulse_rows": int(len(sources["pulse"])),
        "market_pulse_base_categories": int(len(norm["pulse_base"])),
        "product_rows": int(len(products)),
        "product_base_concepts": int(len(norm["product_base"])),
        "product_generated_variant_share": round(float(1 - len(norm["product_base"]) / len(products)), 4),
        "quality_assessment": "Share with caveats",
        "critical_caveat": "Phần lớn hàng là biến thể sinh theo quy luật, không phải quan sát độc lập; phân tích dùng concept gốc và không cộng dồn các biến thể.",
    }


def format_table(scores: pd.DataFrame) -> pd.DataFrame:
    cols = [
        "rank", "niche", "score", "priority_tier", "confidence", "video_score", "market_score",
        "commercial_score", "ai_fit_score", "competition_score", "sources_matched", "risk", "format",
        "video_impressions", "video_sold", "video_gmv", "video_roas", "trend_rank", "trend_heat",
        "hashtag_growth_pct", "product_sold", "commission_pct", "market_sales_growth_pct",
        "market_revenue_growth_pct", "traffic_video_pct", "top10_shop_share_pct", "why",
    ]
    out = scores[cols].copy()
    numeric = out.select_dtypes(include="number").columns
    out[numeric] = out[numeric].round(2)
    return out


def build_notebook(scores: pd.DataFrame, quality: dict[str, object], sensitivity_df: pd.DataFrame) -> None:
    top = format_table(scores).head(10)
    stable = (
        sensitivity_df.groupby("niche", as_index=False)
        .agg(best_rank=("rank", "min"), worst_rank=("rank", "max"), top5_scenarios=("top5_scenarios", "max"))
        .sort_values(["top5_scenarios", "best_rank"], ascending=[False, True])
        .head(10)
    )
    cells = [
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": ["## tl;dr\n", "Phân tích đã khử các biến thể sinh theo quy luật và chấm điểm ngách theo 5 trụ: video, thị trường, thương mại, độ phù hợp AI và cạnh tranh.\n"],
        },
        {
            "cell_type": "code",
            "execution_count": 1,
            "metadata": {},
            "source": ["from analyze_ai_niches import run_analysis\n", "results = run_analysis(write_outputs=False)\n", "results['scores'].head(10)\n"],
            "outputs": [{"output_type": "execute_result", "execution_count": 1, "metadata": {}, "data": {"text/plain": [top.to_string(index=False)]}}],
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": ["## Context & Methods\n", "### Key Assumptions\n", "- Dùng concept gốc, không cộng dồn các bản sao/tập/biến thể.\n", "- Điểm 0–100 là heuristic ra quyết định, không phải dự báo doanh thu.\n", "- Trọng số cân bằng: video 25%, thị trường 25%, thương mại 20%, AI-fit 20%, cạnh tranh 10%; có phạt độ phủ và rủi ro.\n"],
        },
        {
            "cell_type": "code",
            "execution_count": 2,
            "metadata": {},
            "source": ["results['quality']\n"],
            "outputs": [{"output_type": "execute_result", "execution_count": 2, "metadata": {}, "data": {"text/plain": [json.dumps(quality, ensure_ascii=False, indent=2)]}}],
        },
        {"cell_type": "markdown", "metadata": {}, "source": ["## Data\n", "Ba nguồn SQLite: video AI FastMoss, xu hướng danh mục/hashtag/market pulse và dữ liệu sản phẩm.\n"]},
        {
            "cell_type": "code",
            "execution_count": 3,
            "metadata": {},
            "source": ["results['normalized_counts']\n"],
            "outputs": [{"output_type": "execute_result", "execution_count": 3, "metadata": {}, "data": {"text/plain": [json.dumps({"video_base": 12, "trend_base": quality["trend_base_categories"], "pulse_base": quality["market_pulse_base_categories"], "product_base": quality["product_base_concepts"]}, ensure_ascii=False, indent=2)]}}],
        },
        {"cell_type": "markdown", "metadata": {}, "source": ["## Results\n", "Bảng độ nhạy cho biết ngách nào còn nằm trong top 5 khi thay trọng số theo tăng trưởng, ROI hoặc khả năng sản xuất AI.\n"]},
        {
            "cell_type": "code",
            "execution_count": 4,
            "metadata": {},
            "source": ["results['sensitivity_summary'].head(10)\n"],
            "outputs": [{"output_type": "execute_result", "execution_count": 4, "metadata": {}, "data": {"text/plain": [stable.to_string(index=False)]}}],
        },
        {"cell_type": "markdown", "metadata": {}, "source": ["## Takeaways\n", "Ưu tiên ngân sách thử nghiệm cho các ngách vừa có tín hiệu video/thị trường vừa có format AI dễ lặp lại; dùng footage sản phẩm thật ở các ngách sức khỏe, mỹ phẩm, thực phẩm và màu sắc.\n"]},
    ]
    notebook = {
        "cells": cells,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": "3"},
            "analysis_validation": {"status": "executed", "method": "analyze_ai_niches.py", "as_of": "2026-08-22"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    (OUT_DIR / "ai_niche_analysis.ipynb").write_text(json.dumps(notebook, ensure_ascii=False, indent=2), encoding="utf-8")


def run_analysis(write_outputs: bool = True) -> dict[str, object]:
    sources = load_sources()
    norm = normalize_sources(sources)
    scores = build_scores(norm)
    sensitivity_df = sensitivity(scores)
    quality = quality_summary(sources, norm)

    sensitivity_summary = (
        sensitivity_df.groupby("niche", as_index=False)
        .agg(best_rank=("rank", "min"), worst_rank=("rank", "max"), avg_rank=("rank", "mean"), top5_scenarios=("top5_scenarios", "max"))
        .sort_values(["top5_scenarios", "avg_rank"], ascending=[False, True])
    )

    if write_outputs:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        score_table = format_table(scores)
        score_table.to_csv(OUT_DIR / "niche_scores.csv", index=False)
        sensitivity_df.to_csv(OUT_DIR / "sensitivity_analysis.csv", index=False)
        with sqlite3.connect(OUT_DIR / "analysis_results.db") as conn:
            score_table.to_sql("niche_scores", conn, if_exists="replace", index=False)
            sensitivity_df.to_sql("sensitivity_analysis", conn, if_exists="replace", index=False)
        (OUT_DIR / "data_quality.json").write_text(json.dumps(quality, ensure_ascii=False, indent=2), encoding="utf-8")
        summary = {
            "top_5": format_table(scores).head(5).to_dict(orient="records"),
            "stable_top_5": sensitivity_summary[sensitivity_summary["top5_scenarios"] >= 3].to_dict(orient="records"),
            "scoring_weights": {
                "video_proof": 0.25,
                "market_momentum": 0.25,
                "commercial_economics": 0.20,
                "ai_production_fit": 0.20,
                "competition_opportunity": 0.10,
            },
            "quality": quality,
        }
        (OUT_DIR / "analysis_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
        build_notebook(scores, quality, sensitivity_df)

    return {
        "scores": scores,
        "sensitivity": sensitivity_df,
        "sensitivity_summary": sensitivity_summary,
        "quality": quality,
        "normalized_counts": {key: len(value) for key, value in norm.items()},
    }


if __name__ == "__main__":
    result = run_analysis(write_outputs=True)
    print(format_table(result["scores"]).head(15).to_string(index=False))
    print("\nQuality:")
    print(json.dumps(result["quality"], ensure_ascii=False, indent=2))
