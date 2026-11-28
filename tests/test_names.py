import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT_URL, OUT, HERE, browser_args, finish
import json
from playwright.sync_api import sync_playwright
B=ROOT_URL+'index.html'
res=[]
def ok(name, cond, extra=''):
    res.append(cond); print(('PASS' if cond else 'FAIL'), name, extra, flush=True)
base={'mathexplorer.ui':'new','mathexplorer.tour':'2','mathexplorer.consent':'denied'}
X='fractal polytope surface knot labyrinth foam complex attractor tiling wave draw life'.split()
for x in X: base['mathexplorer.card.'+x]='1'
A=open(os.path.join(HERE, 'audit.js'), encoding='utf-8').read()
with sync_playwright() as p:
    br=p.chromium.launch(**browser_args())
    ctx=br.new_context(viewport={'width':1280,'height':800})
    ctx.add_init_script("try{"+";".join(f"localStorage.setItem({json.dumps(k)},{json.dumps(v)})" for k,v in base.items())+"}catch(e){}")
    pg=ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: (errs.append(str(e)), print('ERR', pg.url[-30:], e.stack))); pg.on('console', lambda m: m.type=='error' and errs.append(m.text))
    bad=[]
    for x in X:
        pg.goto(B+'#/'+x); pg.wait_for_timeout(3000)
        # step through the choices of each of the first few chosen-button rows in Shapes (modes, kinds, shapes)
        rows=pg.evaluate("""[...new Set([...document.querySelectorAll('#panel #g-shapes button.on, #panel .modes button.on, #panel #modes button.on')].map(b=>b.parentElement))].slice(0,3).map(r=>{if(!r.id)r.id='t'+Math.random().toString(36).slice(2,7);return r.id})""")
        n=0
        for rid in rows:
            cnt=pg.evaluate(f"document.getElementById('{rid}').querySelectorAll(':scope>button').length")
            for i in range(min(cnt,4)):
                pg.evaluate(f"(()=>{{const b=document.getElementById('{rid}').querySelectorAll(':scope>button')[{i}]; b&&b.click()}})()"); pg.wait_for_timeout(500); n+=1
                r=pg.evaluate(A)
                for k in ('unnamed','unstated','noValue','dups'):
                    for it in r[k]: bad.append(f'{x}:{rid}[{i}] {k} {it}')
        print('   ', x, 'clicked', n)
    for b in sorted(set(bad))[:30]: print('   ', b)
    ok('names and states stay right through shape and mode changes', not bad, f'{len(set(bad))} problems')
    # states follow clicks, values follow sliders
    pg.goto(B+'#/foam'); pg.wait_for_timeout(3000)
    pg.evaluate("document.querySelector('#g-view').open=true")
    pg.click('#drawMode button[data-d="cells"]'); pg.wait_for_timeout(200)
    st=pg.evaluate("[...document.querySelectorAll('#drawMode button')].map(b=>b.getAttribute('aria-pressed'))")
    gn=pg.evaluate("(()=>{const g=document.getElementById('drawMode');return [g.getAttribute('role'), document.getElementById(g.getAttribute('aria-labelledby')).textContent]})()")
    ok('chosen state follows a click, row is a named group', st==['false','true','false'] and gn==['group','Show'], f'{st} {gn}')
    pg.focus('#explode'); pg.keyboard.press('ArrowRight'); pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(200)
    v=pg.evaluate("[document.getElementById('explode').getAttribute('aria-valuetext'), document.getElementById('explodeo').textContent]")
    ok('slider value text follows the slider', v[0]==v[1] and v[0]!='0', str(v))
    snap=pg.locator('#g-view').aria_snapshot()
    print(snap[:900])
    pg.goto(B+'#/fractal'); pg.wait_for_timeout(3000)
    pg.evaluate("document.querySelector('#g-ctl').open=true")
    snap=pg.locator('#g-style').aria_snapshot(); print(snap[:700])
    ok('no errors', not errs, str(errs[:3]))
    br.close()
finish(res)
