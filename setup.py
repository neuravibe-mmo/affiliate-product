#!/usr/bin/env python3
"""
AffLite setup.py fallback
"""
from setuptools import setup, find_packages

setup(
    name="affiliate-marketplace-connector",
    version="0.2.0",
    description="Affiliate Marketplace Connector & Master Orchestrator — E-Commerce Intelligence MCP Server for Shopee & TikTok Shop",
    author="tody-agent",
    author_email="tracuuphat@gmail.com",
    url="https://github.com/tody-agent/affiliate-marketplace-connector",
    packages=find_packages(include=["afflite*", "shopee_research*", "tiktok_research*", "scripts*"]),
    entry_points={
        "console_scripts": [
            "affiliate = afflite.cli:main",
            "afflite = afflite.cli:main",
            "affiliate-marketplace-mcp = afflite.mcp_server:main",
            "shopee-cli = shopee_cli:main",
            "shopee-research = shopee_research.cli:main",
            "tiktok-research = tiktok_research.cli:main",
        ],
    },
    python_requires=">=3.9",
)
