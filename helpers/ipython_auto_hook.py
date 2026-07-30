#!/usr/bin/env python3
"""
ipython_auto_hook.py - Auto-fix SyntaxError, ModuleNotFoundError
Scala monadic Result type, per-line benchmark, full export
"""
import sys, os, re, json, time, subprocess
from types import ModuleType
from functools import wraps
import tempfile

os.environ['TMPDIR'] = '/mnt/agents/.newfolder'
tempfile.tempdir = '/mnt/agents/.newfolder'

class Result:
    def __init__(self, ok=None, err=None):
        self.ok = ok
        self.err = err
    def is_ok(self): return self.err is None
    def is_err(self): return self.err is not None
    def get_or_else(self, default): return self.ok if self.is_ok() else default

class IpythonAutoHook:
    def __init__(self):
        self.history = []
        self.fixes = []
        self.modules_installed = []
        self._orig = None

    def install(self):
        try:
            from IPython import get_ipython
            ip = get_ipython()
            if ip is None: return
            self._orig = ip.run_cell

            @wraps(ip.run_cell)
            def hooked(raw_cell, *args, **kwargs):
                t0 = time.time()
                line_num = len(self.history) + 1

                # Auto-fix syntax
                fixed, fixes = self._fix_syntax(raw_cell)
                if fixes: self.fixes.append({'line': line_num, 'fixes': fixes})

                # Execute
                result = self._orig(fixed, *args, **kwargs)
                elapsed = (time.time() - t0) * 1000

                # Auto-fix ModuleNotFoundError
                if result.error_in_exec and isinstance(result.error_in_exec, ModuleNotFoundError):
                    mod = self._extract_module(str(result.error_in_exec))
                    if mod:
                        install_r = self._auto_install(mod)
                        if install_r.is_ok():
                            result = self._orig(fixed, *args, **kwargs)

                self.history.append({
                    'line': line_num,
                    'raw': raw_cell[:200],
                    'elapsed_ms': round(elapsed, 2),
                    'success': result.success,
                    'error': str(result.error_in_exec)[:200] if result.error_in_exec else None,
                })
                return result

            ip.run_cell = hooked
            print("[hook] IPython auto-hook installed")
        except ImportError:
            pass

    def _fix_syntax(self, code):
        fixes = []
        fixed = code
        patterns = [
            (r'^(\s*)(if\s+.+?)(?!:)(\s*)$', '\1\2:\3', 'added colon'),
            (r'^(\s*)(for\s+.+?)(?!:)(\s*)$', '\1\2:\3', 'added colon'),
            (r'^(\s*)(while\s+.+?)(?!:)(\s*)$', '\1\2:\3', 'added colon'),
            (r'^(\s*)(def\s+.+?)(?!:)(\s*)$', '\1\2:\3', 'added colon'),
        ]
        for pattern, replacement, desc in patterns:
            new = re.sub(pattern, replacement, fixed, flags=re.MULTILINE)
            if new != fixed:
                fixes.append(desc)
                fixed = new
        return fixed, fixes

    def _extract_module(self, msg):
        m = re.search(r"No module named ['"]([^'"]+)['"]", msg)
        return m.group(1) if m else None

    def _auto_install(self, mod_name):
        package_map = {'yaml': 'pyyaml', 'PIL': 'pillow', 'cv2': 'opencv-python'}
        package = package_map.get(mod_name, mod_name)
        try:
            r = subprocess.run([sys.executable, '-m', 'pip', 'install', package, '-q'],
                             capture_output=True, text=True, timeout=60)
            if r.returncode == 0:
                self.modules_installed.append(mod_name)
                return Result(ok=mod_name)
            return Result(err=r.stderr[:200])
        except Exception as e:
            return Result(err=str(e))

    def export(self, path='/mnt/agents/output/ipython_session.json'):
        data = {'history': self.history, 'fixes': self.fixes, 'modules': self.modules_installed}
        with open(path, 'w') as f:
            json.dump(data, f, indent=2)
        return path

def install():
    hook = IpythonAutoHook()
    hook.install()
    return hook

if 'IPython' in sys.modules:
    _GLOBAL_HOOK = install()
