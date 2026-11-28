"""Run every browser test: python tests/run_all.py [name ...] (names without test_ / .py, e.g. keys phone).
Starts tests/serve.py on port 8771 if nothing answers at MX_URL (default http://localhost:8771/), and stops it afterwards."""
import os, sys, glob, subprocess, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
URL = os.environ.get('MX_URL', 'http://localhost:8771/')
def up():
    try: urllib.request.urlopen(URL + 'index.html', timeout=2); return True
    except Exception: return False
srv = None
if not up():
    if 'localhost:8771' not in URL: sys.exit(f'Nothing answers at {URL}')
    srv = subprocess.Popen([sys.executable, os.path.join(HERE, 'serve.py'), '8771'], stdout=subprocess.DEVNULL)
    for _ in range(50):
        if up(): break
        time.sleep(0.1)
want = sys.argv[1:]
files = sorted(glob.glob(os.path.join(HERE, 'test_*.py')))
if want: files = [f for f in files if os.path.basename(f)[5:-3] in want]
results = []
try:
    for f in files:
        name = os.path.basename(f)[5:-3]; print(f'\n=== {name}', flush=True); t = time.time()
        r = subprocess.run([sys.executable, f], cwd=HERE)
        results.append((name, r.returncode == 0, time.time() - t))
finally:
    if srv: srv.terminate()
print('\n' + '\n'.join(f"{'PASS' if ok else 'FAIL'}  {n}  ({s:.0f} s)" for n, ok, s in results))
sys.exit(0 if results and all(ok for _, ok, _ in results) else 1)
