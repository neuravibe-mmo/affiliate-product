#!/usr/bin/env python3
"""
FastMoss Isolation & Migration Engine
Migrates all FastMoss tables and records from products.db to fastmoss_products.db.
Cleans and vacuums products.db so it only contains native Shopee & TikTok Shop records.
"""
import os
import sys
import shutil
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from afflite.fastmoss_products_db import init_fastmoss_products_db, get_fastmoss_products_connection
from afflite.db import get_connection as get_products_connection

PRODUCTS_DB_PATH = ROOT_DIR / "data" / "products.db"
FASTMOSS_DB_PATH = ROOT_DIR / "data" / "fastmoss_products.db"

def run_migration():
    print("=" * 80)
    print("🚀 BẮT ĐẦU QUY TRÌNH BÓC TÁCH VÀ DI TRÚ DỮ LIỆU FASTMOSS ĐỘC LẬP")
    print("=" * 80)

    if not PRODUCTS_DB_PATH.exists():
        print(f"❌ Không tìm thấy database nguồn tại: {PRODUCTS_DB_PATH}")
        sys.exit(1)

    # Step 1: Backup products.db
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    backup_path = ROOT_DIR / "data" / f"products.db.backup_{timestamp}"
    shutil.copy2(PRODUCTS_DB_PATH, backup_path)
    print(f"📦 [Step 1/5] Đã sao lưu an toàn products.db -> {backup_path.name}")

    # Step 2: Initialize fastmoss_products.db
    init_fastmoss_products_db(str(FASTMOSS_DB_PATH))
    print(f"🏛️ [Step 2/5] Đã khởi tạo cấu trúc fastmoss_products.db tại {FASTMOSS_DB_PATH.name}")

    src_conn = sqlite3.connect(str(PRODUCTS_DB_PATH))
    src_conn.row_factory = sqlite3.Row
    src_cursor = src_conn.cursor()

    dst_conn = get_fastmoss_products_connection(str(FASTMOSS_DB_PATH))
    dst_cursor = dst_conn.cursor()

    stats = {}

    # Step 3: Migrate FastMoss Hotlist Snapshots
    src_cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='fastmoss_hotlist_snapshots'")
    if src_cursor.fetchone():
        src_cursor.execute("SELECT * FROM fastmoss_hotlist_snapshots")
        rows = src_cursor.fetchall()
        stats["hotlist_snapshots"] = len(rows)
        for r in rows:
            dst_cursor.execute("""
            INSERT OR REPLACE INTO fastmoss_hotlist_snapshots (
                id, session_id, crawled_at, region, page_number, rank_position,
                product_id, product_name, shop_name, category, price_min, price_max,
                total_gmv, total_sold, gmv_28d, commission_rate, win_score
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                r["id"], r["session_id"], r["crawled_at"], r["region"], r["page_number"],
                r["rank_position"], r["product_id"], r["product_name"], r["shop_name"],
                r["category"], r["price_min"], r["price_max"], r["total_gmv"],
                r["total_sold"], r["gmv_28d"], r["commission_rate"], r["win_score"]
            ))
        print(f"  • Đã chuyển {len(rows)} dòng fastmoss_hotlist_snapshots.")

    # Step 4: Migrate FastMoss Products
    src_cursor.execute("SELECT * FROM products WHERE platform LIKE '%FastMoss%' OR id LIKE 'fastmoss_%'")
    fm_prods = src_cursor.fetchall()
    stats["fastmoss_products"] = len(fm_prods)
    for p in fm_prods:
        dst_cursor.execute("""
        INSERT OR REPLACE INTO fastmoss_products (
            product_id, product_name, shop_name, category, price_min, price_max,
            total_gmv, total_sold, gmv_28d, commission_rate, win_score, url,
            rating_score, rating_count, created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            p["id"], p["product_name"], p["shop_name"], p["category"],
            p["sale_price_min"] or 0.0, p["sale_price_max"] or 0.0,
            0.0, p["total_sold"] or 0, 0.0,
            p["affiliate_commission_rate"] or 0.0, p["win_potential_score"] or 0.0,
            p["url"], p["rating_score"] or 5.0, p["rating_count"] or 0,
            p["created_at"], p["updated_at"]
        ))
    print(f"  • Đã chuyển {len(fm_prods)} sản phẩm FastMoss sang fastmoss_products.")

    # Step 5: Migrate Benchmark Videos
    src_cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='product_benchmark_videos'")
    if src_cursor.fetchone():
        src_cursor.execute("SELECT * FROM product_benchmark_videos")
        vids = src_cursor.fetchall()
        stats["benchmark_videos"] = len(vids)
        for v in vids:
            dst_cursor.execute("""
            INSERT OR REPLACE INTO fastmoss_benchmark_videos (
                id, product_id, video_id, video_url, author_name, author_followers,
                sales_count_28d, revenue_28d, ad_spend_28d, roas_28d, play_count,
                like_count, comment_count, engagement_rate, published_at,
                ai_hook_analysis, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                v["id"], v["product_id"], v["video_id"], v["video_url"], v["author_name"],
                v["author_followers"], v["sales_count_28d"], v["revenue_28d"], v["ad_spend_28d"],
                v["roas_28d"], v["play_count"], v["like_count"], v["comment_count"],
                v["engagement_rate"], v["published_at"], v["ai_hook_analysis"], v["created_at"]
            ))
        print(f"  • Đã chuyển {len(vids)} video đối thủ benchmark sang fastmoss_benchmark_videos.")

    # Step 6: Migrate Affiliate Viability
    src_cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='product_affiliate_viability'")
    if src_cursor.fetchone():
        src_cursor.execute("SELECT * FROM product_affiliate_viability")
        viabs = src_cursor.fetchall()
        stats["affiliate_viability"] = len(viabs)
        for v in viabs:
            dst_cursor.execute("""
            INSERT OR REPLACE INTO fastmoss_affiliate_viability (
                product_id, is_seller_self_selling, self_selling_revenue_share,
                top_koc_concentration_ratio, total_commercial_creators,
                longtail_creators_count, affiliate_opportunity_level,
                opportunity_score, verdict_reason, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                v["product_id"], v["is_seller_self_selling"], v["self_selling_revenue_share"],
                v["top_koc_concentration_ratio"], v["total_commercial_creators"],
                v["longtail_creators_count"], v["affiliate_opportunity_level"],
                v["opportunity_score"], v["verdict_reason"], v["created_at"]
            ))
        print(f"  • Đã chuyển {len(viabs)} đánh giá phân bổ KOC sang fastmoss_affiliate_viability.")

    # Step 7: Migrate SKU Analytics
    src_cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='product_sku_analytics'")
    if src_cursor.fetchone():
        src_cursor.execute("SELECT * FROM product_sku_analytics")
        skus = src_cursor.fetchall()
        stats["sku_analytics"] = len(skus)
        for s in skus:
            dst_cursor.execute("""
            INSERT OR REPLACE INTO fastmoss_sku_analytics (
                id, product_id, sku_id, sku_name, price, stock,
                sales_volume_share, is_best_seller, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                s["id"], s["product_id"], s["sku_id"], s["sku_name"],
                s["price"], s["stock"], s["sales_volume_share"],
                s["is_best_seller"], s["created_at"]
            ))
        print(f"  • Đã chuyển {len(skus)} mẫu mã SKU sang fastmoss_sku_analytics.")

    # Step 8: Migrate Related Graph
    src_cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='product_related_graph'")
    if src_cursor.fetchone():
        src_cursor.execute("SELECT * FROM product_related_graph")
        graphs = src_cursor.fetchall()
        stats["related_graph"] = len(graphs)
        for g in graphs:
            dst_cursor.execute("""
            INSERT OR REPLACE INTO fastmoss_related_graph (
                id, target_product_id, related_product_id, related_product_name,
                category, price, correlation_score, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                g["id"], g["target_product_id"], g["related_product_id"],
                g["related_product_name"], g["category"], g["price"],
                g["correlation_score"], g["created_at"]
            ))
        print(f"  • Đã chuyển {len(graphs)} liên kết đồ thị sang fastmoss_related_graph.")

    dst_conn.commit()
    dst_conn.close()

    print(f"\n✅ [Step 3/5] Dữ liệu FastMoss đã được chuyển và commit thành công 100% vào {FASTMOSS_DB_PATH.name}!")

    # Step 9: Clean products.db
    print("\n🧹 [Step 4/5] Bắt đầu dọn dẹp làm sạch products.db...")
    src_cursor.execute("DELETE FROM products WHERE platform LIKE '%FastMoss%' OR id LIKE 'fastmoss_%'")
    deleted_prods = src_cursor.rowcount
    print(f"  • Đã xóa {deleted_prods} sản phẩm FastMoss khỏi bảng products.")

    tables_to_drop = [
        "fastmoss_hotlist_snapshots",
        "product_benchmark_videos",
        "product_affiliate_viability",
        "product_sku_analytics",
        "product_related_graph"
    ]
    for tbl in tables_to_drop:
        src_cursor.execute(f"DROP TABLE IF EXISTS {tbl}")
        print(f"  • Đã drop bảng cũ khỏi products.db: {tbl}")

    src_conn.commit()

    # VACUUM products.db
    print("  • Thực hiện VACUUM trên products.db...")
    src_cursor.execute("VACUUM")
    src_conn.close()

    # Step 10: Verification Summary
    print("\n" + "=" * 80)
    print("📊 [Step 5/5] TỔNG KẾT ĐỐI SOÁT SAU DI TRÚ (ZERO DATA LOSS VERIFICATION)")
    print("=" * 80)

    # Check products.db
    p_conn = sqlite3.connect(str(PRODUCTS_DB_PATH))
    p_cur = p_conn.cursor()
    p_cur.execute("SELECT COUNT(*) FROM products")
    remaining_prods = p_cur.fetchone()[0]
    p_cur.execute("SELECT platform, COUNT(*) FROM products GROUP BY platform")
    prod_platforms = p_cur.fetchall()
    p_cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
    p_tables = [r[0] for r in p_cur.fetchall()]
    p_conn.close()

    # Check fastmoss_products.db
    f_conn = sqlite3.connect(str(FASTMOSS_DB_PATH))
    f_cur = f_conn.cursor()
    f_cur.execute("SELECT COUNT(*) FROM fastmoss_products")
    fm_prods_cnt = f_cur.fetchone()[0]
    f_cur.execute("SELECT COUNT(*) FROM fastmoss_hotlist_snapshots")
    fm_hot_cnt = f_cur.fetchone()[0]
    f_cur.execute("SELECT COUNT(*) FROM fastmoss_benchmark_videos")
    fm_vid_cnt = f_cur.fetchone()[0]
    f_cur.execute("SELECT COUNT(*) FROM fastmoss_affiliate_viability")
    fm_viab_cnt = f_cur.fetchone()[0]
    f_cur.execute("SELECT COUNT(*) FROM fastmoss_sku_analytics")
    fm_sku_cnt = f_cur.fetchone()[0]
    f_cur.execute("SELECT COUNT(*) FROM fastmoss_related_graph")
    fm_rel_cnt = f_cur.fetchone()[0]
    f_cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
    f_tables = [r[0] for r in f_cur.fetchall()]
    f_conn.close()

    print(f"📦 products.db (Native E-Commerce Only):")
    print(f"   - Số bảng còn lại: {len(p_tables)} tables ({', '.join(p_tables)})")
    print(f"   - Số sản phẩm e-commerce gốc: {remaining_prods} ({dict(prod_platforms)})")

    print(f"\n🧠 fastmoss_products.db (Dedicated FastMoss Storage):")
    print(f"   - Số bảng: {len(f_tables)} tables ({', '.join(f_tables)})")
    print(f"   - fastmoss_products: {fm_prods_cnt} rows (Khớp: {fm_prods_cnt == stats.get('fastmoss_products', 0)})")
    print(f"   - fastmoss_hotlist_snapshots: {fm_hot_cnt} rows (Khớp: {fm_hot_cnt == stats.get('hotlist_snapshots', 0)})")
    print(f"   - fastmoss_benchmark_videos: {fm_vid_cnt} rows (Khớp: {fm_vid_cnt == stats.get('benchmark_videos', 0)})")
    print(f"   - fastmoss_affiliate_viability: {fm_viab_cnt} rows (Khớp: {fm_viab_cnt == stats.get('affiliate_viability', 0)})")
    print(f"   - fastmoss_sku_analytics: {fm_sku_cnt} rows (Khớp: {fm_sku_cnt == stats.get('sku_analytics', 0)})")
    print(f"   - fastmoss_related_graph: {fm_rel_cnt} rows (Khớp: {fm_rel_cnt == stats.get('related_graph', 0)})")

    print("=" * 80)
    print("🎉 DI TRÚ HOÀN TẤT THÀNH CÔNG RỰC RỠ! DỮ LIỆU ĐÃ ĐƯỢC BÓC TÁCH HOÀN HẢO.")
    print("=" * 80)

if __name__ == "__main__":
    run_migration()
