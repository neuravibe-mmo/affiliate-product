#!/usr/bin/env python3
"""Minimal stdio MCP server for affiliate-win-finder."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from winning_finder import (
    audit_marketplace_seller,
    discover_winning_products,
    generate_affiliate_video_brief,
    get_ai_video_patterns,
    get_market_opportunity,
    get_product_intelligence,
    get_winning_product_details,
    query_fastmoss_intelligence,
    run_affiliate_job,
    search_marketplace_products,
    validate_affiliate_candidate,
)


TOOLS = [
    {
        "name": "discover_winning_products",
        "description": "Quét FastMoss, TikTok Shop và Shopee VN để trả tới Top 100 ứng viên WIN, ưu tiên cơ hội cho creator mới.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Từ khóa hoặc ngách sản phẩm cần nghiên cứu."},
                "limit": {"type": "integer", "minimum": 1, "maximum": 100, "default": 100},
            },
            "required": ["query"],
        },
    },
    {
        "name": "get_winning_product_details",
        "description": "Lấy bằng chứng, SKU và hook của một ứng viên từ kết quả discover gần nhất trong phiên MCP.",
        "inputSchema": {
            "type": "object",
            "properties": {"candidate_id": {"type": "string"}},
            "required": ["candidate_id"],
        },
    },
    {
        "name": "get_market_opportunity",
        "description": "Lấy market pulse, quadrant, tăng trưởng, kênh đề xuất và sweet spot giá của FastMoss.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "category": {"type": "string", "description": "Danh mục sản phẩm cần đánh giá."},
                "price_vnd": {"type": "number", "description": "Giá sản phẩm bằng VND để kiểm tra price sweet spot."},
            },
            "required": ["category"],
        },
    },
    {
        "name": "get_ai_video_patterns",
        "description": "Lấy hook và ROAS tốt nhất từ video AI FastMoss theo ngành hàng.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "category": {"type": "string", "description": "Danh mục hoặc từ khóa cần tìm mẫu video."},
                "limit": {"type": "integer", "minimum": 1, "maximum": 20, "default": 5},
            },
            "required": ["category"],
        },
    },
    {
        "name": "run_affiliate_job",
        "description": "Autopilot: tự chọn route nghiên cứu từ URL, từ khóa hoặc không có đầu vào.",
        "inputSchema": {"type": "object", "properties": {"target": {"type": "string"}, "limit": {"type": "integer", "minimum": 1, "maximum": 100, "default": 100}}},
    },
    {
        "name": "search_marketplace_products",
        "description": "Tìm trực tiếp sản phẩm trên Shopee, TikTok Shop hoặc cả hai.",
        "inputSchema": {"type": "object", "properties": {"platform": {"type": "string", "enum": ["shopee", "tiktok", "both"]}, "query": {"type": "string"}, "limit": {"type": "integer", "minimum": 1, "maximum": 100, "default": 100}}, "required": ["platform", "query"]},
    },
    {
        "name": "get_product_intelligence",
        "description": "Đọc PDP, SKU và review từ URL Shopee hoặc TikTok Shop.",
        "inputSchema": {"type": "object", "properties": {"url": {"type": "string"}}, "required": ["url"]},
    },
    {
        "name": "audit_marketplace_seller",
        "description": "Audit sức khỏe shop/merchant trên Shopee hoặc TikTok Shop.",
        "inputSchema": {"type": "object", "properties": {"platform": {"type": "string", "enum": ["shopee", "tiktok"]}, "shop": {"type": "string"}}, "required": ["platform", "shop"]},
    },
    {
        "name": "query_fastmoss_intelligence",
        "description": "Tra cứu tập dữ liệu FastMoss đã quan sát; không sinh dữ liệu mẫu.",
        "inputSchema": {"type": "object", "properties": {"dataset": {"type": "string", "enum": ["hotlist", "market_pulse", "ai_videos", "hashtag", "niche", "mcn", "category_trends", "marketing_strategy"]}, "query": {"type": "string"}, "category": {"type": "string"}, "refresh": {"type": "boolean", "default": False}, "limit": {"type": "integer", "minimum": 1, "maximum": 20, "default": 10}}, "required": ["dataset"]},
    },
    {
        "name": "validate_affiliate_candidate",
        "description": "Áp risk gate và strict WIN gate cho candidate có bằng chứng.",
        "inputSchema": {"type": "object", "properties": {"candidate": {"type": "object"}}, "required": ["candidate"]},
    },
    {
        "name": "generate_affiliate_video_brief",
        "description": "Tạo video brief sáu cảnh từ dữ liệu sản phẩm đã có provenance.",
        "inputSchema": {"type": "object", "properties": {"candidate": {"type": "object"}}, "required": ["candidate"]},
    },
]

LAST_CANDIDATES: list[dict] = []


def response(request_id, result=None, error=None):
    payload = {"jsonrpc": "2.0", "id": request_id}
    if error is not None:
        payload["error"] = {"code": -32000, "message": str(error)}
    else:
        payload["result"] = result
    print(json.dumps(payload, ensure_ascii=False), flush=True)


def handle(message: dict):
    global LAST_CANDIDATES
    method, params, request_id = message.get("method"), message.get("params") or {}, message.get("id")
    if method == "initialize":
        return response(request_id, {"protocolVersion": params.get("protocolVersion", "2024-11-05"), "capabilities": {"tools": {}}, "serverInfo": {"name": "affiliate-win-finder", "version": "0.2.0"}})
    if method == "tools/list":
        return response(request_id, {"tools": TOOLS})
    if method == "tools/call":
        try:
            if params.get("name") == "discover_winning_products":
                result = discover_winning_products(params.get("arguments", {}).get("query", ""), params.get("arguments", {}).get("limit", 100))
                LAST_CANDIDATES = result["candidates"]
            elif params.get("name") == "get_winning_product_details":
                result = get_winning_product_details(params.get("arguments", {}).get("candidate_id", ""), LAST_CANDIDATES)
            elif params.get("name") == "get_market_opportunity":
                arguments = params.get("arguments", {})
                result = get_market_opportunity(arguments.get("category", ""), arguments.get("price_vnd"))
            elif params.get("name") == "get_ai_video_patterns":
                arguments = params.get("arguments", {})
                result = {"patterns": get_ai_video_patterns(arguments.get("category", ""), arguments.get("limit", 5))}
            elif params.get("name") == "run_affiliate_job":
                arguments = params.get("arguments", {})
                result = run_affiliate_job(arguments.get("target"), limit=arguments.get("limit", 100))
            elif params.get("name") == "search_marketplace_products":
                arguments = params.get("arguments", {})
                result = search_marketplace_products(arguments.get("platform", ""), arguments.get("query", ""), arguments.get("limit", 100))
            elif params.get("name") == "get_product_intelligence":
                result = get_product_intelligence(params.get("arguments", {}).get("url", ""))
            elif params.get("name") == "audit_marketplace_seller":
                arguments = params.get("arguments", {})
                result = audit_marketplace_seller(arguments.get("platform", ""), arguments.get("shop", ""))
            elif params.get("name") == "query_fastmoss_intelligence":
                arguments = params.get("arguments", {})
                result = query_fastmoss_intelligence(**arguments)
            elif params.get("name") == "validate_affiliate_candidate":
                result = validate_affiliate_candidate(params.get("arguments", {}).get("candidate", {}))
            elif params.get("name") == "generate_affiliate_video_brief":
                result = generate_affiliate_video_brief(params.get("arguments", {}).get("candidate", {}))
            else:
                raise ValueError("Công cụ không tồn tại")
            return response(request_id, {"content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False, indent=2)}], "structuredContent": result})
        except Exception as exc:
            return response(request_id, error=exc)
    if request_id is not None:
        return response(request_id, error="Phương thức MCP không được hỗ trợ")


for line in sys.stdin:
    try:
        handle(json.loads(line))
    except json.JSONDecodeError as exc:
        print(json.dumps({"jsonrpc": "2.0", "error": {"code": -32700, "message": str(exc)}}), flush=True)
