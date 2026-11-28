import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT_URL, OUT, HERE, browser_args, finish
import json
from playwright.sync_api import sync_playwright
B=ROOT_URL+'index.html'
res=[]
def ok(name, cond, extra=''):
    res.append(cond); print(('PASS' if cond else 'FAIL'), name, extra, flush=True)
base={'mathexplorer.ui':'new','mathexplorer.tour':'2','mathexplorer.consent':'denied','mathexplorer.tbGroups':'{"view":false}'}
X='fractal polytope surface knot labyrinth foam complex attractor tiling wave draw life'.split()
for x in X: base['mathexplorer.card.'+x]='1'
with sync_playwright() as p:
    br=p.chromium.launch(**browser_args())
    def page(url, vp=(1280,800), mobile=False):
        ctx=br.new_context(viewport={'width':vp[0],'height':vp[1]}, has_touch=mobile, is_mobile=mobile)
        ctx.add_init_script("try{"+";".join(f"localStorage.setItem({json.dumps(k)},{json.dumps(v)})" for k,v in base.items())+"}catch(e){}")
        pg=ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type=='error' and errs.append(m.text))
        pg.goto(B+url); pg.wait_for_function("document.querySelector('.explorer-stage canvas')", timeout=60000); pg.wait_for_timeout(2500); return pg, errs
    H=lambda pg: pg.evaluate("location.hash")
    dis=lambda pg: pg.evaluate("[document.getElementById('tbUndo').disabled, document.getElementById('tbRedo').disabled]")
    pg,errs=page('')
    ok('fresh page: Undo and Redo disabled', dis(pg)==[True,True], str(dis(pg)))
    h0=H(pg)
    pg.mouse.move(640,400)
    for _ in range(8): pg.mouse.wheel(0,-120); pg.wait_for_timeout(60)
    pg.wait_for_timeout(1500); h1=H(pg)
    pg.mouse.move(600,400); pg.mouse.down(); pg.mouse.move(700,450,steps=20); pg.mouse.up(); pg.wait_for_timeout(1500); h2=H(pg)
    pg.evaluate("document.querySelector('#g-style').open=true"); 
    sw=pg.evaluate("(()=>{const b=[...document.querySelectorAll('#panel #g-style button, #panel #g-style [data-pal]')].filter(x=>x.offsetParent);return b.length})()")
    pg.click('#cmode button[data-c="1"]'); pg.wait_for_timeout(1500); h3=H(pg)
    ok('three different steps', len({h0,h1,h2,h3})==4, f'{h0[-30:]} | {h1[-30:]} | {h2[-30:]} | {h3[-30:]}')
    ok('Undo enabled, Redo disabled', dis(pg)==[False,True])
    pg.click('#tbUndo'); pg.wait_for_timeout(1200); u1=H(pg)
    pg.click('#tbUndo'); pg.wait_for_timeout(1200); u2=H(pg)
    pg.click('#tbUndo'); pg.wait_for_timeout(1200); u3=H(pg)
    ok('Undo x3 walks back (wheel burst = one step)', (u1,u2,u3)==(h2,h1,h0), f'{u1==h2} {u2==h1} {u3==h0}')
    ok('at the start: Undo disabled, Redo enabled', dis(pg)==[True,False])
    pg.click('#tbRedo'); pg.wait_for_timeout(1200); r1=H(pg)
    pg.keyboard.press('Control+Shift+Z'); pg.wait_for_timeout(1200); r2=H(pg)
    pg.keyboard.press('Control+y'); pg.wait_for_timeout(1200); r3=H(pg)
    ok('Redo button, Ctrl+Shift+Z, Ctrl+Y walk forward', (r1,r2,r3)==(h1,h2,h3), f'{r1==h1} {r2==h2} {r3==h3}')
    pg.keyboard.press('Control+z'); pg.wait_for_timeout(1200)
    ok('Ctrl+Z undoes', H(pg)==h2)
    pg.mouse.move(640,400); pg.mouse.wheel(0,300); pg.wait_for_timeout(1500)
    ok('a new change clears redo', dis(pg)==[False,True], str(dis(pg)))
    # reset + bar Undo, then Redo gives the reset view back
    hb=H(pg); pg.click('#resetBtn')
    # Fractals glides home and writes the address when the glide ends
    pg.wait_for_function("h => location.hash !== h", arg=hb, timeout=8000); pg.wait_for_timeout(500); hr=H(pg)
    pg.click('#undoBtn'); pg.wait_for_timeout(1200); hu=H(pg)
    pg.click('#tbRedo'); pg.wait_for_timeout(1200); hrr=H(pg)
    ok('Reset, bar Undo, Redo', hu==hb and hrr==hr and hr!=hb, f'{hu==hb} {hrr==hr}'); print(' hb',hb); print(' hr',hr); print(' hu',hu); print(' hrr',hrr)
    pg.click('#tbUndo'); pg.wait_for_timeout(1200)
    ok('then Undo again goes before the reset', H(pg)==hb)

    # menus and help don't make steps
    pg.click('#tbUndo') if not dis(pg)[0] else None
    pg.wait_for_timeout(1000); n0=dis(pg)
    pg.click('#helpBtn'); pg.keyboard.press('Escape'); pg.keyboard.press('h'); pg.keyboard.press('h'); pg.wait_for_timeout(1200)
    ok('help menu and H make no step', H(pg) and dis(pg)==n0, f'{n0}->{dis(pg)}')
    # typing in a text box keeps Ctrl+Z
    ok('desktop no errors', not errs, str(errs[:3]))
    # auto motion makes no steps
    pg,errs=page('#/polytope'); h0=H(pg); pg.wait_for_timeout(3000)
    ok('polytope turning on its own: no step', dis(pg)==[True,True] and H(pg)!=h0, str(dis(pg)))
    pg.mouse.move(640,400); pg.mouse.wheel(0,-400); pg.wait_for_timeout(1500)
    ok('polytope wheel: a step', dis(pg)[0]==False)
    # pasted link in the same explorer is a step
    pg,errs=page('#/complex')
    h0=H(pg); pg.evaluate("location.hash='#/complex/f=sin&v=0_0_4&cm=1&ac=p&pal=wheel'"); pg.wait_for_timeout(2000)
    pg.click('#tbUndo'); pg.wait_for_timeout(1500)
    ok('pasted link, Undo goes back', H(pg)==h0, H(pg)[-40:])
    # every explorer: wheel then Undo
    for x in X:
        pg.goto(B+'#/'+x); pg.wait_for_timeout(3500); pg.mouse.move(640,400); h0=H(pg)
        pg.mouse.wheel(0,-500); pg.wait_for_timeout(1500); h1=H(pg); d=dis(pg)
        pg.click('#tbUndo') if not d[0] else None; pg.wait_for_timeout(1500); h2=H(pg)
        print('   ', x, 'changed', h1!=h0, 'step', not d[0], 'back', h2==h0)
    ok('all 12 no errors', not errs, str(errs[:3]))
    # phone: the More row shows Undo / Redo, and fits
    pg,errs=page('', (390,844), True)
    pg.evaluate("document.getElementById('tbAll').click()"); pg.wait_for_timeout(400)
    r=pg.evaluate("['tbUndo','tbRedo','resetBtn','frameBtn'].map(i=>{const b=document.getElementById(i).getBoundingClientRect();return [i,Math.round(b.left),Math.round(b.right),Math.round(b.top),b.width>0]})")
    sw=pg.evaluate("document.documentElement.scrollWidth")
    ok('phone More row has Undo / Redo on screen', all(x[4] and x[1]>=0 and x[2]<=390 for x in r) and sw<=390, f'{r} sw={sw}')
    pg.screenshot(path=OUT('hist_phone.png'))
    ok('phone no errors', not errs, str(errs[:3]))
    br.close()
finish(res)
