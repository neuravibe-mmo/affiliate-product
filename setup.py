#!/usr/bin/env python3
"""
AffLite setup.py fallback
"""
from setuptools import setup, find_packages

setup(
    name="afflite",
    version="0.1.0",
    description="AffLite Master Connector — Multi-Platform Affiliate E-Commerce Intelligence Orchestrator for Shopee & TikTok Shop",
    author="tody-agent",
    author_email="tracuuphat@gmail.com",
    url="https://github.com/tody-agent/afflite",
    packages=find_packages(include=["afflite*", "shopee_research*", "tiktok_research*", "scripts*"]),
    entry_points={
        "console_scripts": [
            "afflite = afflite.cli:main",
            "shopee-cli = shopee_cli:main",
            "shopee-research = shopee_research.cli:main",
            "tiktok-research = tiktok_research.cli:main",
        ],
    },
    python_requires=">=3.9",
)
