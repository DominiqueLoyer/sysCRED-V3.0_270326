#!/usr/bin/env python3
"""
Test Supabase REST API
"""
import requests

import os
from dotenv import load_dotenv
load_dotenv()

SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")


headers = {
    'apikey': SUPABASE_KEY,
    'Authorization': f'Bearer {SUPABASE_KEY}',
    'Content-Type': 'application/json'
}

print("=== analysis_results (last 5) ===")
response = requests.get(
    f"{SUPABASE_URL}/rest/v1/analysis_results?select=*&order=id.desc&limit=5",
    headers=headers
)
if response.status_code == 200:
    data = response.json()
    for row in data:
        print(f"  ID {row['id']}: {row.get('url', 'N/A')[:50]}... Score: {row.get('credibility_score', 'N/A')}")

print("\n=== rdf_triples (sample) ===")
response = requests.get(
    f"{SUPABASE_URL}/rest/v1/rdf_triples?select=*&limit=5",
    headers=headers
)
if response.status_code == 200:
    data = response.json()
    print(f"  Total rows returned: {len(data)}")
    if data:
        print(f"  Sample: {data[0]}")

print("\n=== sources ===")
response = requests.get(
    f"{SUPABASE_URL}/rest/v1/sources?select=*",
    headers=headers
)
if response.status_code == 200:
    data = response.json()
    print(f"  Total: {len(data)} rows")
