"""Leaving Waves while a plate's patterns are still being worked out (a fixed bug: the late result labelled the next
explorer's panel and threw). Opens the guitar plate, goes straight to Drawing Machines and back, and expects no errors."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT_URL, browser_args, finish
from playwright.sync_api import sync_playwright
B = ROOT_URL + 'index.html'
base = {'mathexplorer.ui': 'new', 'mathexplorer.tour': '2', 'mathexplorer.consent': 'denied', 'mathexplorer.card.wave': '1', 'mathexplorer.card.draw': '1'}
res = []
with sync_playwright() as p:
    br = p.chromium.launch(**browser_args())
    ctx = br.new_context(viewport={'width': 1280, 'height': 800})
    ctx.add_init_script("try{" + ";".join(f"localStorage.setItem({json.dumps(k)},{json.dumps(v)})" for k, v in base.items()) + "}catch(e){}")
    pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(B + '#/wave/m=plate'); pg.wait_for_function("document.querySelector('.explorer-stage canvas')", timeout=60000); pg.wait_for_timeout(2000)
    pg.evaluate("document.querySelector('#plateShape button[data-s=guitar]').click()"); pg.wait_for_timeout(100)
    pg.evaluate("location.hash='#/draw'"); pg.wait_for_timeout(5000)
    pg.evaluate("history.back()"); pg.wait_for_timeout(3000)
    t = pg.evaluate("document.getElementById('title').textContent")
    res.append(not errs and bool(t)); print('PASS' if res[-1] else 'FAIL', 'leave Waves mid-solve and come back: no errors', repr(t), errs[:3])
    br.close()
finish(res)
