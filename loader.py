#!/usr/bin/env python3
"""
loader.py - Zero-shot environment loader
Auto-detects environment, installs dependencies, loads skills
"""
import os, sys, subprocess, json

class ZeroShotLoader:
    def __init__(self):
        self.env = self.detect_env()
        self.skills = []

    def detect_env(self):
        return {
            'python_version': sys.version.split()[0],
            'platform': sys.platform,
            'user': os.environ.get('USER', 'unknown'),
            'uid': os.getuid(),
            'has_ipython': self._check_ipython(),
            'has_kasmvnc': os.path.exists('/usr/share/kasmvnc'),
            'has_s6': os.path.exists('/run/s6'),
        }

    def _check_ipython(self):
        try:
            import IPython
            return True
        except:
            return False

    def install_deps(self, packages):
        for pkg in packages:
            subprocess.run([sys.executable, '-m', 'pip', 'install', pkg, '-q'],
                          capture_output=True, timeout=60)

    def load_skill(self, skill_path):
        if os.path.exists(skill_path):
            # Parse SKILL.md
            with open(skill_path, 'r') as f:
                content = f.read()
            self.skills.append({'path': skill_path, 'content': content[:500]})
            return True
        return False

    def run(self):
        print("=" * 60)
        print("🚀 ZERO-SHOT LOADER")
        print("=" * 60)
        print(f"Environment: {json.dumps(self.env, indent=2)}")
        print(f"Skills loaded: {len(self.skills)}")
        print("=" * 60)

if __name__ == '__main__':
    loader = ZeroShotLoader()
    loader.load_skill('/mnt/agents/output/SKILL.md')
    loader.run()
