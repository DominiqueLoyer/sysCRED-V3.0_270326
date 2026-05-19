# -*- coding: utf-8 -*-
"""
SysCRED Data Module
===================
Provides access to embedded demo data (corpus, qrels).
"""

import json
from pathlib import Path

_DATA_DIR = Path(__file__).parent


def load_demo_corpus() -> dict:
    """Load the demo TREC corpus (AP88-90 style, 15 documents)."""
    with open(_DATA_DIR / "demo_corpus.json", "r", encoding="utf-8") as f:
        return json.load(f)


def load_demo_qrels() -> dict:
    """Load the demo relevance judgments (topic -> list of relevant doc IDs)."""
    with open(_DATA_DIR / "demo_qrels.json", "r", encoding="utf-8") as f:
        raw = json.load(f)
    # Convert lists to sets for efficient lookups
    return {topic: set(doc_ids) for topic, doc_ids in raw.items()}
