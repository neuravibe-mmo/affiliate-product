from afflite.db import get_connection
#!/usr/bin/env python3
"""
Affiliate Marketplace MCP Server with FastMoss Benchmark & Winning Validator
Implements Model Context Protocol (MCP) JSON-RPC 2.0 over Stdio.
"""
import sys
import os
import json
import logging

sys.path.insert(0, "/Volumes/Agency/Products")

from afflite.shopee import run_shopee_search, run_shopee_seller, run_shopee_product
from afflite.tiktok import run_tiktok_search, run_tiktok_seller, run_tiktok_product
from afflite.fastmoss_extractor import extract_fastmoss_intelligence
from afflite.winning_validator import validate_winning_product
from afflite.video_prompts import generate_video_prompt_package
from afflite.video_factory_bridge import create_videofactory_project, list_videofactory_projects
from afflite.resilience import run_marketplace_doctor, run_marketplace_repair, MarketplaceError
from afflite.category_trends_db import get_trends_connection
from afflite.category_trends_crawler import crawl_fastmoss_category_trends, query_category_trends
from afflite.fastmoss_trends_db import query_all_category_trends

logging.basicConfig(level=logging.INFO, stream=sys.stderr, format="%(asctime)s [%(levelname)s] %(message)s")

TOOLS = [
    {
        "name": "search_affiliate_products",
        "description": "Search winning e-commerce products across Shopee and TikTok Shop Vietnam, expanding keywords and ranking by Affiliate Win Score.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Seed product idea, category or search query"},
                "platform": {"type": "string", "enum": ["all", "shopee", "tiktok"], "default": "all", "description": "Target platform"}
            },
            "required": ["query"]
        }
    },
    {
        "name": "audit_seller",
        "description": "Audit store metrics, fulfillment reliability (on-time dispatch rate, cancellation rate), seller health score (0-100), and vouchers on Shopee or TikTok Shop.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "shop": {"type": "string", "description": "Shop name, username or shop URL"},
                "platform": {"type": "string", "enum": ["shopee", "tiktok"], "description": "Target platform"}
            },
            "required": ["shop", "platform"]
        }
    },
    {
        "name": "extract_product_intelligence",
        "description": "Extract full PDP specs, 5 SKU variants from 'Select options' drawer, pricing, and 10+ curated seed reviews with video/photo attachments into SQLite.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "Shopee or TikTok Shop product URL / ID"}
            },
            "required": ["url"]
        }
    },
    {
        "name": "extract_fastmoss_benchmark",
        "description": "Extract high-revenue competitor videos (28-day sales, ad spend, ROAS, plays, URLs), SKU volume shares, seller vs KOC dominance, and related graph from FastMoss.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "url_or_id": {"type": "string", "description": "FastMoss product URL or numeric product ID"}
            },
            "required": ["url_or_id"]
        }
    },
    {
        "name": "validate_winning_product",
        "description": "Cross-verify multi-source data (Shopee, TikTok Shop, FastMoss) and compute 6-pillar Affiliate Win Index, best-seller SKU, and AI hook recommendations.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "product_id": {"type": "string", "description": "Product ID or FastMoss ID in SQLite database"}
            },
            "required": ["product_id"]
        }
    },
    {
        "name": "get_benchmark_videos",
        "description": "Retrieve high-revenue competitor benchmark videos with 28-day stats, ad ROAS, and AI hook analyses for training and modeling AI video scripts.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "product_id": {"type": "string", "description": "Product ID in SQLite database"}
            },
            "required": ["product_id"]
        }
    },
    {
        "name": "get_product_related_graph",
        "description": "Retrieve cross-sell and bundle product graph network with correlation scores for AI embeddings and product clustering.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "product_id": {"type": "string", "description": "Product ID in SQLite database"}
            },
            "required": ["product_id"]
        }
    },
    {
        "name": "get_seed_reviews",
        "description": "Retrieve high-converting seed customer reviews from SQLite categorized by pain points, objections, and media attachments for video scripts.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "product_id": {"type": "string", "description": "Product ID in SQLite database"},
                "has_media_only": {"type": "boolean", "default": True, "description": "Filter only reviews with image/video attachments"},
                "limit": {"type": "integer", "default": 5, "description": "Number of reviews to retrieve"}
            },
            "required": ["product_id"]
        }
    },
    {
        "name": "create_videofactory_project",
        "description": "Create a complete ready-to-render VideoFactory (AIEV) project folder at /Volumes/Agency/VideoFactory/video-projects/<slug> with 6 CRO scenes, meta.json, and assets.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "product_id": {"type": "string", "description": "Product ID from SQLite database"},
                "voice_engine": {"type": "string", "enum": ["VieNeu-TTS", "Gemini"], "default": "VieNeu-TTS", "description": "TTS voice engine"}
            },
            "required": ["product_id"]
        }
    },
    {
        "name": "generate_video_storyboard",
        "description": "Generate a 45s AI video storyboard with 6 structured scenes (Hook, Problem, Hero Reveal, USP, Social Proof, CTA) and Veo 3.1 visual prompts.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "product_id": {"type": "string", "description": "Product ID in SQLite database"}
            },
            "required": ["product_id"]
        }
    },
    {
        "name": "query_marketplace_database",
        "description": "Query local SQLite databases (products.db, fastmoss_products.db, fastmoss_category_trends.db, fastmoss_mcn_agencies.db, fastmoss_ai_videos.db) with predefined query_type or custom raw SELECT sql.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "database": {"type": "string", "enum": ["products.db", "fastmoss_products.db", "fastmoss_category_trends.db", "fastmoss_mcn_agencies.db", "fastmoss_ai_videos.db"], "default": "products.db", "description": "Database file name"},
                "query_type": {"type": "string", "enum": ["products", "variants", "reviews", "benchmark_videos", "shops", "video_projects", "category_trends", "hashtag_trends", "mcn_leaderboard", "hotlist_products", "hotlist_snapshots", "ai_videos"], "default": "products"},
                "raw_sql": {"type": "string", "description": "Optional custom read-only SQL query (SELECT only)"},
                "limit": {"type": "integer", "default": 10}
            }
        }
    },
    {
        "name": "marketplace_doctor",
        "description": "Diagnose system health across Database, VideoFactory engine, Chrome browser stream, and Multi-Agent MCP client registries.",
        "inputSchema": {
            "type": "object",
            "properties": {}
        }
    },
    {
        "name": "marketplace_repair",
        "description": "Automatically heal and repair SQLite tables, VideoFactory directory structures, permissions, and sync MCP configuration files across all clients.",
        "inputSchema": {
            "type": "object",
            "properties": {}
        }
    },
    {
        "name": "get_category_trends",
        "description": "Retrieve trending product categories, rank deltas, growth indicators, heat index, and engagement metrics from FastMoss dedicated SQLite database.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "region": {"type": "string", "default": "VN", "description": "Country region code (VN, TH, PH...)"},
                "sort_by": {"type": "string", "enum": ["growth", "rank", "heat", "impressions"], "default": "growth"},
                "limit": {"type": "integer", "default": 20}
            }
        }
    },
    {
        "name": "crawl_category_trends",
        "description": "Run automated human-like crawler across FastMoss Category Trends pages and persist to separate SQLite DB.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "region": {"type": "string", "default": "VN"},
                "pages": {"type": "integer", "default": 5},
                "start_page": {"type": "integer", "default": 1}
            }
        }
    }
]

def handle_tool_call(name: str, args: dict) -> dict:
    logging.info(f"Handling tool call: {name} with args: {args}")
    try:
        if name == "search_affiliate_products":
            query = args.get("query", "")
            platform = args.get("platform", "all")
            res = {}
            if platform in ["all", "shopee"]:
                res["shopee"] = run_shopee_search(query)
            if platform in ["all", "tiktok"]:
                res["tiktok"] = run_tiktok_search(query)
            return res

        elif name == "audit_seller":
            shop = args.get("shop", "")
            platform = args.get("platform", "shopee")
            if platform == "shopee":
                return run_shopee_seller(shop)
            else:
                return run_tiktok_seller(shop)

        elif name == "extract_product_intelligence":
            url = args.get("url", "")
            if "tiktok.com" in url or "172946" in url:
                return run_tiktok_product(url)
            else:
                return run_shopee_product(url)

        elif name == "extract_fastmoss_benchmark":
            target = args.get("url_or_id", "")
            return extract_fastmoss_intelligence(target)

        elif name == "validate_winning_product":
            p_id = args.get("product_id", "")
            return validate_winning_product(p_id)

        elif name == "get_benchmark_videos":
            p_id = args.get("product_id", "")
            from afflite.fastmoss_products_db import get_fastmoss_products_connection
            conn = get_fastmoss_products_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM fastmoss_benchmark_videos WHERE product_id = ? OR product_id = ? ORDER BY revenue_28d DESC", (p_id, f"fastmoss_{p_id}"))
            vids = [dict(r) for r in cursor.fetchall()]
            conn.close()
            return {"product_id": p_id, "benchmark_videos": vids, "count": len(vids)}

        elif name == "get_product_related_graph":
            p_id = args.get("product_id", "")
            from afflite.fastmoss_products_db import get_fastmoss_products_connection
            conn = get_fastmoss_products_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM fastmoss_related_graph WHERE target_product_id = ? OR target_product_id = ? ORDER BY correlation_score DESC", (p_id, f"fastmoss_{p_id}"))
            rel = [dict(r) for r in cursor.fetchall()]
            conn.close()
            return {"target_product_id": p_id, "related_graph": rel, "count": len(rel)}

        elif name == "get_seed_reviews":
            p_id = args.get("product_id", "")
            has_media = args.get("has_media_only", True)
            limit = args.get("limit", 5)
            conn = get_connection()
            cursor = conn.cursor()
            if has_media:
                cursor.execute("SELECT * FROM product_reviews WHERE product_id = ? AND media_type != 'none' ORDER BY ai_usefulness_score DESC LIMIT ?", (p_id, limit))
            else:
                cursor.execute("SELECT * FROM product_reviews WHERE product_id = ? ORDER BY ai_usefulness_score DESC LIMIT ?", (p_id, limit))
            rows = [dict(r) for r in cursor.fetchall()]
            conn.close()
            return {"product_id": p_id, "reviews": rows, "count": len(rows)}

        elif name == "create_videofactory_project":
            p_id = args.get("product_id", "")
            return create_videofactory_project(p_id)

        elif name == "generate_video_storyboard":
            p_id = args.get("product_id", "")
            return generate_video_prompt_package(p_id)

        elif name == "query_marketplace_database":
            db_name = args.get("database", "products.db")
            q_type = args.get("query_type", "products")
            raw_sql = args.get("raw_sql")
            limit = args.get("limit", 10)
            if q_type == "video_projects":
                return {"video_projects": list_videofactory_projects()}
            
            # Select target database connection
            if db_name == "fastmoss_products.db":
                from afflite.fastmoss_products_db import get_fastmoss_products_connection
                conn = get_fastmoss_products_connection()
                default_table = "fastmoss_products"
                fm_table_map = {
                    "products": "fastmoss_products",
                    "hotlist_products": "fastmoss_products",
                    "hotlist_snapshots": "fastmoss_hotlist_snapshots",
                    "benchmark_videos": "fastmoss_benchmark_videos",
                    "viability": "fastmoss_affiliate_viability",
                    "sku_analytics": "fastmoss_sku_analytics",
                    "related_graph": "fastmoss_related_graph"
                }
                tbl = fm_table_map.get(q_type, default_table)
            elif db_name == "fastmoss_category_trends.db":
                from afflite.category_trends_db import get_trends_connection
                conn = get_trends_connection()
                tbl = "category_trend_analytics" if "category" in q_type else "hashtag_trend_analytics"
            elif db_name == "fastmoss_mcn_agencies.db":
                from afflite.mcn_db import get_mcn_connection
                conn = get_mcn_connection()
                tbl = "mcn_analytics"
            elif db_name == "fastmoss_ai_videos.db":
                from afflite.ai_videos_db import get_ai_videos_connection
                conn = get_ai_videos_connection()
                tbl = "ai_videos"
            else:
                conn = get_connection()
                native_map = {
                    "products": "products",
                    "variants": "product_variants",
                    "reviews": "product_reviews",
                    "shops": "shops",
                    "search_results": "search_results"
                }
                tbl = native_map.get(q_type, "products")

            cursor = conn.cursor()
            if raw_sql and raw_sql.strip().upper().startswith("SELECT"):
                cursor.execute(raw_sql)
            else:
                cursor.execute(f"SELECT * FROM {tbl} LIMIT ?", (limit,))
            rows = [dict(r) for r in cursor.fetchall()]
            conn.close()
            return {"database": db_name, "table": tbl, "results": rows, "count": len(rows)}

        elif name == "marketplace_doctor":
            return run_marketplace_doctor()

        elif name == "marketplace_repair":
            return run_marketplace_repair()

        elif name == "get_category_trends":
            region = args.get("region", "VN")
            sort_by = args.get("sort_by", "growth")
            limit = args.get("limit", 20)
            rows = query_category_trends(limit=limit)
            return {"region": region, "sort_by": sort_by, "categories": rows, "count": len(rows)}

        elif name == "crawl_category_trends":
            region = args.get("region", "VN")
            pages = args.get("pages", 5)
            start_page = args.get("start_page", 1)
            return run_fastmoss_category_crawler(region=region, pages=pages, start_page=start_page)

        else:
            return {"error": f"Tool '{name}' not found."}
    except MarketplaceError as me:
        return me.to_dict()
    except Exception as e:
        logging.error(f"Error in tool {name}: {e}")
        return {
            "status": "error",
            "error_code": "INTERNAL_TOOL_ERROR",
            "message": str(e),
            "suggestion": "Run 'marketplace_doctor' or 'marketplace_repair' to fix."
        }

def run_mcp_server():
    logging.info("Starting Affiliate Marketplace MCP Server (Stdio)...")
    while True:
        try:
            line = sys.stdin.readline()
            if not line:
                break
            line = line.strip()
            if not line:
                continue
            req = json.loads(line)
            req_id = req.get("id")
            method = req.get("method")
            params = req.get("params", {})

            # 1. initialize
            if method == "initialize":
                resp = {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "protocolVersion": "2024-11-05",
                        "capabilities": {
                            "tools": {"listChanged": False},
                            "resources": {"subscribe": False, "listChanged": False}
                        },
                        "serverInfo": {
                            "name": "affiliate-marketplace",
                            "version": "1.2.0"
                        }
                    }
                }
            # 2. ping
            elif method == "ping":
                resp = {"jsonrpc": "2.0", "id": req_id, "result": {}}
            # 3. tools/list
            elif method == "tools/list":
                resp = {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {"tools": TOOLS}
                }
            # 4. tools/call
            elif method == "tools/call":
                tool_name = params.get("name")
                tool_args = params.get("arguments", {})
                tool_output = handle_tool_call(tool_name, tool_args)
                resp = {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [
                            {
                                "type": "text",
                                "text": json.dumps(tool_output, ensure_ascii=False, indent=2)
                            }
                        ],
                        "isError": tool_output.get("status") == "error"
                    }
                }
            # 5. resources/list
            elif method == "resources/list":
                resp = {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "resources": [
                            {
                                "uri": "affiliate://database/products",
                                "name": "E-Commerce Products Catalog",
                                "mimeType": "application/json"
                            },
                            {
                                "uri": "affiliate://videofactory/projects",
                                "name": "VideoFactory Projects List",
                                "mimeType": "application/json"
                            }
                        ]
                    }
                }
            elif method and method.startswith("notifications/"):
                continue
            else:
                resp = {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {"code": -32601, "message": f"Method '{method}' not found."}
                }

            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()
        except Exception as e:
            logging.error(f"Server loop error: {e}")

if __name__ == "__main__":
    run_mcp_server()
