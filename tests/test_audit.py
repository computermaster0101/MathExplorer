"""Screen-reader audit of every panel (design pack U04, js/shell/names.js): in all 12 explorers as they open, no control
without a name, no chosen button that doesn't say so, no slider without its value, no duplicate ids. -v lists each problem."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT_URL, HERE, browser_args, finish
from playwright.sync_api import sync_playwright
B = ROOT_URL + 'index.html'
base = {'mathexplorer.ui': 'new', 'mathexplorer.tour': '2', 'mathexplorer.consent': 'denied', 'mathexplorer.panel': 'all'}
X = 'fractal polytope surface knot labyrinth foam complex attractor tiling wave draw life'.split()
for x in X: base['mathexplorer.card.' + x] = '1'
A = open(os.path.join(HERE, 'audit.js'), encoding='utf-8').read(); res = []
def ok(name, cond, extra=''):
    res.append(cond); print(('PASS' if cond else 'FAIL'), name, extra, flush=True)
with sync_playwright() as p:
    br = p.chromium.launch(**browser_args())
    ctx = br.new_context(viewport={'width': 1280, 'height': 800})
    ctx.add_init_script("try{" + ";".join(f"localStorage.setItem({json.dumps(k)},{json.dumps(v)})" for k, v in base.items()) + "}catch(e){}")
    pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    for x in X:
        pg.goto(B + '#/' + x); pg.wait_for_function("document.querySelector('.explorer-stage canvas')", timeout=60000); pg.wait_for_timeout(2500)
        r = pg.evaluate(A); bad = {k: v for k, v in r.items() if k in ('unnamed', 'unstated', 'noValue', 'dups') and v}
        ok(f'{x}: every control named and stated', not bad, json.dumps({k: len(v) for k, v in bad.items()}))
        if '-v' in sys.argv:
            for k, v in bad.items():
                for i in v: print('   ', k, i)
    ok('no errors', not errs, str(errs[:3])); br.close()
finish(res)
