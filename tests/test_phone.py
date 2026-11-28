"""Phones: the player and the More row each fit on one line in all 12 explorers from 320 px up, nothing pushes the page
sideways (card and full frames, More open and shut), the legend isn't covered by the open More row, explorer cards say
"Tap the picture", and the tour's highlight lands on screen at every step. Widths: MX_WIDTHS=320,360 (default 320,360,390,412)."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT_URL, OUT, browser_args, finish
from playwright.sync_api import sync_playwright
B = ROOT_URL + 'index.html'
X = 'fractal polytope surface knot labyrinth foam complex attractor tiling wave draw life'.split()
W = [int(w) for w in os.environ.get('MX_WIDTHS', '320,360,390,412').split(',')]
store = {'mathexplorer.ui': 'new', 'mathexplorer.tour': '2', 'mathexplorer.consent': 'denied', 'mathexplorer.panel': 'all'}
for x in X: store['mathexplorer.card.' + x] = '1'
init = "try{" + ";".join(f"localStorage.setItem({json.dumps(k)},{json.dumps(v)})" for k, v in store.items()) + "}catch(e){}"
res = []
def ok(name, cond, extra=''):
    res.append(cond); print(('PASS' if cond else 'FAIL'), name, extra, flush=True)
ROW = """(()=>{const sb=document.getElementById('stageBtns'), pl=sb.querySelector('.tbPlayer').getBoundingClientRect();
  const top=[...sb.querySelectorAll('.ibtn')].filter(b=>b.offsetParent&&!b.closest('.tbPlayer')&&b.getBoundingClientRect().bottom<=pl.top+1);
  const pr=[...sb.querySelectorAll('.ibtn')].filter(b=>b.offsetParent&&!top.includes(b));
  const sbr=sb.getBoundingClientRect();
  const over=[...document.querySelectorAll('.legend, .hint')].filter(e=>e.offsetParent).some(e=>{const q=e.getBoundingClientRect();return q.height>0&&q.bottom>sbr.top&&q.top<sbr.bottom});
  const lines=bs=>{const c=bs.map(b=>{const q=b.getBoundingClientRect();return (q.top+q.bottom)/2}).sort((a,b)=>a-b);let n=c.length?1:0;for(let i=1;i<c.length;i++)if(c[i]-c[i-1]>12)n++;return n};   /* lines of buttons, by their middles */
  return {top:lines(top), player:lines(pr), over}})()"""
OVF = """(()=>{const W=innerWidth;return [...document.querySelectorAll('body *')].filter(e=>e.offsetParent||e.tagName==='CANVAS').map(e=>[e,e.getBoundingClientRect()]).filter(([e,r])=>r.width>0&&(r.right>W+0.5||r.left<-0.5)).slice(0,5).map(([e,r])=>(e.id||e.className||e.tagName)+' '+Math.round(r.left)+'..'+Math.round(r.right))})()"""
with sync_playwright() as p:
    br = p.chromium.launch(**browser_args())
    for w in W:
        c = br.new_context(viewport={'width': w, 'height': 800}, has_touch=True, is_mobile=True); c.add_init_script(init)
        pg = c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); bad = []
        for x in X:
            pg.goto(B + '#/' + x); pg.wait_for_function("document.querySelector('.explorer-stage canvas')", timeout=60000); pg.wait_for_timeout(2000)
            if pg.evaluate("document.getElementById('stageBtns').classList.contains('allOpen')"): pg.click('#tbAll'); pg.wait_for_timeout(300)
            o = pg.evaluate(OVF)
            if o: bad.append(f'{x} shut: past the edge {o}')
            pg.click('#tbAll'); pg.wait_for_timeout(400); r = pg.evaluate(ROW); o = pg.evaluate(OVF)
            if r['top'] != 1 or r['player'] != 1: bad.append(f'{x} open: rows {r}')
            if r['over']: bad.append(f'{x} open: legend covered')
            if o: bad.append(f'{x} open: past the edge {o}')
            if x == 'fractal': pg.screenshot(path=OUT(f'phone_more_{w}.png'))
        ok(f'{w}px: both rows on one line, nothing past the edge, legend clear (12 explorers)', not bad, '; '.join(bad[:4]))
        ok(f'{w}px: no errors', not errs, str(errs[:3])); c.close()
        # the full-width frame too, on Fractals (the most buttons)
        c = br.new_context(viewport={'width': w, 'height': 800}, has_touch=True, is_mobile=True); c.add_init_script(init)
        pg = c.new_page(); pg.goto(B + '?frame=full'); pg.wait_for_function("document.querySelector('.explorer-stage canvas')", timeout=60000); pg.wait_for_timeout(2000)
        o1 = pg.evaluate(OVF); pg.click('#tbAll'); pg.wait_for_timeout(400); o2 = pg.evaluate(OVF); r = pg.evaluate(ROW)
        ok(f'{w}px full frame: fits, shut and open', not o1 and not o2 and r['top'] == 1 and not r['over'], f'{o1} {o2} {r}'); c.close()
    # a first visit on a phone: the card's wording and the tour
    for w, x in [(360, 'fractal'), (320, 'surface')]:
        c = br.new_context(viewport={'width': w, 'height': 780}, has_touch=True, is_mobile=True)
        c.add_init_script("if(!sessionStorage.getItem('i')){sessionStorage.setItem('i','1');localStorage.setItem('mathexplorer.ui','new')}")
        pg = c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(B + '?tourTest#/' + x); pg.wait_for_selector('#xCard', timeout=60000)
        t = pg.evaluate("document.querySelector('#xCard .xcDo span').textContent")
        ok(f'{w}px {x}: the card says Tap the picture', t.startswith('Tap the picture'), t)
        pg.click('#xcTour'); pg.wait_for_timeout(600); off = []; n = 0
        for i in range(45):
            if not pg.evaluate("!!document.getElementById('tour')"): break
            n += 1
            r = pg.evaluate("""(()=>{const t=document.getElementById('ttTitle')?.textContent||'';const h=document.getElementById('tourSpot');
               if(!h) return [t,'none'];const q=h.getBoundingClientRect();return [t, q.width>4&&q.left>=-2&&q.right<=innerWidth+2&&q.top>=-2&&q.bottom<=innerHeight+2?'ok':'off']})()""")
            if r[1] != 'ok': off.append(r)
            pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(350)
        ok(f'{w}px {x}: tour of {n} steps, every highlight on screen', n > 10 and not off, str(off[:4]))
        ok(f'{w}px {x}: tour no errors', not errs, str(errs[:3])); c.close()
    br.close()
finish(res)
