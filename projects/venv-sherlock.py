#!/usr/bin/env python3
"""
venv-sherlock.py - Python environment detective
Analyzes venvs, compresses to zipfs, generates SKILL.md
"""
import os, sys, json, zipfile, subprocess, hashlib
from pathlib import Path
from datetime import datetime
import tempfile

os.environ['TMPDIR'] = '/mnt/agents/.newfolder'
tempfile.tempdir = '/mnt/agents/.newfolder'

class VenvSherlock:
    def __init__(self, target_dir='.'):
        self.target_dir = Path(target_dir).resolve()
        self.venvs = []
        self.findings = []

    def scan(self):
        for root, dirs, files in os.walk(self.target_dir):
            root_path = Path(root)
            if (root_path / 'bin' / 'python').exists() or (root_path / 'Scripts' / 'python.exe').exists():
                self.venvs.append(root_path)
            if (root_path / 'pyproject.toml').exists():
                self.findings.append({'type': 'pyproject', 'path': str(root_path)})
            if (root_path / 'SKILL.md').exists():
                self.findings.append({'type': 'skill_md', 'path': str(root_path)})
        return self

    def analyze_venv(self, venv_path):
        venv_path = Path(venv_path)
        python_bin = venv_path / 'bin' / 'python'
        if not python_bin.exists():
            python_bin = venv_path / 'Scripts' / 'python.exe'
        try:
            r = subprocess.run([str(python_bin), '-m', 'pip', 'list', '--format=json'],
                             capture_output=True, text=True, timeout=30)
            packages = json.loads(r.stdout) if r.returncode == 0 else []
        except:
            packages = []
        total_size = sum(f.stat().st_size for f in venv_path.rglob('*') if f.is_file())
        return {
            'path': str(venv_path),
            'packages': len(packages),
            'size_mb': round(total_size / (1024*1024), 2),
        }

    def compress_to_zipfs(self, venv_path, output_path=None):
        venv_path = Path(venv_path)
        if output_path is None:
            h = hashlib.sha256(str(venv_path).encode()).hexdigest()[:8]
            output_path = self.target_dir / f"venv-{venv_path.name}-{h}.zipfs"
        with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zf:
            meta = {
                'created': datetime.now().isoformat(),
                'original_path': str(venv_path),
                'python_version': sys.version,
            }
            zf.writestr('META.json', json.dumps(meta, indent=2))
            for f in venv_path.rglob('*'):
                if f.is_file() and '__pycache__' not in str(f):
                    zf.write(f, f.relative_to(venv_path))
        return output_path

if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument('command', choices=['scan', 'analyze', 'compress'])
    p.add_argument('--dir', default='.')
    p.add_argument('--venv')
    args = p.parse_args()

    sherlock = VenvSherlock(args.dir)
    if args.command == 'scan':
        sherlock.scan()
        print(f"Found {len(sherlock.venvs)} venvs")
    elif args.command == 'analyze' and args.venv:
        print(json.dumps(sherlock.analyze_venv(args.venv), indent=2))
    elif args.command == 'compress' and args.venv:
        out = sherlock.compress_to_zipfs(args.venv)
        print(f"Compressed to: {out}")
