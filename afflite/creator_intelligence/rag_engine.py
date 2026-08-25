#!/usr/bin/env python3
"""
RAG Semantic & Keyword Retrieval Engine for Creator Intelligence
Provides structured retrieval across Hooks, Objection Handlers, Spatial Lighting, Pacing, and Yellow Cart CRO.
"""
import os
import json
import re
from typing import Dict, List, Any, Optional

DEFAULT_RAG_DIR = "/Volumes/Agency/Products/knowledge_base/rag_corpus"


class CreatorIntelligenceRAGEngine:
    def __init__(self, rag_dir: str = DEFAULT_RAG_DIR):
        self.rag_dir = rag_dir
        self.hooks = self._load_json("01_HOOK_ARCHETYPES_RAG.json")
        self.objections = self._load_json("02_OBJECTION_HANDLING_RAG.json")
        self.yellow_cart = self._load_json("05_YELLOW_CART_CONVERSIONS_RAG.json")

    def _load_json(self, filename: str) -> List[Dict[str, Any]]:
        path = os.path.join(self.rag_dir, filename)
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        return []

    def query(
        self,
        query_text: str,
        niche: Optional[str] = None,
        price_tier: Optional[str] = None,
        sensory_trigger: Optional[str] = None,
        top_k: int = 5
    ) -> Dict[str, Any]:
        """
        Executes multi-facet hybrid retrieval over RAG knowledge chunks.
        """
        q_tokens = set(re.findall(r"\w+", query_text.lower())) if query_text else set()

        scored_hooks = []
        for h in self.hooks:
            # Filter checks
            if niche and niche.lower() not in h.get("niche", "").lower():
                continue
            if price_tier and price_tier.lower() != h.get("price_tier", "").lower():
                continue
            if sensory_trigger and sensory_trigger.lower() not in h.get("sensory_trigger", "").lower():
                continue

            # Compute match score
            text_corpus = f"{h.get('target_product', '')} {h.get('hook_dialogue_vi', '')} {h.get('text_overlay', '')} {h.get('hook_archetype', '')}".lower()
            corpus_tokens = set(re.findall(r"\w+", text_corpus))
            
            overlap = len(q_tokens.intersection(corpus_tokens))
            score = (overlap * 2.0) + (h.get("win_weight", 5.0) * 0.5)
            
            scored_hooks.append((score, h))

        scored_hooks.sort(key=lambda x: x[0], reverse=True)
        top_hooks = [item[1] for item in scored_hooks[:top_k]]

        # Search objections
        matched_objections = []
        for obj in self.objections:
            obj_corpus = f"{obj.get('barrier_category', '')} {obj.get('consumer_fear', '')} {obj.get('rebuttal_script_vi', '')}".lower()
            if any(t in obj_corpus for t in q_tokens) or not q_tokens:
                matched_objections.append(obj)

        return {
            "query": query_text,
            "filters": {
                "niche": niche,
                "price_tier": price_tier,
                "sensory_trigger": sensory_trigger
            },
            "total_matched_hooks": len(top_hooks),
            "top_hooks": top_hooks,
            "total_matched_objections": len(matched_objections),
            "objections_handling": matched_objections[:top_k],
            "yellow_cart_playbook": self.yellow_cart[:2]
        }


def search_creator_rag(
    query_text: str,
    niche: Optional[str] = None,
    price_tier: Optional[str] = None,
    rag_dir: str = DEFAULT_RAG_DIR
) -> Dict[str, Any]:
    engine = CreatorIntelligenceRAGEngine(rag_dir)
    return engine.query(query_text, niche=niche, price_tier=price_tier)


if __name__ == "__main__":
    import sys
    engine = CreatorIntelligenceRAGEngine()
    q = "bánh tráng sốt bơ" if len(sys.argv) < 2 else sys.argv[1]
    res = engine.query(q)
    print(json.dumps(res, indent=2, ensure_ascii=False))
