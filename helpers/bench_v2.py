#!/usr/bin/env python3
"""
bench_v2.py - Autonomous route finder with full parquet logging
Never truncates. Never dev/nulls. Never || true.
"""
import json, time, sys, os, subprocess, re
import urllib.request

LOG_DIR = os.environ.get('BENCH_LOG_DIR', '/mnt/agents/output/bench_logs')
os.makedirs(LOG_DIR, exist_ok=True)

class RouteBenchmark:
    def __init__(self):
        self.results = []
        self.session_id = f"{int(time.time())}"
        self.log_file = f"{LOG_DIR}/bench_{self.session_id}.jsonl"

    def _log(self, data):
        with open(self.log_file, 'a') as f:
            f.write(json.dumps(data) + '\n')

    def test_route(self, name, url, timeout=10):
        """Test a single route with full logging"""
        t0 = time.time()
        dest = f"{LOG_DIR}/resp_{name}_{self.session_id}.bin"

        # NEVER use -o /dev/null, NEVER use -w with truncation
        # Full verbose capture
        cmd = [
            'curl', '-svL', '--connect-timeout', '3', f'--max-time={timeout}',
            '-o', dest,
            url
        ]

        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout+5)
        elapsed = (time.time() - t0) * 1000

        # Parse verbose stderr for full HTTP conversation
        stderr = r.stderr
        stdout_size = len(r.stdout)

        # Extract HTTP status from verbose output
        http_code = None
        content_type = None
        content_length = None

        for line in stderr.split('\n'):
            if '< HTTP/' in line:
                parts = line.split()
                if len(parts) >= 3:
                    http_code = parts[2]
            if '< content-type:' in line.lower():
                content_type = line.split(':', 1)[1].strip()
            if '< content-length:' in line.lower():
                content_length = line.split(':', 1)[1].strip()

        # Check if file was written
        file_size = 0
        file_header = b''
        if os.path.exists(dest):
            file_size = os.path.getsize(dest)
            with open(dest, 'rb') as f:
                file_header = f.read(64)

        result = {
            'name': name,
            'url': url,
            'elapsed_ms': round(elapsed, 2),
            'http_code': http_code,
            'content_type': content_type,
            'content_length': content_length,
            'file_size': file_size,
            'file_header_hex': file_header.hex(),
            'file_header_ascii': file_header.decode('ascii', errors='replace')[:32],
            'stderr_lines': len(stderr.split('\n')),
            'stdout_size': stdout_size,
            'curl_exit': r.returncode,
            'timestamp': time.time(),
        }

        self.results.append(result)
        self._log(result)

        status = "OK" if http_code == '200' and file_size > 100 else f"FAIL({http_code})"
        print(f"{name:<25} {elapsed:>7.1f}ms  {status:<12} {file_size:>8} bytes  {file_header[:20]}")

        return result

    def find_fastest(self, routes):
        """Find fastest working route from list"""
        print(f"Testing {len(routes)} routes...\n")
        print(f"{'Route':<25} {'Latency':<10} {'Status':<12} {'Size':<10} {'Header'}")
        print("="*80)

        working = []
        for name, url in routes:
            try:
                r = self.test_route(name, url)
                if r['http_code'] == '200' and r['file_size'] > 100:
                    working.append(r)
            except Exception as e:
                print(f"{name:<25} ERROR: {e}")

        if working:
            fastest = min(working, key=lambda x: x['elapsed_ms'])
            print(f"\nFASTEST: {fastest['name']} @ {fastest['elapsed_ms']}ms")
            return fastest
        else:
            print("\nNO WORKING ROUTES FOUND")
            return None

    def export_parquet(self):
        """Export results to parquet"""
        try:
            import pandas as pd
            df = pd.DataFrame(self.results)
            path = f"{LOG_DIR}/bench_{self.session_id}.parquet"
            df.to_parquet(path, index=False)
            print(f"\nParquet saved: {path}")
            return path
        except ImportError:
            print("pandas not available, skipping parquet")
            return None

# All known GitHub mirrors and fast routes
GITHUB_ROUTES = [
    ('direct', 'https://api.github.com/repos/exa-labs/exa-py/pulls?per_page=3'),
    ('ghproxy_com', 'https://ghproxy.com/https://api.github.com/repos/exa-labs/exa-py/pulls?per_page=3'),
    ('ghproxy_net', 'https://ghproxy.net/https://api.github.com/repos/exa-labs/exa-py/pulls?per_page=3'),
    ('kgithub', 'https://kgithub.com/repos/exa-labs/exa-py/pulls?per_page=3'),
    ('hub_yzuu', 'https://hub.yzuu.cf/repos/exa-labs/exa-py/pulls?per_page=3'),
    ('moeyy', 'https://github.moeyy.xyz/https://api.github.com/repos/exa-labs/exa-py/pulls?per_page=3'),
    ('fastgit', 'https://raw.fastgit.org/exa-labs/exa-py/master/README.md'),
    ('jsdelivr', 'https://cdn.jsdelivr.net/gh/exa-labs/exa-py@master/README.md'),
    ('ghps_cc', 'https://ghps.cc/https://api.github.com/repos/exa-labs/exa-py/pulls?per_page=3'),
    ('gh_ddlc', 'https://gh.ddlc.top/https://api.github.com/repos/exa-labs/exa-py/pulls?per_page=3'),
    ('ghproxy_homeboyc', 'https://ghproxy.homeboyc.cn/https://api.github.com/repos/exa-labs/exa-py/pulls?per_page=3'),
    ('mirror_ghproxy', 'https://mirror.ghproxy.com/https://api.github.com/repos/exa-labs/exa-py/pulls?per_page=3'),
    ('gh_api_999', 'https://gh.api.99988866.xyz/https://api.github.com/repos/exa-labs/exa-py/pulls?per_page=3'),
    ('alibaba_gh', 'https://github.com.cnpmjs.org/repos/exa-labs/exa-py/pulls?per_page=3'),
    ('gitclone', 'https://gitclone.com/github.com/exa-labs/exa-py/pulls?per_page=3'),
    ('gh_con_sh', 'https://gh.con.sh/https://api.github.com/repos/exa-labs/exa-py/pulls?per_page=3'),
    ('ghp_ci', 'https://ghp.ci/https://api.github.com/repos/exa-labs/exa-py/pulls?per_page=3'),
    ('slink_ltd', 'https://slink.ltd/https://api.github.com/repos/exa-labs/exa-py/pulls?per_page=3'),
]

if __name__ == '__main__':
    bench = RouteBenchmark()
    fastest = bench.find_fastest(GITHUB_ROUTES)
    bench.export_parquet()
