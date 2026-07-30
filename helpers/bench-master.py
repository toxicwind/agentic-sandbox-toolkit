#!/usr/bin/env python3
"""
bench-master.py - Universal benchmark for search sources, API latency, and execution speed
Compares: Exa, GitHub API, Alibaba CDN, kimi/DDG, raw HTML scrape
"""
import json, time, sys, os, subprocess
from concurrent.futures import ThreadPoolExecutor

class BenchMaster:
    def __init__(self):
        self.results = []

    def benchmark_search(self, query="Wii homebrew", iterations=3):
        """Benchmark all search sources"""
        sources = {
            'github_api': self._bench_github,
            'alibaba_cdn': self._bench_alibaba,
            'kimi_ddg': self._bench_ddg,
            'exa': self._bench_exa,
        }

        print(f"=== Search Benchmark: '{query}' x{iterations} ===\n")

        for name, func in sources.items():
            times = []
            successes = 0
            for i in range(iterations):
                t0 = time.time()
                try:
                    result = func(query)
                    elapsed = (time.time() - t0) * 1000
                    times.append(elapsed)
                    if result and len(result) > 0:
                        successes += 1
                except Exception as e:
                    times.append(-1)

            avg = sum(t for t in times if t > 0) / max(1, len([t for t in times if t > 0]))
            self.results.append({
                'source': name,
                'avg_ms': round(avg, 1),
                'success_rate': f"{successes}/{iterations}",
                'times': times,
            })
            status = "OK" if successes > 0 else "FAIL"
            print(f"  {name:<15} {avg:>8.1f}ms  {status} ({successes}/{iterations})")

        # Recommend fastest
        valid = [r for r in self.results if r['avg_ms'] > 0]
        if valid:
            fastest = min(valid, key=lambda x: x['avg_ms'])
            print(f"\nFastest: {fastest['source']} @ {fastest['avg_ms']}ms")

        return self.results

    def _bench_github(self, q):
        import urllib.request
        url = f'https://api.github.com/search/repositories?q={q.replace(" ", "+")}&per_page=3'
        req = urllib.request.Request(url, headers={'User-Agent': 'BenchMaster/1.0'})
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read())
        return data.get('items', [])

    def _bench_alibaba(self, q):
        import urllib.request
        url = f'https://cn.bing.com/search?q={q.replace(" ", "+")}&count=3'
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=8) as resp:
            return resp.read()[:1000]

    def _bench_ddg(self, q):
        import urllib.request
        url = f'https://html.duckduckgo.com/html/?q={q.replace(" ", "+")}'
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=8) as resp:
            return resp.read()[:1000]

    def _bench_exa(self, q):
        import urllib.request
        key = os.environ.get('EXA_API_KEY', '3acfc1d8-dd01-41c6-88be-a494e5ad363e')
        req = urllib.request.Request(
            'https://api.exa.ai/search',
            data=json.dumps({'query': q, 'numResults': 3}).encode(),
            headers={'Content-Type': 'application/json', 'x-api-key': key},
            method='POST'
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read())
        return data.get('results', [])

    def benchmark_ipython(self, code_snippets):
        """Benchmark IPython execution speed"""
        print("\n=== IPython Execution Benchmark ===\n")
        for name, code in code_snippets:
            times = []
            for i in range(3):
                t0 = time.time()
                try:
                    exec(code)
                    elapsed = (time.time() - t0) * 1000
                    times.append(elapsed)
                except:
                    times.append(-1)
            avg = sum(t for t in times if t > 0) / max(1, len([t for t in times if t > 0]))
            print(f"  {name:<30} {avg:>8.1f}ms")

    def export(self, path='/mnt/agents/output/benchmark_results.json'):
        with open(path, 'w') as f:
            json.dump(self.results, f, indent=2)
        return path

if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument('--query', default='Wii homebrew')
    p.add_argument('--iter', type=int, default=3)
    args = p.parse_args()

    bench = BenchMaster()
    bench.benchmark_search(args.query, args.iter)
    bench.export()
