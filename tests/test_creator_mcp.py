import pytest
from afflite.mcp_server import TOOLS, handle_tool_call


def test_tikaff_tools_registered_in_tools_list():
    """Verify all 8 TikTok Creator & Storyboard tools are registered in MCP TOOLS list."""
    tool_names = [t["name"] for t in TOOLS]
    expected_tools = [
        "tikaff_status",
        "tikaff_doctor",
        "tikaff_rankings_list",
        "tikaff_creator_search",
        "tikaff_creator_get",
        "tikaff_creator_videos",
        "tikaff_rankings_export",
        "generate_creator_storyboard",
    ]
    for expected in expected_tools:
        assert expected in tool_names, f"Expected tool '{expected}' not found in TOOLS."

    # Validate specific schema properties
    tool_map = {t["name"]: t for t in TOOLS}

    # tikaff_rankings_list schema check
    rankings_schema = tool_map["tikaff_rankings_list"]["inputSchema"]["properties"]
    assert "ranking_type" in rankings_schema
    assert "industry" in rankings_schema
    assert "period" in rankings_schema
    assert "limit" in rankings_schema
    assert "report_only" in rankings_schema

    # tikaff_creator_search schema check
    search_schema = tool_map["tikaff_creator_search"]["inputSchema"]
    assert "query" in search_schema["required"]
    assert "query" in search_schema["properties"]
    assert "industry" in search_schema["properties"]

    # tikaff_creator_get schema check
    get_schema = tool_map["tikaff_creator_get"]["inputSchema"]
    assert "cid" in get_schema["required"]
    assert "cid" in get_schema["properties"]

    # tikaff_creator_videos schema check
    videos_schema = tool_map["tikaff_creator_videos"]["inputSchema"]
    assert "cid" in videos_schema["required"]
    assert "cid" in videos_schema["properties"]

    # tikaff_rankings_export schema check
    export_schema = tool_map["tikaff_rankings_export"]["inputSchema"]["properties"]
    assert "ranking_type" in export_schema
    assert "industry" in export_schema

    # generate_creator_storyboard schema check
    sb_schema = tool_map["generate_creator_storyboard"]["inputSchema"]
    assert "cid" in sb_schema["required"]
    assert "cid" in sb_schema["properties"]
    assert "product_name" in sb_schema["properties"]


def test_tikaff_status_mcp_call():
    """Test MCP tool call 'tikaff_status'."""
    res = handle_tool_call("tikaff_status", {})
    assert isinstance(res, dict)
    assert "status" in res
    assert "database_status" in res
    assert "total_creators_indexed" in res
    assert res["total_creators_indexed"] >= 14


def test_tikaff_doctor_mcp_call():
    """Test MCP tool call 'tikaff_doctor'."""
    res = handle_tool_call("tikaff_doctor", {})
    assert isinstance(res, dict)
    assert "status" in res
    assert "database_status" in res
    assert res["database_status"] == "CONNECTED"


def test_tikaff_rankings_list_mcp_call():
    """Test MCP tool call 'tikaff_rankings_list' with filters."""
    res = handle_tool_call("tikaff_rankings_list", {
        "ranking_type": "best-selling",
        "industry": "beauty",
        "period": "day",
        "limit": 5,
        "report_only": True,
    })
    assert isinstance(res, dict)
    assert res.get("status") == "SUCCESS"
    assert res.get("rank_type") == "best-selling"
    assert res.get("industry") == "beauty"
    assert "rankings" in res
    assert len(res["rankings"]) > 0
    first = res["rankings"][0]
    assert "creator_cid" in first
    assert "sales_gmv_vnd" in first


def test_tikaff_creator_search_mcp_call():
    """Test MCP tool call 'tikaff_creator_search'."""
    res = handle_tool_call("tikaff_creator_search", {
        "query": "mỹ phẩm",
        "industry": "beauty",
        "limit": 5,
        "report_only": True,
    })
    assert isinstance(res, dict)
    assert res.get("status") == "SUCCESS"
    assert res.get("query") == "mỹ phẩm"
    assert "creators" in res
    assert len(res["creators"]) > 0
    assert any("beautyqueen.vn" in c.get("handle", "") or "Trang" in c.get("nickname", "") for c in res["creators"])


def test_tikaff_creator_get_mcp_call():
    """Test MCP tool call 'tikaff_creator_get' with CID, handle, and not found."""
    # 1. By CID
    res_cid = handle_tool_call("tikaff_creator_get", {
        "cid": "cid_vn_cr_001",
        "report_only": True,
    })
    assert isinstance(res_cid, dict)
    assert res_cid.get("status") == "SUCCESS"
    assert res_cid.get("cid") == "cid_vn_cr_001"
    assert res_cid["profile"]["handle"] == "beautyqueen.vn"
    assert res_cid["metrics"]["sales_tier"] == "Diamond"
    assert len(res_cid["top_videos"]) > 0

    # 2. By @handle
    res_handle = handle_tool_call("tikaff_creator_get", {
        "cid": "@techzone_vietnam",
        "report_only": True,
    })
    assert res_handle.get("status") == "SUCCESS"
    assert res_handle["profile"]["handle"] == "techzone_vietnam"

    # 3. Not Found
    res_nf = handle_tool_call("tikaff_creator_get", {
        "cid": "non_existent_creator_cid_12345",
        "report_only": True,
    })
    assert res_nf.get("status") == "NOT_FOUND"


def test_tikaff_creator_videos_mcp_call():
    """Test MCP tool call 'tikaff_creator_videos'."""
    res = handle_tool_call("tikaff_creator_videos", {
        "cid": "cid_vn_cr_001",
        "limit": 3,
        "report_only": True,
    })
    assert isinstance(res, dict)
    assert res.get("status") == "SUCCESS"
    assert res.get("cid") == "cid_vn_cr_001"
    assert "videos" in res
    assert len(res["videos"]) > 0
    v = res["videos"][0]
    assert "video_id" in v
    assert "ai_hook_pattern" in v
    assert "estimated_sales_vnd" in v


def test_tikaff_rankings_export_mcp_call():
    """Test MCP tool call 'tikaff_rankings_export'."""
    res = handle_tool_call("tikaff_rankings_export", {
        "ranking_type": "best-selling",
        "industry": "fashion",
        "period": "day",
        "limit": 5,
    })
    assert isinstance(res, dict)
    assert res.get("status") == "SUCCESS"
    assert res.get("export_format") == "json"
    assert "rankings" in res
    assert res.get("total_exported", 0) > 0


def test_generate_creator_storyboard_mcp_call():
    """Test MCP tool call 'generate_creator_storyboard'."""
    res = handle_tool_call("generate_creator_storyboard", {
        "cid": "cid_vn_cr_001",
        "product_name": "Serum Centella B5 Phục Hồi",
    })
    assert isinstance(res, dict)
    assert res.get("status") == "SUCCESS"
    assert res.get("creator_handle") == "beautyqueen.vn"
    assert res.get("product_name") == "Serum Centella B5 Phục Hồi"
    assert res.get("total_duration") == "45s"
    assert len(res["scenes"]) == 6
    assert "Creator AI Hook" in res["scenes"][0]["shot_type"] or "Hook" in res["scenes"][0]["shot_type"]
