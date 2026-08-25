#!/usr/bin/env python3
"""Small CLI wrapper for the verified KOC → VideoFactory evidence gate."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT_ROOT))

from afflite.creator_intelligence.videofactory_skill import (  # noqa: E402
    EvidenceGateError,
    build_videofactory_bundle,
    list_qualified_patterns,
    summarize_research_queue,
)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("research-summary", "list-patterns", "build"))
    parser.add_argument("--queue")
    parser.add_argument("--brief")
    parser.add_argument("--niche")
    parser.add_argument("--db", default="data/verified_creator_intelligence.db")
    parser.add_argument("--output")
    args = parser.parse_args()

    try:
        db_path = PROJECT_ROOT / args.db
        if args.action == "research-summary":
            if not args.queue:
                raise EvidenceGateError("research-summary yêu cầu --queue")
            result = summarize_research_queue(args.queue, PROJECT_ROOT, args.output)
        elif args.action == "list-patterns":
            result = {"qualified_patterns": list_qualified_patterns(db_path, args.niche)}
        else:
            if not args.brief:
                raise EvidenceGateError("build yêu cầu --brief")
            result = build_videofactory_bundle(
                args.brief,
                PROJECT_ROOT,
                db_path,
                args.output or "videofactory_projects/verified_generated",
            )
    except EvidenceGateError as exc:
        print(json.dumps({"status": "BLOCKED_EVIDENCE", "error": str(exc)}, ensure_ascii=False))
        return 2

    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
