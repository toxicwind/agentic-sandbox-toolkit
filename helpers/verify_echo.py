#!/usr/bin/env python3
"""
verify_echo.py - Shows ALL hook status and environment info
NO TRUNCATION - full output
"""
import sys, os, json

print("=" * 70)
print("🔧 KIMI AGENTIC SANDBOX - FULL VERIFY ECHO")
print("=" * 70)
print()

print("📦 ENVIRONMENT:")
print(f"   Python: {sys.version}")
print(f"   Platform: {sys.platform}")
print(f"   User: {os.environ.get('USER', 'unknown')}")
print(f"   UID: {os.getuid()}")
print(f"   PID: {os.getpid()}")
print()

print("🔄 TEMP REDIRECT:")
tmp = os.environ.get('TMPDIR', '/tmp')
print(f"   TMPDIR: {tmp}")
print(f"   Exists: {os.path.exists(tmp)}")
print(f"   Writable: {os.access(tmp, os.W_OK)}")
print()

print("📁 OUTPUT DIR:")
out = '/mnt/agents/output'
print(f"   Path: {out}")
print(f"   Exists: {os.path.exists(out)}")
print(f"   Writable: {os.access(out, os.W_OK)}")
if os.path.exists(out):
    items = os.listdir(out)
    print(f"   Items: {len(items)}")
    for item in items:
        item_path = os.path.join(out, item)
        if os.path.isfile(item_path):
            sz = os.path.getsize(item_path)
            print(f"      FILE: {item} ({sz} bytes)")
        else:
            file_count = sum(1 for _, _, f in os.walk(item_path) for _ in f)
            print(f"      DIR:  {item}/ ({file_count} files)")
print()

print("🪝 HOOKS:")
try:
    from IPython import get_ipython
    ip = get_ipython()
    if ip:
        print(f"   IPython: ACTIVE")
        print(f"   Profile: {ip.profile_dir.location if ip.profile_dir else 'default'}")
        if hasattr(ip.run_cell, '__wrapped__'):
            print(f"   Auto-hook: INSTALLED ✅")
            print(f"   Syntax fixer: ACTIVE")
            print(f"   Module auto-install: ACTIVE")
        else:
            print(f"   Auto-hook: NOT INSTALLED ⚠️")
    else:
        print(f"   IPython: NOT AVAILABLE (subprocess mode)")
except Exception as e:
    print(f"   IPython check error: {e}")

print()
print("🔍 HELPERS AVAILABLE:")
helpers_dir = '/mnt/agents/output/helpers'
if os.path.exists(helpers_dir):
    for f in os.listdir(helpers_dir):
        fp = os.path.join(helpers_dir, f)
        sz = os.path.getsize(fp)
        print(f"   {f} ({sz} bytes)")

print()
print("=" * 70)
print("✅ VERIFY COMPLETE")
print("=" * 70)
