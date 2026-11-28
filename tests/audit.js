(() => {
  const txt = e => (e ? (e.textContent || '').replace(/\s+/g, ' ').trim() : '');
  const name = el => {
    if (el.getAttribute('aria-label')) return el.getAttribute('aria-label');
    const lb = el.getAttribute('aria-labelledby'); if (lb) return lb.split(/\s+/).map(i => txt(document.getElementById(i))).join(' ').trim();
    if (el.labels && el.labels.length) return [...el.labels].map(txt).join(' ').trim();
    if (/^(BUTTON|A|SUMMARY|OPTION)$/.test(el.tagName)) { const t = txt(el); if (t) return t; }
    if (el.title) return el.title; if (el.placeholder) return el.placeholder;
    return '';
  };
  const P = document.getElementById('panel'), out = { unnamed: [], weak: [], unstated: [], noValue: [], dups: [] };
  const sel = 'input:not([type=hidden]), select, textarea, button, [role=button], [role=radio], [role=tab], [tabindex]:not([tabindex="-1"]), canvas[tabindex]';
  for (const el of P.querySelectorAll(sel)) {
    const n = name(el), id = el.id || (el.className + '').slice(0, 30), where = (el.closest('details.grp') || {}).id || '?';
    if (!n) out.unnamed.push(where + ':' + el.tagName.toLowerCase() + (el.type ? '[' + el.type + ']' : '') + '#' + id + ' «' + txt(el.parentElement).slice(0, 40) + '»');
    else if (n.length <= 2 && el.tagName === 'BUTTON') out.weak.push(where + ':#' + id + ' «' + n + '»');
    if (el.tagName === 'BUTTON' && el.parentElement && [...el.parentElement.children].some(b => b.tagName === 'BUTTON' && b.classList.contains('on')) && !el.hasAttribute('aria-pressed') && !el.hasAttribute('aria-checked') && !el.hasAttribute('aria-selected')) out.unstated.push(where + ':' + (el.closest('[id]') || {}).id + '>' + n.slice(0, 20));
    if (el.type === 'range') { const row = el.closest('.row'); let l = null; for (let p = el.previousElementSibling; p; p = p.previousElementSibling) if (p.matches('.lbl')) { l = p; break; }
      const o2 = (row && row.querySelector('output')) || (el.id && document.getElementById(el.id + 'o')) || (l && l.querySelector('b'));
      if (o2 && txt(o2) && el.getAttribute('aria-valuetext') !== txt(o2)) out.noValue.push(where + ':#' + id + ' ' + el.getAttribute('aria-valuetext') + ' vs ' + txt(o2)); }
  }
  for (const b of P.querySelectorAll('button.on')) { const g = b.parentElement, bs = [...g.children].filter(x => x.tagName === 'BUTTON'); if (bs.length > 1 && !name(g)) out.unnamed.push('group#' + (g.id || g.className)); }
  const c = {}; for (const e of document.querySelectorAll('[id]')) c[e.id] = (c[e.id] || 0) + 1;
  out.dups = Object.keys(c).filter(k => c[k] > 1);
  return out;
})()
