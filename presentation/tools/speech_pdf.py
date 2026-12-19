"""The speech as a plain white A4 PDF: one short heading per slide, then what to say.

[click] in a note becomes a small grey (click) where the next animation starts.
Usage: python speech_pdf.py DECK_ROOT OUT_PDF
"""
import html
import os
import re
import sys

from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deckio  # noqa: E402

root, out = sys.argv[1], sys.argv[2]
deck, css, links, secs, notes = deckio.load(root)
NAMES = {'cover': 'Opening', 'close': 'Closing'}
WPM = 140


def title_of(sid, sec):
    if sid in NAMES:
        return NAMES[sid]
    m = re.search(r'<h2 class="t">(.*?)</h2>', sec) or re.search(r'<p class="dg-t">(.*?)</p>', sec)
    return html.unescape(re.sub(r'<[^>]+>', '', m.group(1))).strip() if m else sid.title()


main = deck['order'][:deck['order'].index(deck['main_end']) + 1]
parts, words, clicks = [], 0, 0
for k, (sid, sec, note) in enumerate(zip(deck['order'], secs, notes)):
    if sid not in main:
        continue
    note = deckio.clean_note(note)
    words += len(note.replace('[click]', '').split())
    clicks += note.count('[click]')
    paras = [html.escape(x.strip()) for x in note.split('[click]')]   # every click starts a new paragraph
    body = f'<p>{paras[0]}</p>' + ''.join(f'<p><span class="ck">(click)</span> {x}</p>' for x in paras[1:])
    parts.append(f'<h2><span class="n">{k + 1}</span>{html.escape(title_of(sid, sec))}</h2>{body}')
minutes = words / WPM + clicks * 2 / 60
lo, hi = int(minutes), int(minutes) + 1
length = f'about {round(minutes)} minutes' if abs(minutes - round(minutes)) < 0.25 else f'{lo} to {hi} minutes'

page = f'''<!doctype html><html><head><meta charset="utf-8"><title>Speech, Two Companies, One ISP</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Open+Sans:wght@400;600&display=swap">
<style>
@page {{ size: A4; margin: 24mm 24mm 22mm; }}
html, body {{ background: #FFFFFF; }}
body {{ margin: 0; font-family: "Open Sans", Arial, sans-serif; font-size: 12pt; line-height: 1.62; color: #111111; }}
h1 {{ margin: 0; font-size: 20pt; font-weight: 600; line-height: 1.25; }}
.meta {{ margin: 6pt 0 22pt; font-size: 10.5pt; color: #555555; }}
h2 {{ margin: 18pt 0 4pt; font-size: 12.5pt; font-weight: 600; break-after: avoid; }}
h2 .n {{ display: inline-block; min-width: 24pt; color: #888888; font-weight: 400; }}
p {{ margin: 0; orphans: 3; widows: 3; }}\np + p {{ margin-top: 5pt; }}
.ck {{ color: #8A8A8A; font-style: italic; font-size: 10.5pt; }}
</style></head><body>
<h1>Two Companies, One ISP</h1>
<p class="meta">Speech for the IT24.1 final project, Emin Bakhishli, 240104003. Spoken at an easy pace it takes {length}.</p>
{"".join(parts)}
</body></html>'''

tmp = os.path.splitext(os.path.abspath(out))[0] + '.html'
open(tmp, 'w', encoding='utf-8').write(page)
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome')
    pg = b.new_page()
    pg.goto('file:///' + tmp.replace('\\', '/'))
    pg.wait_for_load_state('networkidle')
    pg.evaluate('document.fonts.ready')
    print('Open Sans loaded:', pg.evaluate("document.fonts.check('12pt \"Open Sans\"')"))
    pg.pdf(path=out, format='A4', print_background=True, prefer_css_page_size=True)
    b.close()
os.remove(tmp)
print(f'{words} words, {clicks} clicks, {minutes:.1f} min at {WPM} wpm; saved {out}')
