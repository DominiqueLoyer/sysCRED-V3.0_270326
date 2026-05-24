# -*- coding: utf-8 -*-
"""
SysCRED - PhD Validation Script
================================
Verifies that the IR Engine can handle the full 243k documents corpus.
(c) Dominique S. Loyer - PhD Thesis Prototype
"""

import os
import sys
import time
import json
import psutil
from pathlib import Path

# Add syscred package to path
sys.path.insert(0, str(Path(__file__).parent))

# Import directly from file to bypass __init__.py and its heavy imports
import importlib.util

def import_file(module_name, file_path):
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

# Load trec_retriever directly
trec_retriever_mod = import_file("trec_retriever", "syscred/trec_retriever.py")
TRECRetriever = trec_retriever_mod.TRECRetriever

def get_memory_usage():
    """Get current process memory usage in MB."""
    process = psutil.Process(os.getpid())
    return process.memory_info().rss / (1024 * 1024)

def run_phd_validation():
    print("=" * 60)
    print("SysCRED - PhD Validation: Full TREC Corpus (243k docs)")
    print("=" * 60)
    
    # Check corpus path
    corpus_path = Path("syscred/datasets/trec/trec_corpus.jsonl")
    if not corpus_path.exists():
        # Try alternate path
        corpus_path = Path("trec_corpus.jsonl")
        if not corpus_path.exists():
            print(f"❌ Error: Corpus file not found at {corpus_path.absolute()}")
            return
            
    print(f"📁 Corpus: {corpus_path.absolute()}")
    print(f"📦 File size: {os.path.getsize(corpus_path) / (1024 * 1024):.2f} MB")
    
    # 1. Loading and Indexing
    print("\n[1/3] Loading and indexing 243,000 documents...")
    start_time = time.time()
    mem_start = get_memory_usage()
    
    try:
        # Initialize retriever (which loads the corpus)
        # Note: If memory becomes an issue, we may need to switch to a disk-based index like Pyserini/Lucene
        retriever = TRECRetriever(corpus_path=str(corpus_path))
        
        load_time = time.time() - start_time
        mem_end = get_memory_usage()
        
        print(f"✅ Loaded in {load_time:.2f} seconds")
        print(f"📊 Memory used: {mem_end - mem_start:.2f} MB (Total: {mem_end:.2f} MB)")
        
        # 2. Search Performance Test
        queries = [
            "climate change and global warming",
            "japanese auto industry exports",
            "leveraged buyouts corporate impact",
            "satellite launches for commercial use"
        ]
        
        print("\n[2/3] Testing search performance (BM25)...")
        for query in queries:
            s_start = time.time()
            results = retriever.search(query, k=5, model="bm25")
            s_time = (time.time() - s_start) * 1000
            
            print(f"   🔍 Query: '{query}'")
            print(f"      - {len(results)} results in {s_time:.2f} ms")
            if results:
                print(f"      - Top hit: {results[0].doc_id} (Score: {results[0].score:.4f})")
        
        # 3. Model Consistency
        print("\n[3/3] Checking model consistency (BM25 vs TF-IDF)...")
        q = "medical research funding"
        r_bm25 = retriever.search(q, k=1, model="bm25")
        r_tfidf = retriever.search(q, k=1, model="tfidf")
        
        print(f"   - BM25 Top ID: {r_bm25[0].doc_id if r_bm25 else 'None'}")
        print(f"   - TF-IDF Top ID: {r_tfidf[0].doc_id if r_tfidf else 'None'}")
        
    except Exception as e:
        print(f"❌ Error during validation: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "=" * 60)
    print("PHD VALIDATION COMPLETE")
    print("=" * 60)

if __name__ == "__main__":
    run_phd_validation()
