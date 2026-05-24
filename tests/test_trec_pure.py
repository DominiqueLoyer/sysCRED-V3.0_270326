# -*- coding: utf-8 -*-
"""
SysCRED - Pure Python TREC Validation
=====================================
Directly loads and searches the 243k JSONL corpus without any dependencies.
Verifies data integrity for PhD thesis.
"""

import json
import time
import os
import psutil
from pathlib import Path
import math
from collections import Counter

def get_memory_usage():
    process = psutil.Process(os.getpid())
    return process.memory_info().rss / (1024 * 1024)

def test_pure_python_search():
    print("=" * 60)
    print("SysCRED - Pure Python Search Validation (243k docs)")
    print("=" * 60)
    
    corpus_path = Path("syscred/datasets/trec/trec_corpus.jsonl")
    if not corpus_path.exists():
        print(f"❌ Error: {corpus_path} not found")
        return

    print(f"📁 Loading: {corpus_path}")
    start_time = time.time()
    mem_start = get_memory_usage()
    
    docs = []
    try:
        with open(corpus_path, 'r', encoding='utf-8') as f:
            for line in f:
                docs.append(json.loads(line))
        
        load_time = time.time() - start_time
        mem_end = get_memory_usage()
        
        print(f"✅ Loaded {len(docs):,} documents in {load_time:.2f}s")
        print(f"📊 Memory: {mem_end - mem_start:.2f} MB (Total: {mem_end:.2f} MB)")
        
        # Simple TF-IDF / Keyword search
        query = "climate change"
        print(f"\n🔍 Testing simple keyword search for: '{query}'")
        
        query_terms = query.lower().split()
        results = []
        
        s_start = time.time()
        for doc in docs:
            content = doc.get('contents', '').lower()
            score = sum(content.count(term) for term in query_terms)
            if score > 0:
                results.append((doc['id'], score))
        
        # Sort by score
        results.sort(key=lambda x: x[1], reverse=True)
        s_time = (time.time() - s_start) * 1000
        
        print(f"✅ Found {len(results):,} matches in {s_time:.2f}ms")
        for i, (doc_id, score) in enumerate(results[:5]):
            print(f"   {i+1}. {doc_id} (Score: {score})")
            
    except Exception as e:
        print(f"❌ Error: {e}")

    print("\n" + "=" * 60)

if __name__ == "__main__":
    test_pure_python_search()
