"""Render slides in Chrome and check the layout (the Guarai preview tool, trimmed for this deck).

Usage:
  python preview.py DECK_ROOT OUTDIR [slide_id ...] [--step N] [--t MS] [--scale S]
  --step N : show click steps with index <= N (current = N); default: none shown
  --t MS   : pause the animations MS milliseconds into the step (default: finished)
"""
import os
import sys

from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deckio  # noqa: E402

args = sys.argv[1:]
root, out = args[0], args[1]
step, tms, scale, ids = None, None, 0.5, []
i = 2
while i < len(args):
    a = args[i]
    if a in ('--step', '--t', '--scale'):
        v = args[i + 1]
        if a == '--step':
            step = int(v)
        elif a == '--t':
            tms = int(v)
        else:
            scale = float(v)
        i += 2
        continue
    ids.append(a)
    i += 1

os.makedirs(out, exist_ok=True)
deck, css, links, secs, notes = deckio.load(root, strict=False)
order = deck['order']
ids = ids or order
base = '''* { margin: 0 }
body { background: #444 }
body > section { width: 1920px !important; height: 1080px !important; overflow: hidden !important; box-sizing: border-box !important; position: relative; isolation: isolate; margin-bottom: 40px }
aside { display: none !important }
'''
page = f'<!doctype html><html><head><meta charset="utf-8">{links}<style>{base}</style><style>{css}</style></head><body>{"".join(secs)}</body></html>'
pp = os.path.join(out, '_page.html')
open(pp, 'w', encoding='utf-8').write(page)

CHECK = r'''
(step) => {
  const res = [];
  for (const sec of document.querySelectorAll('body > section')) {
    const idx = f => f.hasAttribute('data-fragment-index') ? parseInt(f.getAttribute('data-fragment-index')) : 999;
    for (const f of sec.querySelectorAll('.fragment')) {
      f.classList.remove('visible', 'current-fragment');
      if (step !== null && idx(f) <= step) { f.classList.add('visible'); if (idx(f) === step) f.classList.add('current-fragment'); }
    }
    const sr = sec.getBoundingClientRect();
    const issues = [];
    for (const el of sec.querySelectorAll('p, li, td, th, figcaption')) {
      if (el.closest('aside')) continue;
      if (el.scrollWidth > el.clientWidth + 2 && getComputedStyle(el).whiteSpace !== 'nowrap') issues.push('hoverflow ' + el.className + ': ' + el.textContent.slice(0, 40));
      const r = el.getBoundingClientRect();
      if (r.width === 0) continue;
      if (r.right > sr.right + 1 || r.bottom > sr.bottom + 1 || r.left < sr.left - 1 || r.top < sr.top - 1) issues.push('offcanvas ' + el.textContent.slice(0, 40));
      const fs = parseFloat(getComputedStyle(el).fontSize);
      if (fs < 17 && el.textContent.trim()) issues.push('small ' + fs + ': ' + el.textContent.slice(0, 30));
    }
    // map labels must not touch each other or a box
    const T = e => { const g = document.createRange(); g.selectNodeContents(e); return g.getBoundingClientRect(); };
    const labs = [...sec.querySelectorAll('.ep, .ml, .zl, .badge, .dg-t, .dg-k')].filter(e => e.getBoundingClientRect().width > 0);
    const boxes = [...sec.querySelectorAll('.rt')];
    const hit = (a, b, m) => a.left < b.right + m && a.right > b.left - m && a.top < b.bottom + m && a.bottom > b.top - m;
    for (let a = 0; a < labs.length; a++) {
      const ra = T(labs[a]);
      for (let b = a + 1; b < labs.length; b++) if (hit(ra, T(labs[b]), 2)) issues.push('label/label: ' + labs[a].textContent + ' | ' + labs[b].textContent);
      if (labs[a].classList.contains('badge')) continue;
      for (const bx of boxes) if (hit(ra, bx.getBoundingClientRect(), 4)) issues.push('label/box: ' + labs[a].textContent + ' | ' + bx.textContent.trim().slice(0, 25));
    }
    res.push({ id: sec.id, issues });
  }
  return res;
}
'''

with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome')
    pg = b.new_page(viewport={'width': 1920, 'height': 1080}, device_scale_factor=scale)
    pg.goto('file:///' + os.path.abspath(pp).replace('\\', '/'))
    pg.wait_for_load_state('networkidle')
    pg.evaluate('document.fonts.ready')
    print('Open Sans loaded:', pg.evaluate('document.fonts.check("600 30px \'Open Sans\'")'))
    res = pg.evaluate(CHECK, step)
    pg.wait_for_timeout(200)
    if tms is not None:
        pg.evaluate('(t) => { for (const a of document.getAnimations()) { a.pause(); a.currentTime = t; } }', tms)
    for r in res:
        if r['id'] in ids:
            print(r['id'], 'issues:', len(r['issues']))
            for iss in r['issues'][:40]:
                print('   ', iss)
    for sid in ids:
        el = pg.query_selector(f'section#{sid}')
        if not el:
            continue
        el.scroll_into_view_if_needed()
        pg.evaluate('(sid) => Promise.all([...document.getElementById(sid).querySelectorAll("img")].map(i => i.decode().catch(() => null)))', sid)
        pg.wait_for_timeout(150)
        suffix = '' if step is None else f'_s{step}'
        if tms is not None:
            suffix += f'_t{tms}'
        el.screenshot(path=os.path.join(out, f'{sid}{suffix}.png'), animations='disabled' if tms is None else 'allow')
    b.close()
print('done')
