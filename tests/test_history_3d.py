"""Undo in the 3D explorers brings the view back exactly (design pack U14): with motion paused, a wheel zoom then Undo
gives the same address. Polytopes and Knots are also checked without pausing first: Undo pauses them itself (hold())."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT_URL, browser_args, finish
from playwright.sync_api import sync_playwright
B = ROOT_URL + 'index.html'
base = {'mathexplorer.ui': 'new', 'mathexplorer.tour': '2', 'mathexplorer.consent': 'denied', 'mathexplorer.tbGroups': '{"view":false}'}
X = 'polytope surface knot labyrinth foam attractor'.split()
for x in X: base['mathexplorer.card.' + x] = '1'
res = []
def ok(name, cond, extra=''):
    res.append(cond); print(('PASS' if cond else 'FAIL'), name, extra, flush=True)
with sync_playwright() as p:
    br = p.chromium.launch(**browser_args())
    ctx = br.new_context(viewport={'width': 1280, 'height': 800})
    ctx.add_init_script("try{" + ";".join(f"localStorage.setItem({json.dumps(k)},{json.dumps(v)})" for k, v in base.items()) + "}catch(e){}")
    pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    H = lambda: pg.evaluate("location.hash")
    for x in X:
        pg.goto(B + '#/' + x); pg.wait_for_function("document.querySelector('.explorer-stage canvas')", timeout=60000); pg.wait_for_timeout(2500)
        if pg.evaluate("document.getElementById('pausedTag').hidden"): pg.keyboard.press(' ')
        pg.wait_for_timeout(1500); pg.mouse.move(640, 400); h0 = H()
        pg.mouse.wheel(0, -500); pg.wait_for_timeout(1800); h1 = H()
        pg.click('#tbUndo'); pg.wait_for_timeout(1800); h2 = H()
        ok(f'{x}: zoom then Undo restores the address', h1 != h0 and h2 == h0, '' if h2 == h0 else '\n  ' + h0 + '\n  ' + h2)
    for x in ('polytope', 'knot'):
        pg.goto(B + '#/' + x); pg.wait_for_function("document.querySelector('.explorer-stage canvas')", timeout=60000); pg.wait_for_timeout(2500)
        pg.mouse.move(640, 400); pg.mouse.wheel(0, -500); pg.wait_for_timeout(1800)
        pg.click('#tbUndo'); pg.wait_for_timeout(600); a = H(); paused = not pg.evaluate("document.getElementById('pausedTag').hidden")
        pg.wait_for_timeout(1500)
        ok(f'{x}: Undo while turning pauses and stays put', paused and H() == a, f'paused={paused}')
    ok('no errors', not errs, str(errs[:3])); br.close()
finish(res)
