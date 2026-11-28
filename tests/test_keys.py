import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT_URL, OUT, HERE, browser_args, finish
import sys, json
from playwright.sync_api import sync_playwright
B=ROOT_URL
res=[]
def ok(name, cond, extra=''):
    res.append(('PASS' if cond else 'FAIL', name, extra)); print(('PASS' if cond else 'FAIL'), name, extra, flush=True)
with sync_playwright() as p:
    br=p.chromium.launch(**browser_args())
    def page(url, vp=(1280,800), store=None, mobile=False):
        ctx=br.new_context(viewport={'width':vp[0],'height':vp[1]}, has_touch=mobile, is_mobile=mobile)
        if store: ctx.add_init_script("try{"+";".join(f"localStorage.setItem({json.dumps(k)},{json.dumps(v)})" for k,v in store.items())+"}catch(e){}")
        pg=ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type=='error' and errs.append(m.text))
        pg.goto(B+url); pg.wait_for_timeout(2500); return pg, errs
    base={'mathexplorer.ui':'new','mathexplorer.tour':'2','mathexplorer.consent':'denied'}
    # T01: shared link tour bar, unique ids, each button does its own thing
    pg,errs=page('index.html?tourTest#/fractal/'+'x', store={'mathexplorer.ui':'new','mathexplorer.consent':'denied'})
    pg.goto(B+'index.html?tourTest#/fractal/z=1'); pg.wait_for_timeout(2500)
    dup=pg.evaluate("(()=>{const c={};for(const e of document.querySelectorAll('[id]'))c[e.id]=(c[e.id]||0)+1;return Object.keys(c).filter(k=>c[k]>1)})()")
    bar=pg.evaluate("!!document.getElementById('tourBarGo')")
    ok('T01 no duplicate ids with tour bar', not dup, f'dups={dup} bar={bar}')
    if bar:
        pg.click('#tourBarGo'); pg.wait_for_timeout(500); ok('T01 tour bar Take the tour opens tour', pg.evaluate("!!document.getElementById('tour')"))
        # T04 tour keyboard: Tab cycles inside, Enter on Skip skips
        pg.keyboard.press('Enter'); pg.wait_for_timeout(300)   # focus is on Next -> step 2
        s=pg.evaluate("document.querySelector('.ttStep').textContent"); ok('T04 Enter on Next advances', s.startswith('2 '), s)
        pg.keyboard.press('Tab'); pg.keyboard.press('Tab'); pg.keyboard.press('Tab')
        inside=pg.evaluate("!!document.activeElement.closest('#tourTip')"); ok('T04 Tab stays inside tour card', inside, pg.evaluate("document.activeElement.id"))
        pg.focus('#ttBack'); pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
        s=pg.evaluate("document.querySelector('.ttStep').textContent"); ok('T04 Enter on Back goes back', s.startswith('1 '), s)
        pg.focus('#ttSkip'); pg.keyboard.press(' '); pg.wait_for_timeout(300)
        ok('T04 Space on Skip skips', not pg.evaluate("!!document.getElementById('tour')"))
    ok('T01 no errors', not errs, str(errs[:3]))
    # T02: Space on a focused button/checkbox is native, not pause
    pg,errs=page('index.html', store=base)
    pg.evaluate("document.querySelector('#g-style').open=true")
    paused0=pg.evaluate("[!document.getElementById('pausedTag').hidden, document.getElementById('tbPlay').getAttribute('aria-label')]")
    # focus a checkbox in the panel via keyboard focus (no mouse)
    pg.evaluate("window.__dp=[];window.addEventListener('keydown',e=>{if(e.key===' ')__dp.push(e.defaultPrevented)})")
    used=lambda: pg.evaluate("__dp[__dp.length-1]")
    cb=pg.evaluate("(()=>{const c=document.getElementById('invertY');c.closest('details').open=true;c.focus();return [c.id,c.checked]})()")
    if cb:
        pg.keyboard.press(' '); pg.wait_for_timeout(300)
        after=pg.evaluate(f"document.getElementById({json.dumps(cb[0])}).checked"); p1=pg.evaluate("[!document.getElementById('pausedTag').hidden, document.getElementById('tbPlay').getAttribute('aria-label')]")
        ok('T02 Space ticks focused checkbox, shell leaves it', after!=cb[1] and used()==False, f'{cb} -> {after}, paused {paused0}->{p1}')
        pg.keyboard.press(' ')  # put it back
    # summary: Space toggles the group
    st=pg.evaluate("(()=>{const s=document.querySelector('#g-keys > summary');s.focus();return s.parentElement.open})()")
    pg.keyboard.press(' '); pg.wait_for_timeout(200)
    ok('T02 Space toggles focused summary', pg.evaluate("document.querySelector('#g-keys').open")!=st)
    # body focus: Space pauses
    pg.evaluate("document.activeElement.blur()"); p0=pg.evaluate("[!document.getElementById('pausedTag').hidden, document.getElementById('tbPlay').getAttribute('aria-label')]")
    pg.keyboard.press(' '); pg.wait_for_timeout(400); p1=pg.evaluate("[!document.getElementById('pausedTag').hidden, document.getElementById('tbPlay').getAttribute('aria-label')]")
    ok('T02 Space on page toggles pause', p0!=p1, f'{p0}->{p1}')
    if p1!=p0: pg.keyboard.press(' ')
    # mouse click a toolbar button, then Space still pauses (focus let go)
    pg.click('#resetBtn'); pg.wait_for_timeout(300); p0=pg.evaluate("[!document.getElementById('pausedTag').hidden, document.getElementById('tbPlay').getAttribute('aria-label')]")
    pg.keyboard.press(' '); pg.wait_for_timeout(400); p1=pg.evaluate("[!document.getElementById('pausedTag').hidden, document.getElementById('tbPlay').getAttribute('aria-label')]")
    ok('T03 after a mouse click Space still goes to the explorer', used()==True, pg.evaluate("document.activeElement.tagName"))
    if p1!=p0: pg.keyboard.press(' ')
    # radio arrows: native
    r=pg.evaluate("(()=>{const r=[...document.querySelectorAll('#panel input[type=radio]')].find(x=>x.offsetParent);if(!r)return null;r.focus();return r.name})()")
    # T09 help menu: keyboard open, arrows, Escape returns focus
    pg.focus('#helpBtn'); pg.keyboard.press('Enter'); pg.wait_for_timeout(200)
    a1=pg.evaluate("document.activeElement.id"); pg.keyboard.press('ArrowDown'); a2=pg.evaluate("document.activeElement.id"); pg.keyboard.press('End'); a3=pg.evaluate("document.activeElement.id")
    pg.keyboard.press('Escape'); a4=pg.evaluate("document.activeElement.id"); hid=pg.evaluate("document.getElementById('helpMenu').hidden")
    ok('T09 Help menu keyboard', a1=='tourAgain' and a2!=a1 and a3!=a2 and a4=='helpBtn' and hid, f'{a1},{a2},{a3},{a4},{hid}')
    # music and share menus
    for btn,menu in (('musicBtn','musicMenu'),('tbShare','shareMenu')):
        pg.evaluate(f"(()=>{{const g=document.getElementById('{btn}').closest('.tbGroup');g.classList.remove('folded')}})()")
        pg.focus('#'+btn); pg.keyboard.press('Enter'); pg.wait_for_timeout(200)
        a1=pg.evaluate("document.activeElement.getAttribute('role')"); pg.keyboard.press('ArrowDown'); a2=pg.evaluate("document.activeElement.textContent.trim()")
        pg.keyboard.press('Escape'); a3=pg.evaluate("document.activeElement.id"); hid=pg.evaluate(f"document.getElementById('{menu}').hidden")
        ok(f'T09 {menu} keyboard', a1=='menuitem' and a3==btn and hid, f'{a1},{a2},{a3},{hid}')
    # explorer list
    pg.focus('#xBtn'); pg.keyboard.press('Enter'); pg.wait_for_timeout(200)
    a1=pg.evaluate("document.activeElement.dataset.explorer"); pg.keyboard.press('ArrowDown'); a2=pg.evaluate("document.activeElement.dataset.explorer")
    cur=pg.evaluate("document.querySelector('#xList a[aria-current=page]')?.dataset.explorer")
    held=pg.evaluate("0")
    pg.keyboard.press('Escape'); a3=pg.evaluate("document.activeElement.id")
    ok('T09 explorer list arrows + aria-current', a1=='fractal' and a2 and a2!='fractal' and cur=='fractal' and a3=='xBtn', f'{a1},{a2},{cur},{a3}')
    # report dialog: focus in, Tab trapped, Escape closes and restores, background keys off
    pg.evaluate("document.getElementById('helpBtn').focus()"); pg.keyboard.press('Enter'); pg.wait_for_timeout(150)
    pg.focus('#reportBtn'); pg.keyboard.press('Enter'); pg.wait_for_timeout(400)
    a1=pg.evaluate("document.activeElement.id"); inert=pg.evaluate("document.getElementById('app').inert")
    for _ in range(12): pg.keyboard.press('Tab')
    inside=pg.evaluate("!!document.activeElement.closest('#reportForm')")
    pg.focus('#rpView'); v0=pg.evaluate("document.getElementById('rpView').checked"); p0=pg.evaluate("[!document.getElementById('pausedTag').hidden, document.getElementById('tbPlay').getAttribute('aria-label')]")
    pg.keyboard.press(' '); v1=pg.evaluate("document.getElementById('rpView').checked"); p1=pg.evaluate("[!document.getElementById('pausedTag').hidden, document.getElementById('tbPlay').getAttribute('aria-label')]")
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    a2=pg.evaluate("document.activeElement.id"); hid=pg.evaluate("document.getElementById('reportForm').hidden"); inert2=pg.evaluate("document.getElementById('app').inert")
    ok('T09 Report dialog', a1=='rpWhat' and inert and inside and v1!=v0 and p0==p1 and hid and not inert2 and a2=='helpBtn', f'{a1},{inert},{inside},{v0}->{v1},{p0}->{p1},{a2},{hid},{inert2}')
    # privacy
    pg.evaluate("document.getElementById('helpBtn').focus()"); pg.keyboard.press('Enter'); pg.wait_for_timeout(150)
    pg.focus('#privacyBtn'); pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
    a1=pg.evaluate("document.activeElement.id"); pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    a2=pg.evaluate("document.activeElement.id"); hid=pg.evaluate("document.getElementById('privacyNote').hidden")
    ok('T09 Privacy dialog', a1=='pvClose' and hid and a2=='helpBtn', f'{a1},{a2},{hid}')
    # driving keys still work on the page
    pg.evaluate("document.activeElement.blur()")
    v0=pg.evaluate("location.hash"); pg.keyboard.down('ArrowRight'); pg.wait_for_timeout(700); pg.keyboard.up('ArrowRight'); pg.wait_for_timeout(1500); v1=pg.evaluate("location.hash")
    ok('T02 arrows still drive on the page', v0!=v1, f'{v0[:40]} -> {v1[:40]}')
    ok('T02/T09 no errors', not errs, str(errs[:3]))
    # toolbar buttons still work (synthetic keys) while a panel control has keyboard focus
    pg.evaluate("(()=>{const c=[...document.querySelectorAll('#panel input[type=checkbox]')].find(x=>x.offsetParent);c&&c.focus()})()")
    p0=pg.evaluate("[!document.getElementById('pausedTag').hidden, document.getElementById('tbPlay').getAttribute('aria-label')]"); pg.evaluate("document.getElementById('tbPlay').click()"); pg.wait_for_timeout(400); p1=pg.evaluate("[!document.getElementById('pausedTag').hidden, document.getElementById('tbPlay').getAttribute('aria-label')]")
    ok('T03 toolbar Play works while a control has focus', p0!=p1, f'{p0}->{p1}')   # Play is a Space key, or Fractals' Stop run directly: either way the state changes
    br.close()
finish([r[0]=='PASS' for r in res])
