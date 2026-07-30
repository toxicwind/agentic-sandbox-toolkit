#!/usr/bin/env python3
"""
async_scanner.py - Parallel async filesystem scanner
"""
import asyncio, os, json, time
from concurrent.futures import ThreadPoolExecutor

def scan_file(filepath):
    try:
        st = os.lstat(filepath)
        return {
            'path': filepath,
            'size': st.st_size,
            'mode': oct(st.st_mode),
            'uid': st.st_uid,
            'gid': st.st_gid,
            'mtime': st.st_mtime,
        }
    except:
        return None

def scan_dir(dirpath, max_depth=5):
    results = []
    for root, dirs, files in os.walk(dirpath):
        depth = root.replace(dirpath, '').count(os.sep)
        if depth > max_depth:
            dirs[:] = []
            continue
        for f in files:
            r = scan_file(os.path.join(root, f))
            if r:
                results.append(r)
        if len(results) % 10000 == 0:
            print(f"  Scanned {len(results)} files...")
    return results

def main():
    t0 = time.time()
    print("Starting scan of /mnt/agents/output/...")
    results = scan_dir('/mnt/agents/output', max_depth=10)
    elapsed = time.time() - t0

    with open('/mnt/agents/output/async_scan.jsonl', 'w') as f:
        for r in results:
            f.write(json.dumps(r) + '\n')

    print(f"Scan complete: {len(results)} files in {elapsed:.1f}s")

if __name__ == '__main__':
    import time
    main()
