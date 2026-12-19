"""Replay click steps of one slide with real timing and save frames.
Usage: python replay.py PAGE_HTML SLIDE_ID STEPS(comma) WAIT_MS OUTDIR"""
import os
import sys

from playwright.sync_api import sync_playwright

page_html, sid, steps, wait_ms, out = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(',')], int(sys.argv[4]), sys.argv[5]
os.makedirs(out, exist_ok=True)
JS_RESET = """(sid) => { const s = document.getElementById(sid); for (const f of s.querySelectorAll('.fragment')) f.classList.remove('visible','current-fragment'); }"""
JS_STEP = """([sid, k]) => { const s = document.getElementById(sid);
  for (const f of s.querySelectorAll('.fragment')) { f.classList.remove('current-fragment');
    const i = parseInt(f.getAttribute('data-fragment-index') || '999');
    if (i === k) { f.classList.add('visible'); f.classList.add('current-fragment'); } } }"""
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome')
    pg = b.new_page(viewport={'width': 1920, 'height': 1080}, device_scale_factor=0.5)
    pg.goto('file:///' + os.path.abspath(page_html).replace('\\', '/'))
    pg.wait_for_load_state('networkidle')
    el = pg.query_selector('section#' + sid)
    el.scroll_into_view_if_needed()
    pg.evaluate(JS_RESET, sid)
    pg.wait_for_timeout(300)
    for k in range(1, max(steps) + 1):
        pg.evaluate(JS_STEP, [sid, k])
        if k in steps:
            pg.wait_for_timeout(wait_ms)
            el.screenshot(path=os.path.join(out, f'{sid}_click{k}_{wait_ms}ms.png'))
        pg.wait_for_timeout(1300)
    el.screenshot(path=os.path.join(out, f'{sid}_after.png'))
    b.close()
print('ok')
