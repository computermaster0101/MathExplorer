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
for x in 'fractal polytope surface knot labyrinth foam complex attractor tiling wave draw life'.split(): base['mathexplorer.card.'+x]='1'
with sync_playwright() as p:
    br=p.chromium.launch(**browser_args())
    def page(url, vp=(1280,800), mobile=False, rm=None, extra=None):
        st=dict(base, **(extra or {}))
        ctx=br.new_context(viewport={'width':vp[0],'height':vp[1]}, has_touch=mobile, is_mobile=mobile, reduced_motion=rm or 'no-preference')
        ctx.add_init_script("try{"+";".join(f"localStorage.setItem({json.dumps(k)},{json.dumps(v)})" for k,v in st.items())+"}catch(e){}")
        pg=ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type=='error' and errs.append(m.text))
        pg.goto(B+url); pg.wait_for_function("document.querySelector('.explorer-stage canvas')", timeout=60000); pg.wait_for_timeout(2500); return pg, errs
    def hold(pg, x, y, ms=800):
        c=pg.context.new_cdp_session(pg)
        c.send('Input.dispatchTouchEvent', {'type':'touchStart','touchPoints':[{'x':x,'y':y}]}); pg.wait_for_timeout(ms)
        c.send('Input.dispatchTouchEvent', {'type':'touchEnd','touchPoints':[]}); pg.wait_for_timeout(400)
    def tap(pg, x, y):
        c=pg.context.new_cdp_session(pg)
        c.send('Input.dispatchTouchEvent', {'type':'touchStart','touchPoints':[{'x':x,'y':y}]}); pg.wait_for_timeout(60)
        c.send('Input.dispatchTouchEvent', {'type':'touchEnd','touchPoints':[]})
    vis=lambda pg, sel: pg.evaluate(f"(()=>{{const e=document.querySelector('{sel}');if(!e)return false;const s=getComputedStyle(e);return s.display!=='none'&&!e.hidden&&+s.opacity>0.5}})()")
    # --- U05 touch full screen exit
    pg,errs=page('', (390,844), True)
    tap(pg, 195, 300); pg.wait_for_timeout(500)   # marks .touch
    pg.evaluate("document.getElementById('zenBtn').click()"); pg.wait_for_timeout(600)
    z=pg.evaluate("document.getElementById('app').classList.contains('zen')")
    v1=vis(pg,'#zenExit'); sz=pg.evaluate("(()=>{const r=document.getElementById('zenExit').getBoundingClientRect();return [Math.round(r.width),Math.round(r.height)]})()")
    pg.wait_for_timeout(4200); v2=vis(pg,'#zenExit')
    tap(pg, 195, 500); pg.wait_for_timeout(300); v3=vis(pg,'#zenExit')
    ok('T06 touch full screen shows a big Exit, fades, comes back on a tap', z and v1 and not v2 and v3 and sz[1]>=44, f'zen={z} shown={v1} faded={not v2} back={v3} size={sz}')
    pg.click('#zenExit'); pg.wait_for_timeout(500)
    ok('T06 Exit leaves full screen', not pg.evaluate("document.getElementById('app').classList.contains('zen')"))
    # --- U06 long press reset + Undo (phone)
    pg.evaluate("document.querySelector('.explorer-stage canvas').dispatchEvent(new WheelEvent('wheel',{deltaY:-600,clientX:195,clientY:300,bubbles:true}))"); pg.wait_for_timeout(1500)
    h0=pg.evaluate("location.hash"); hold(pg, 195, 330); pg.wait_for_timeout(800)
    h1=pg.evaluate("location.hash"); u=vis(pg,'#undoBar')
    ok('T07 long press resets and offers Undo', h1!=h0 and u, f'{h0[-50:]} -> {h1[-50:]} undo={u}')
    pg.click('#undoBtn'); pg.wait_for_timeout(1500); h2=pg.evaluate("location.hash")
    ok('T07 Undo brings the view back', h2==h0, h2[-50:])
    ok('phone no errors', not errs, str(errs[:3]))
    # long press on Growing Patterns' brush: no reset
    pg,errs=page('#/life', (390,844), True)
    own=pg.evaluate("!!document.querySelector('.explorer-stage [data-own-taps]')")
    tap(pg, 195, 300); pg.wait_for_timeout(500)
    pg.evaluate("document.getElementById('undoBar')&&(document.getElementById('undoBar').hidden=true)")
    hold(pg, 195, 300); u=vis(pg,'#undoBar')
    ok('T07 long press on a painting canvas does not reset', own and not u, f'own={own} undo={u}')
    # --- desktop: R and Reset button offer Undo
    pg,errs=page('', (1280,800))
    pg.mouse.move(640,400); pg.mouse.wheel(0,-800); pg.wait_for_timeout(1500); h0=pg.evaluate("location.hash")
    pg.keyboard.press('r'); pg.wait_for_timeout(1200); h1=pg.evaluate("location.hash"); u=vis(pg,'#undoBar')
    pg.click('#undoBtn'); pg.wait_for_timeout(1500); h2=pg.evaluate("location.hash")
    ok('T15 R resets, Undo restores', h1!=h0 and u and h2==h0, f'undo={u} same={h2==h0}')
    pg.click('#resetBtn'); pg.wait_for_timeout(1200); u=vis(pg,'#undoBar')
    ok('T15 Reset button offers Undo', u)
    pg.wait_for_timeout(6500); ok('Undo bar goes after a few seconds', not vis(pg,'#undoBar'))
    for x in ('polytope','knot','life'):
        pg.goto(B+'#/'+x); pg.wait_for_timeout(3500); pg.mouse.move(640,400); pg.mouse.down(); pg.mouse.move(800,450,steps=8); pg.mouse.up(); pg.mouse.wheel(0,-300); pg.wait_for_timeout(1500)
        # read the address and press Reset together: a turning shape rewrites its address every 30 frames
        h0=pg.evaluate("(()=>{const h=location.hash;document.getElementById('resetBtn').click();return h})()"); pg.wait_for_timeout(1500); h1=pg.evaluate("location.hash"); u=vis(pg,'#undoBar')
        if u: pg.click('#undoBtn'); pg.wait_for_timeout(1500)
        h2=pg.evaluate("location.hash"); ok(f'T15 {x}: reset then Undo', u and h2==h0, f'changed={h1!=h0} back={h2==h0}')
    ok('desktop no errors', not errs, str(errs[:3]))
    # --- U13 calm motion
    pg,errs=page('#/polytope', (1280,800), rm='reduce'); pg.wait_for_timeout(800)
    c=pg.evaluate("document.documentElement.classList.contains('calm')"); pz=pg.evaluate("!document.getElementById('pausedTag').hidden")
    ok('T14 reduced motion: calm on, picture opens still', c and pz, f'calm={c} paused={pz}')
    pg.click('#helpBtn'); t=pg.evaluate("document.getElementById('calmItem').textContent"); pg.click('#calmItem'); pg.wait_for_timeout(200)
    c2=pg.evaluate("document.documentElement.classList.contains('calm')"); st=pg.evaluate("localStorage.getItem('mathexplorer.calm')")
    ok('T14 Help item turns it off and remembers', not c2 and st=='0', f'{t!r} -> calm={c2} saved={st}')
    fl=pg.evaluate("import('/js/shell/calm.js').then(m=>{m.setCalm(true);return import('/js/shell/audio/react.js')}).then(r=>[typeof r.flash, r.flash(), r.flashFx()])")
    ok('T14 react flash is 0 while calm', fl[1]==0 and fl[2]==0, str(fl))
    ok('calm no errors', not errs, str(errs[:3]))
    pg,errs=page('#/polytope', (1280,800)); pz=pg.evaluate("!document.getElementById('pausedTag').hidden"); c=pg.evaluate("document.documentElement.classList.contains('calm')")
    ok('T14 without reduced motion: not calm, keeps moving', not c and not pz, f'calm={c} paused={pz}')
    # all 12 under calm: no errors, each opens still (or nothing moving)
    pg,errs=page('', (1280,800), rm='reduce')
    for x in 'fractal polytope surface knot labyrinth foam complex attractor tiling wave draw life'.split():
        pg.goto(B+'#/'+x); pg.wait_for_timeout(3500)
        print('   ', x, 'paused tag', pg.evaluate("!document.getElementById('pausedTag').hidden"), 'play icon', pg.evaluate("document.getElementById('tbPlay').getAttribute('aria-label')"))
    ok('calm all 12 no errors', not errs, str(errs[:3]))
    br.close()
finish(res)
