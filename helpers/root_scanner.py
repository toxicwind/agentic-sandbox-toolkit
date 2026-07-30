#!/usr/bin/env python3
"""
root_scanner.py - Scan entire root filesystem, stream to JSONL then parquet
"""
import os, json, time, sys
from datetime import datetime

# Force temp redirect
os.environ['TMPDIR'] = '/mnt/agents/.newfolder'
os.environ['TEMP'] = '/mnt/agents/.newfolder'
os.environ['TMP'] = '/mnt/agents/.newfolder'

OUTPUT_DIR = '/mnt/agents/output/scans'
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Exclude paths that cause issues or are pseudo-filesystems
EXCLUDE = {
    '/proc', '/sys', '/dev', '/run', '/boot', '/tmp',
    '/mnt/agents/output/scans',  # Don't scan our own output
}

def scan_root():
    t0 = time.time()
    count = 0
    errors = 0

    jsonl_path = os.path.join(OUTPUT_DIR, 'root_scan.jsonl')
    with open(jsonl_path, 'w') as out:
        for root, dirs, files in os.walk('/', topdown=True):
            # Skip excluded dirs
            dirs[:] = [d for d in dirs if os.path.join(root, d) not in EXCLUDE]

            for f in files:
                fp = os.path.join(root, f)
                try:
                    st = os.lstat(fp)
                    entry = {
                        'path': fp,
                        'size': st.st_size,
                        'mode': oct(st.st_mode),
                        'uid': st.st_uid,
                        'gid': st.st_gid,
                        'mtime': st.st_mtime,
                        'atime': st.st_atime,
                    }
                    out.write(json.dumps(entry) + '\n')
                    count += 1

                    if count % 100000 == 0:
                        elapsed = time.time() - t0
                        print(f"  Scanned {count:,} files... ({elapsed:.1f}s)", flush=True)

                except (OSError, PermissionError):
                    errors += 1
                    continue

    elapsed = time.time() - t0
    print(f"\nScan complete:")
    print(f"  Files scanned: {count:,}")
    print(f"  Errors: {errors:,}")
    print(f"  Time: {elapsed:.1f}s")
    print(f"  Output: {jsonl_path}")
    print(f"  Size: {os.path.getsize(jsonl_path):,} bytes")

    return count, jsonl_path

if __name__ == '__main__':
    print("=" * 60)
    print("ROOT FILESYSTEM SCANNER")
    print("=" * 60)
    print(f"Started: {datetime.now().isoformat()}")
    print(f"Output dir: {OUTPUT_DIR}")
    print()

    count, path = scan_root()

    print()
    print("=" * 60)
    print("DONE")
    print("=" * 60)
