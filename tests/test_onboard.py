import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT_URL, OUT, HERE, browser_args, finish
import json
from playwright.sync_api import sync_playwright
B=ROOT_URL+'index.html'
res=[]
def ok(name, cond, extra=''):
    res.append(cond); print(('PASS' if cond else 'FAIL'), name, extra, flush=True)
X='fractal polytope surface knot labyrinth foam complex attractor tiling wave draw life'.split()
with sync_playwright() as p:
    br=p.chromium.launch(**browser_args())
    def ctx_(store, vp=(1280,800), mobile=False):
        c=br.new_context(viewport={'width':vp[0],'height':vp[1]}, has_touch=mobile, is_mobile=mobile, accept_downloads=True)
        c.add_init_script("if(!sessionStorage.getItem('__init')){sessionStorage.setItem('__init','1');try{"+";".join(f"localStorage.setItem({json.dumps(k)},{json.dumps(v)})" for k,v in store.items())+"}catch(e){}}")
        return c
    def page(c, url):
        pg=c.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type=='error' and errs.append(m.text))
        pg.goto(B+url); pg.wait_for_function("document.querySelector('.explorer-stage canvas')", timeout=60000); pg.wait_for_timeout(1800); return pg, errs
    ls=lambda pg,k: pg.evaluate(f"localStorage.getItem('{k}')")
    has=lambda pg,s: pg.evaluate(f"!!document.querySelector('{s}')")
    disp=lambda pg,i: pg.evaluate(f"(()=>{{const e=document.getElementById('{i}');return !!e && getComputedStyle(e).display!=='none'}})()")
    new={'mathexplorer.ui':'new'}
    # --- U09 first visit: the welcome card, no tour, consent bar still up
    c=ctx_(new); pg,errs=page(c,'?analyticsTest'); pg.wait_for_selector('#xCard', timeout=40000)
    cb=pg.evaluate("(()=>{const b=document.getElementById('consentBar');return !!b&&!b.hidden})()")
    ok('first visit: welcome card, no tour, with the consent bar up', has(pg,'#xCard.welcome') and not has(pg,'#tour') and cb, f'card={has(pg,"#xCard.welcome")} tour={has(pg,"#tour")} consent={cb}')
    pg.screenshot(path=OUT('onb_welcome.png'))
    print('   ', pg.evaluate("[document.querySelector('#xCard .xcHi')?.textContent, document.getElementById('xcGo')?.textContent, document.getElementById('xcTour')?.textContent]"))
    h0=pg.evaluate("location.hash"); pg.click('#xcGo'); pg.wait_for_timeout(2500); h1=pg.evaluate("location.hash")
    ok('Dive in: card gone, dives, answer remembered', not has(pg,'#xCard') and h1!=h0 and ls(pg,'mathexplorer.tour')=='2' and ls(pg,'mathexplorer.card.fractal')=='1', f'moved={h1!=h0}')
    pg.reload(); pg.wait_for_timeout(3000)
    ok('reload: no card, no tour', not has(pg,'#xCard') and not has(pg,'#tour'))
    ok('no errors', not errs, str(errs[:3])); c.close()
    # Not now: remembered, hint under Help; consent denied doesn't block
    c=ctx_(new); pg,errs=page(c,'?analyticsTest'); pg.wait_for_selector('#xCard', timeout=40000)
    print('    consent buttons', pg.evaluate("[...document.querySelectorAll('#consentBar button')].map(b=>b.id+':'+b.textContent)"))
    pg.evaluate("(()=>{const b=[...document.querySelectorAll('#consentBar button')].find(x=>/no|deny|decline/i.test(x.textContent));(b||[...document.querySelectorAll('#consentBar button')].pop()).click()})()")
    pg.wait_for_timeout(300); still=has(pg,'#xCard')
    pg.click('#xcOk'); pg.wait_for_timeout(400)
    ok('consent denied does not block; Not now remembered, hint shown', still and not has(pg,'#xCard') and has(pg,'#tourHint') and ls(pg,'mathexplorer.tour')=='2', f'card after deny={still}')
    pg.goto(B+'?tourTest#/polytope'); pg.wait_for_timeout(3000)
    ok('next explorer: its own card, not the welcome', has(pg,'#xCard') and not has(pg,'#xCard.welcome'))
    c.close()
    # Take the tour from the card
    c=ctx_(new); pg,errs=page(c,'?tourTest'); pg.wait_for_selector('#xCard', timeout=40000); pg.click('#xcTour'); pg.wait_for_timeout(600)
    ok('Take the tour opens the tour', has(pg,'#tour') and not has(pg,'#xCard'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(400)
    ok('skip ends it, remembered', not has(pg,'#tour') and ls(pg,'mathexplorer.tour')=='2')
    c.close()
    # shared link: bar only, scene kept
    c=ctx_(new); pg,errs=page(c,'?tourTest#/complex/f=sin&v=0_0_4&cm=1&ac=p&pal=wheel'); pg.wait_for_timeout(1500)
    h=pg.evaluate("location.hash")
    ok('shared link: tour bar, no card, scene kept', has(pg,'#tourBar') and not has(pg,'#xCard') and 'f=sin' in h and 'v=0_0_4' in h, h)
    c.close()
    # every explorer's suggestion button works
    c=ctx_({'mathexplorer.ui':'new','mathexplorer.tour':'2','mathexplorer.consent':'denied'}); pg,errs=page(c,'?tourTest')
    for x in X:
        pg.evaluate(f"localStorage.removeItem('mathexplorer.card.{x}')")
        pg.goto(B+'?tourTest#/'+x); pg.wait_for_timeout(3000)
        lab=pg.evaluate("document.getElementById('xcGo')?.textContent"); h0=pg.evaluate("location.hash")
        if lab: pg.click('#xcGo'); pg.wait_for_timeout(1800)
        print('   ', x, repr(lab), 'changed', pg.evaluate("location.hash")!=h0, 'card gone', not has(pg,'#xCard'))
    ok('all 12 suggestions: no errors', not errs, str(errs[:3])); c.close()
    # --- U17 the shorter panel
    c=ctx_(new); pg,errs=page(c,'?tourTest'); pg.wait_for_selector('#xCard', timeout=40000); pg.click('#xcOk'); pg.wait_for_timeout(300)
    adv=['g-view','g-share','g-info','g-print','g-keys']; base_=['g-shapes','g-ctl','g-style','g-sound','g-learn']
    vis=lambda: {g:disp(pg,g) for g in base_+adv}
    v=vis(); bt=pg.evaluate("document.querySelector('.panelMore button')?.textContent"); nt=pg.evaluate("document.querySelector('.panelMore .note')?.textContent")
    ok('new visitor: short panel', ls(pg,'mathexplorer.panel')=='basic' and all(v[g] for g in base_) and not any(v[g] for g in adv), f'{bt!r} {nt!r}')
    with pg.expect_download(timeout=15000) as d:
        pg.click('#tbShare'); pg.click('#shSnap')
    ok('Share > Save picture works with its group hidden', d.value.suggested_filename.endswith('.png'), d.value.suggested_filename)
    pg.click('#helpBtn'); pg.click('#keysBtn'); pg.wait_for_timeout(500)
    ok('Help > Keyboard shortcuts shows its group for now', disp(pg,'g-keys') and ls(pg,'mathexplorer.panel')=='basic')
    pg.click('#helpBtn'); pg.click('#tourAgain'); pg.wait_for_timeout(400)
    found=False
    for i in range(40):
        t=pg.evaluate("document.getElementById('ttTitle')?.textContent||''")
        if 'Save' in t: found=disp(pg,'g-share'); break
        if not has(pg,'#tour'): break
        pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(250)
    ok('the tour reaches Save, share & record and shows it', found)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    ok('after the tour: short again (keys group was peeked, share not)', not disp(pg,'g-share'))
    pg.click('.panelMore button'); pg.wait_for_timeout(300); v=vis()
    ok('Show all settings: every group, remembered', all(v.values()) and ls(pg,'mathexplorer.panel')=='all', pg.evaluate("document.querySelector('.panelMore button').textContent"))
    pg.reload(); pg.wait_for_timeout(3000); ok('reload keeps all', all(vis().values()))
    ok('no errors', not errs, str(errs[:3])); c.close()
    # returning visitor starts on all
    c=ctx_({'mathexplorer.ui':'new','mathexplorer.tour':'2','mathexplorer.consent':'denied','mathexplorer.card.fractal':'1'}); pg,errs=page(c,'')
    ok('returning visitor: all settings', ls(pg,'mathexplorer.panel')=='all' and disp(pg,'g-keys')); c.close()
    # phone: Settings tab has the button, Shapes tab doesn't
    c=ctx_({'mathexplorer.ui':'new','mathexplorer.tour':'2','mathexplorer.consent':'denied','mathexplorer.card.fractal':'1','mathexplorer.panel':'basic'},(390,844),True); pg,errs=page(c,'')
    pg.click('.shTab[data-tab="settings"]'); pg.wait_for_timeout(500); s1=pg.evaluate("(()=>{const f=document.querySelector('.panelMore');return !!f&&f.offsetParent!==null})()")
    pg.evaluate("document.querySelector('.panelMore').scrollIntoView()"); pg.wait_for_timeout(300); pg.screenshot(path=OUT('onb_phone_settings.png'))
    pg.click('.shTab[data-tab="shapes"]'); pg.wait_for_timeout(500); s2=pg.evaluate("(()=>{const f=document.querySelector('.panelMore');return !!f&&f.offsetParent!==null})()")
    ok('phone: button on Settings, not on Shapes', s1 and not s2, f'{s1} {s2}')
    ok('phone no errors', not errs, str(errs[:3])); c.close()
    br.close()
finish(res)
