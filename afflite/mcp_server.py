#!/usr/bin/env python3
"""
Affiliate Marketplace MCP Server with Resilience, Doctor & Auto-Repair
Implements Model Context Protocol (MCP) JSON-RPC 2.0 over Stdio.
"""
import sys
import os
import json
import logging

sys.path.insert(0, "/Volumes/Agency/Products")

from afflite.shopee import run_shopee_search, run_shopee_seller, run_shopee_product
from afflite.tiktok import run_tiktok_search, run_tiktok_seller, run_tiktok_product
from afflite.video_prompts import generate_video_prompt_package
from afflite.video_factory_bridge import create_videofactory_project, list_videofactory_projects
from afflite.resilience import run_marketplace_doctor, run_marketplace_repair, MarketplaceError
from afflite.db import get_connection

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
        "description": "Query local SQLite database /Volumes/Agency/Products/data/products.db to inspect products, variants, shops, or active video projects.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query_type": {"type": "string", "enum": ["products", "variants", "reviews", "shops", "video_projects"], "default": "products"},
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
            q_type = args.get("query_type", "products")
            limit = args.get("limit", 10)
            if q_type == "video_projects":
                return {"video_projects": list_videofactory_projects()}
            conn = get_connection()
            cursor = conn.cursor()
            table_map = {
                "products": "products",
                "variants": "product_variants",
                "reviews": "product_reviews",
                "shops": "shops"
            }
            tbl = table_map.get(q_type, "products")
            cursor.execute(f"SELECT * FROM {tbl} LIMIT ?", (limit,))
            rows = [dict(r) for r in cursor.fetchall()]
            conn.close()
            return {"table": tbl, "results": rows, "count": len(rows)}

        elif name == "marketplace_doctor":
            return run_marketplace_doctor()

        elif name == "marketplace_repair":
            return run_marketplace_repair()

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
                            "version": "1.1.0"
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

def main():
    run_mcp_server()

if __name__ == "__main__":
    main()
