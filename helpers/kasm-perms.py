#!/usr/bin/env python3
"""
kasm-perms.py - Permission bruteforcer for KasmVNC/s6
Auto-detects environment, applies correct patterns
"""
import os, subprocess, json, stat
from pathlib import Path

class KasmPerms:
    PATTERNS = {
        'kasmvnc': {
            'vnc_dir': (0o755, 'kasm-user:kasm-user'),
            'vnc_socket': (0o660, 'kasm-user:kasm-user'),
        },
        's6': {
            's6_service_dir': (0o755, 'root:root'),
            's6_run_script': (0o755, 'root:root'),
        },
        'user': {
            'home_dir': (0o755, 'kasm-user:kasm-user'),
            'tmp_dir': (0o1777, 'root:root'),
        },
    }

    def __init__(self, dry_run=False):
        self.dry_run = dry_run
        self.fixes = []

    def detect_env(self):
        env = {}
        env['has_kasmvnc'] = os.path.exists('/usr/share/kasmvnc')
        env['has_s6'] = os.path.exists('/etc/s6') or os.path.exists('/run/s6')
        env['user'] = os.environ.get('USER', 'unknown')
        env['uid'] = os.getuid()
        return env

    def fix_path(self, path, mode=None, owner=None, recursive=False):
        p = Path(path)
        if not p.exists():
            return False
        try:
            if mode: p.chmod(mode)
            self.fixes.append({'path': str(p), 'mode': oct(mode) if mode else None})
            return True
        except:
            return False

    def fix_kasmvnc(self):
        fixes = [
            ('~/.vnc', 0o755, None, True),
            ('/tmp/.X11-unix', 0o1777, None, False),
        ]
        for path, mode, owner, rec in fixes:
            self.fix_path(os.path.expanduser(path), mode, owner, rec)

    def fix_s6(self):
        fixes = [
            ('/etc/s6', 0o755, None, True),
            ('/run/s6', 0o755, None, True),
        ]
        for path, mode, owner, rec in fixes:
            self.fix_path(path, mode, owner, rec)

    def run_all(self):
        env = self.detect_env()
        if env['has_kasmvnc']: self.fix_kasmvnc()
        if env['has_s6']: self.fix_s6()
        return {'fixes': len(self.fixes), 'details': self.fixes}

if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument('--dry-run', action='store_true')
    args = p.parse_args()

    fixer = KasmPerms(dry_run=args.dry_run)
    print(json.dumps(fixer.run_all(), indent=2))
