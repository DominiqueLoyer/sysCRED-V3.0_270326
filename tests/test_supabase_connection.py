#!/usr/bin/env python3
"""
Test Supabase connectivity
"""
import os
import socket
from urllib.parse import urlparse

# Test 1: DNS resolution
print("=== Test 1: DNS Resolution ===")
hostname = "aws-0-us-east-1.pooler.supabase.co"
try:
    ip = socket.gethostbyname(hostname)
    print(f"✓ DNS OK: {hostname} -> {ip}")
except socket.gaierror as e:
    print(f"✗ DNS FAILED: {hostname} -> {e}")

hostname2 = "db.zmluirvqfkmfazqitqgi.supabase.co"
try:
    ip2 = socket.gethostbyname(hostname2)
    print(f"✓ DNS OK: {hostname2} -> {ip2}")
except socket.gaierror as e:
    print(f"✗ DNS FAILED: {hostname2} -> {e}")

# Test 2: Check env vars
print("\n=== Test 2: Environment Variables ===")
pooler_url = os.environ.get('SYSCRED_DATABASE_URL', 'NOT SET')
direct_url = os.environ.get('DATABASE_URL', 'NOT SET')

print(f"SYSCRED_DATABASE_URL (pooler): {'SET' if pooler_url != 'NOT SET' else 'NOT SET'}")
print(f"DATABASE_URL (direct): {'SET' if direct_url != 'NOT SET' else 'NOT SET'}")

# Parse and show hostnames
if pooler_url != 'NOT SET':
    result = urlparse(pooler_url)
    print(f"  → Pooler host: {result.hostname}:{result.port}")

if direct_url != 'NOT SET':
    result = urlparse(direct_url)
    print(f"  → Direct host: {result.hostname}:{result.port}")

# Test 3: Try direct psycopg2 connection
print("\n=== Test 3: Direct PostgreSQL Connection ===")
if direct_url != 'NOT SET':
    try:
        import psycopg2
        result = urlparse(direct_url)
        conn = psycopg2.connect(
            host=result.hostname,
            port=result.port,
            database=result.path[1:],
            user=result.username,
            password=result.password,
            connect_timeout=5
        )
        print("✓ Direct connection SUCCESS!")
        
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM rdf_triples")
        count = cursor.fetchone()[0]
        print(f"  → rdf_triples: {count} rows")
        
        cursor.execute("SELECT COUNT(*) FROM sources")
        count = cursor.fetchone()[0]
        print(f"  → sources: {count} rows")
        
        conn.close()
    except Exception as e:
        print(f"✗ Direct connection FAILED: {e}")

print("\n=== Test 4: Pooler PostgreSQL Connection ===")
if pooler_url != 'NOT SET':
    try:
        import psycopg2
        result = urlparse(pooler_url)
        conn = psycopg2.connect(
            host=result.hostname,
            port=result.port,
            database=result.path[1:],
            user=result.username,
            password=result.password,
            connect_timeout=5
        )
        print("✓ Pooler connection SUCCESS!")
        
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM rdf_triples")
        count = cursor.fetchone()[0]
        print(f"  → rdf_triples: {count} rows")
        
        cursor.execute("SELECT COUNT(*) FROM sources")
        count = cursor.fetchone()[0]
        print(f"  → sources: {count} rows")
        
        conn.close()
    except Exception as e:
        print(f"✗ Pooler connection FAILED: {e}")
