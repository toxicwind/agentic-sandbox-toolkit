#!/usr/bin/env python3
"""
bench-master-v2.py - Autonomous benchmark with parquet logging
Iteratively tests routes, saves results, recommends fastest config.
"""
import json, time, os, sys, subprocess
import urllib.request
from pathlib import Path

# Try to import pandas for parquet, auto-install if missing
try:
    import pandas as pd
except ImportError:
    subprocess.run([sys.executable, '-m', 'pip', 'install', 'pandas', 'pyarrow', '-q'],
                   capture_output=True, timeout=60)
    import pandas as pd

LOG_DIR = Path('/mnt/agents/output/logs')
LOG_DIR.mkdir(exist_ok=True)

class BenchMasterV2:
    def __init__(self):
        self.results = []
        self.session_id = f"bench_{int(time.time())}"
        self.log_file = LOG_DIR / f"{self.session_id}.parquet"
        self.csv_file = LOG_DIR / f"{self.session_id}.csv"

    def test_route(self, name, url, method='GET', payload=None, headers=None, timeout=10):
        """Test a single route and log result"""
        t0 = time.time()
        try:
            if method == 'GET':
                req = urllib.request.Request(url, headers=headers or {})
                with urllib.request.urlopen(req, timeout=timeout) as resp:
                    data = resp.read()
                    http_code = resp.getcode()
                    size = len(data)
            else:
                req = urllib.request.Request(
                    url, data=json.dumps(payload).encode() if payload else None,
                    headers={**(headers or {}), 'Content-Type': 'application/json'},
                    method=method
                )
                with urllib.request.urlopen(req, timeout=timeout) as resp:
                    data = resp.read()
                    http_code = resp.getcode()
                    size = len(data)

            elapsed = (time.time() - t0) * 1000
            success = 200 <= http_code < 300
            error = None
        except Exception as e:
            elapsed = (time.time() - t0) * 1000
            success = False
            http_code = 0
            size = 0
            error = str(e)[:200]

        result = {
            'timestamp': time.time(),
            'session_id': self.session_id,
            'route_name': name,
            'url': url[:200],
            'method': method,
            'latency_ms': round(elapsed, 2),
            'http_code': http_code,
            'size_bytes': size,
            'success': success,
            'error': error,
        }
        self.results.append(result)
        return result

    def benchmark_all(self, routes):
        """Benchmark all routes and save"""
        print(f"=== Benchmark Session: {self.session_id} ===\n")
        print(f"{'Route':<25} {'Latency':<10} {'Status':<8} {'Size':<10}")
        print("="*60)

        for name, url, method, payload, headers in routes:
            r = self.test_route(name, url, method, payload, headers)
            status = "OK" if r['success'] else f"FAIL({r['http_code']})"
            print(f"{name:<25} {r['latency_ms']:>8.1f}ms {status:<8} {r['size_bytes']:>8,}B")

        self.save()
        self.recommend()

    def save(self):
        """Save results to parquet and CSV"""
        if not self.results:
            return

        df = pd.DataFrame(self.results)
        df.to_parquet(self.log_file, index=False)
        df.to_csv(self.csv_file, index=False)

        print(f"\nSaved: {self.log_file}")
        print(f"Saved: {self.csv_file}")

    def recommend(self):
        """Recommend fastest successful route"""
        successful = [r for r in self.results if r['success']]
        if not successful:
            print("\nNo successful routes found!")
            return

        fastest = min(successful, key=lambda x: x['latency_ms'])
        print(f"\n=== RECOMMENDATION ===")
        print(f"Fastest route: {fastest['route_name']}")
        print(f"  URL: {fastest['url']}")
        print(f"  Latency: {fastest['latency_ms']}ms")
        print(f"  Success rate: {len(successful)}/{len(self.results)}")

# Default routes to benchmark
DEFAULT_ROUTES = [
    # GitHub API routes
    ('github_api_direct', 'https://api.github.com/repos/exa-labs/exa-py', 'GET', None, {'User-Agent': 'BenchMaster/2.0'}),
    ('github_raw_direct', 'https://raw.githubusercontent.com/exa-labs/exa-py/master/README.md', 'GET', None, {}),

    # jsDelivr CDN
    ('jsdelivr_raw', 'https://cdn.jsdelivr.net/gh/exa-labs/exa-py@master/README.md', 'GET', None, {}),
    ('jsdelivr_gcore', 'https://gcore.jsdelivr.net/gh/exa-labs/exa-py@master/README.md', 'GET', None, {}),

    # Exa API
    ('exa_search', 'https://api.exa.ai/search', 'POST',
     {'query': 'test', 'numResults': 1},
     {'x-api-key': '3acfc1d8-dd01-41c6-88be-a494e5ad363e'}),

    # Other CDNs
    ('ghproxy_net', 'https://ghproxy.net/https://raw.githubusercontent.com/exa-labs/exa-py/master/README.md', 'GET', None, {}),
    ('github_moeyy', 'https://github.moeyy.xyz/https://raw.githubusercontent.com/exa-labs/exa-py/master/README.md', 'GET', None, {}),
]

if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument('--routes-file', help='JSON file with custom routes')
    p.add_argument('--iterations', type=int, default=1)
    args = p.parse_args()

    routes = DEFAULT_ROUTES
    if args.routes_file and os.path.exists(args.routes_file):
        with open(args.routes_file) as f:
            routes = json.load(f)

    bench = BenchMasterV2()
    for i in range(args.iterations):
        if i > 0:
            print(f"\n--- Iteration {i+1} ---")
        bench.benchmark_all(routes)
