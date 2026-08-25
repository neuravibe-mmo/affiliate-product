#!/usr/bin/env python3
"""FastMoss product benchmark adapter with no fabricated fallback data."""

from __future__ import annotations

import re
from datetime import datetime, timezone


def parse_fastmoss_id(input_str: str) -> str | None:
    match = re.search(r"detail/(\d+)", input_str or "")
    if match:
        return match.group(1)
    return input_str if (input_str or "").isdigit() else None


def extract_fastmoss_intelligence(url_or_id: str) -> dict:
    """Return diagnostics until a live FastMoss observation is available."""
    product_id = parse_fastmoss_id(url_or_id)
    return {
        "status": "partial_failure",
        "product_id": product_id,
        "records": [],
        "errors": ["Chưa có dữ liệu FastMoss quan sát trực tiếp cho sản phẩm này."],
        "warnings": ["Không dùng fallback/seed data cho benchmark, SKU, ROAS hoặc hook."],
        "provenance": {
            "source_url": url_or_id or "",
            "observed_at": datetime.now(timezone.utc).isoformat(),
            "period": "",
            "observation_status": "unknown",
        },
    }
