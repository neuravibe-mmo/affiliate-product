#!/usr/bin/env python3
"""Minimal stdio MCP server for affiliate-win-finder."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from winning_finder import (
    discover_winning_products,
    get_ai_video_patterns,
    get_market_opportunity,
    get_winning_product_details,
)


TOOLS = [
    {
        "name": "discover_winning_products",
        "description": "Quét mới FastMoss, TikTok Shop và Shopee VN để trả Top 10 sản phẩm affiliate WIN có đủ ba nguồn.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Từ khóa hoặc ngách sản phẩm cần nghiên cứu."},
                "limit": {"type": "integer", "minimum": 1, "maximum": 10, "default": 10},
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
                result = discover_winning_products(params.get("arguments", {}).get("query", ""), params.get("arguments", {}).get("limit", 10))
                LAST_CANDIDATES = result["candidates"]
            elif params.get("name") == "get_winning_product_details":
                result = get_winning_product_details(params.get("arguments", {}).get("candidate_id", ""), LAST_CANDIDATES)
            elif params.get("name") == "get_market_opportunity":
                arguments = params.get("arguments", {})
                result = get_market_opportunity(arguments.get("category", ""), arguments.get("price_vnd"))
            elif params.get("name") == "get_ai_video_patterns":
                arguments = params.get("arguments", {})
                result = {"patterns": get_ai_video_patterns(arguments.get("category", ""), arguments.get("limit", 5))}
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
