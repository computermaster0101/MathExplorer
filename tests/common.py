"""Shared bits for the browser tests (see README.md): where the site is, which browser, where pictures go, and the result."""
import os, sys
# print ▸, ×, Möbius… even when the output goes to a file or pipe on Windows (its console code page can't)
for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(encoding='utf-8', errors='replace')
    except Exception: pass
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT_URL = os.environ.get('MX_URL', 'http://localhost:8771/').rstrip('/') + '/'
_OUT = os.path.join(HERE, 'out'); os.makedirs(_OUT, exist_ok=True)
def OUT(name): return os.path.join(_OUT, name)
def browser_args():
    """Chrome by default (it draws WebGL headless more reliably than the bundled Chromium); MX_BROWSER=chromium for that."""
    ch = os.environ.get('MX_BROWSER', 'chrome')
    return {'headless': os.environ.get('MX_HEADED') != '1', **({} if ch == 'chromium' else {'channel': ch})}
def finish(res):
    """Print the total and exit non-zero if anything failed. res is a list of booleans."""
    n = sum(1 for r in res if r); print(n, 'pass', len(res) - n, 'fail', flush=True); sys.exit(0 if res and n == len(res) else 1)
