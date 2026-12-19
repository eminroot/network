"""Animated PPTX from the HTML deck (adapted from the Guarai build).

Every slide is one picture. On the map slides each click step is a set of transparent pictures
with native PowerPoint animations: the chip that names the test fades in, a dot runs along the
packet's path, tags (PAT, GRE, the drop) fade in when the dot passes them, then the result.
The next chip clears the previous test. On the explainer slides there is no chip, so every step
stays, and a dot with class "stay" waits where it arrived until the next dot leaves from there.
Fragments with data-fragment-index="0" start with the slide (the cover dot). Speaker notes come
from each slide's <aside>.

Usage: python build_anim_pptx.py DECK_ROOT OUT_PPTX WORKDIR
"""
import os
import re
import sys

from lxml import etree
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
from pptx import Presentation
from pptx.util import Emu

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deckio  # noqa: E402

root, out_pptx, work = sys.argv[1:4]
os.makedirs(work, exist_ok=True)
EMU = 6350          # per CSS px on a 1920 x 1080 slide
SCALE = 1.5         # device pixels per CSS px in the pictures
PAD = 14            # room around a fragment for its shadow or halo

deck, css, links, secs, notes = deckio.load(root)
base = '''* { margin: 0 }
html, body { background: #FCFCFD }
body > section { width: 1920px !important; height: 1080px !important; overflow: hidden !important; box-sizing: border-box !important; position: relative; isolation: isolate }
aside { display: none !important }
* { animation: none !important; transition: none !important }
.chip.fragment { transform: none !important }
'''
page = f'<!doctype html><html><head><meta charset="utf-8">{links}<style>{css}</style><style>{base}</style></head><body>{"".join(secs)}</body></html>'
pp = os.path.join(work, 'anim.html')
open(pp, 'w', encoding='utf-8').write(page)

SHOW = '''([sid, num]) => {
  for (const s of document.querySelectorAll('body > section')) s.style.display = (s.id === sid) ? '' : 'none';
  document.getElementById(sid).style.counterSet = 'page ' + num;   // the hidden slides no longer count
  window.scrollTo(0, 0);
  return Promise.all([...document.getElementById(sid).querySelectorAll('img')].map(i => i.decode().catch(() => null)));
}'''
META = '''(sid) => {
  const sec = document.getElementById(sid); const sr = sec.getBoundingClientRect();
  return [...sec.querySelectorAll('.fragment')].map((f, n) => {
    const r = f.getBoundingClientRect();
    return { n, idx: parseInt(f.getAttribute('data-fragment-index') || '999'), cls: f.getAttribute('class'),
      x: r.left - sr.left, y: r.top - sr.top, w: r.width, h: r.height,
      delay: f.dataset.delay || '', dur: f.dataset.dur || '', opath: f.style.offsetPath || '' };
  });
}'''
ISOLATE = '''([sid, n]) => {
  document.documentElement.style.background = 'transparent'; document.body.style.background = 'transparent';
  const sec = document.getElementById(sid); sec.style.background = 'transparent';
  for (const c of sec.children) c.style.visibility = 'hidden';
  const frs = [...sec.querySelectorAll('.fragment')];
  frs.forEach(f => { f.classList.remove('visible', 'current-fragment'); f.style.visibility = 'hidden'; });
  const t = frs[n]; t.classList.add('visible', 'current-fragment');
  t.style.visibility = 'visible';
  return true;
}'''

slides = []
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome')
    pg = b.new_page(viewport={'width': 1920, 'height': 1080}, device_scale_factor=SCALE)
    url = 'file:///' + os.path.abspath(pp).replace('\\', '/')
    for i, sid in enumerate(deck['order']):
        pg.goto(url)
        pg.wait_for_load_state('networkidle')
        pg.evaluate('document.fonts.ready')
        pg.evaluate(SHOW, [sid, i + 1])
        pg.wait_for_timeout(150)
        bg = os.path.join(work, f'{i + 1:02d}_{sid}_bg.png')
        pg.screenshot(path=bg, clip={'x': 0, 'y': 0, 'width': 1920, 'height': 1080})
        frags = pg.evaluate(META, sid)
        for f in frags:
            if 'pk' in f['cls'].split():
                continue
            pg.evaluate(ISOLATE, [sid, f['n']])
            x0, y0 = max(0, f['x'] - PAD), max(0, f['y'] - PAD)
            x1, y1 = min(1920, f['x'] + f['w'] + PAD), min(1080, f['y'] + f['h'] + PAD)
            f['box'] = (x0, y0, x1 - x0, y1 - y0)
            fp = os.path.join(work, f'{i + 1:02d}_{sid}_f{f["n"]:03d}.png')
            pg.screenshot(path=fp, clip={'x': x0, 'y': y0, 'width': x1 - x0, 'height': y1 - y0}, omit_background=True)
            f['png'] = fp
        slides.append({'sid': sid, 'bg': bg, 'frags': frags})
        print(sid, len(frags), 'fragments')
    b.close()


def dot_png(name, rgb):
    """The packet dot of the CSS (.pk): 26 px with a 9 px halo, drawn at 4x."""
    p = os.path.join(work, name)
    im = Image.new('RGBA', (176, 176), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.ellipse((0, 0, 175, 175), fill=rgb + (52,))
    dr.ellipse((36, 36, 139, 139), fill=rgb + (255,))
    im.save(p)
    return p


DOT = {'pk': dot_png('dot_blue.png', (47, 91, 234)), 'pk-o': dot_png('dot_orange.png', (249, 115, 22))}
DOT_PX = 44


def pts_of(d):
    toks = re.findall(r'[MLHVZmlhvz]|-?\d+(?:\.\d+)?', d)
    pts, cur, cmd, i = [], [0.0, 0.0], None, 0
    while i < len(toks):
        t = toks[i]
        if t.isalpha():
            cmd = t
            i += 1
            continue
        if cmd in ('M', 'L'):
            cur = [float(toks[i]), float(toks[i + 1])]
            i += 2
        elif cmd == 'H':
            cur = [float(t), cur[1]]
            i += 1
        elif cmd == 'V':
            cur = [cur[0], float(t)]
            i += 1
        else:
            i += 1
            continue
        pts.append(tuple(cur))
    return pts


def num(v, default):
    v = (v or '').strip().rstrip('ms')
    return int(round(float(v))) if v else default


class Tm:
    def __init__(self):
        self.n = 2

    def nid(self):
        self.n += 1
        return self.n


def set_vis(tm, spid, val, delay=0):
    return (f'<p:set><p:cBhvr><p:cTn id="{tm.nid()}" dur="1" fill="hold"><p:stCondLst><p:cond delay="{delay}"/></p:stCondLst></p:cTn>'
            f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr>'
            f'<p:to><p:strVal val="{val}"/></p:to></p:set>')


def effect(tm, kind, spid, node, delay, dur=500, path=None):
    if kind == 'fade':
        head = 'presetID="10" presetClass="entr" presetSubtype="0" grpId="0"'
        body = set_vis(tm, spid, 'visible') + (f'<p:animEffect transition="in" filter="fade"><p:cBhvr><p:cTn id="{tm.nid()}" dur="{dur}"/>'
                                                f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr></p:animEffect>')
    elif kind == 'out':
        head = 'presetID="10" presetClass="exit" presetSubtype="0" grpId="1"'
        body = (f'<p:animEffect transition="out" filter="fade"><p:cBhvr><p:cTn id="{tm.nid()}" dur="{dur}"/>'
                f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr></p:animEffect>') + set_vis(tm, spid, 'hidden', max(dur - 1, 0))
    elif kind == 'move':   # linear, like the CSS dots, so the tags appear just as the dot passes them
        head = 'presetID="0" presetClass="entr" presetSubtype="0" grpId="0"'
        body = set_vis(tm, spid, 'visible') + (f'<p:animMotion origin="layout" path="{path}" pathEditMode="relative"><p:cBhvr from="" to="">'
                                                f'<p:cTn id="{tm.nid()}" dur="{dur}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>'
                                                f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl><p:attrNameLst><p:attrName>ppt_x</p:attrName><p:attrName>ppt_y</p:attrName></p:attrNameLst></p:cBhvr></p:animMotion>')
    else:
        raise ValueError(kind)
    cid = tm.nid()
    return (f'<p:par><p:cTn id="{cid}" {head} fill="hold" nodeType="{node}"><p:stCondLst><p:cond delay="{delay}"/></p:stCondLst>'
            f'<p:childTnLst>{body}</p:childTnLst></p:cTn></p:par>')


def wrap(tm, effs, auto=False):
    c1, c2 = tm.nid(), tm.nid()
    start = '<p:cond delay="indefinite"/><p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond>' if auto else '<p:cond delay="indefinite"/>'
    return (f'<p:par><p:cTn id="{c1}" fill="hold"><p:stCondLst>{start}</p:stCondLst><p:childTnLst>'
            f'<p:par><p:cTn id="{c2}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>{"".join(effs)}'
            f'</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par>')


P = 'http://schemas.openxmlformats.org/presentationml/2006/main'
NS = f'xmlns:p="{P}" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
FADE = f'<p:transition xmlns:p="{P}" spd="med"><p:fade/></p:transition>'


def add_transition(slide):
    """After cSld/clrMapOvr and before timing, where the schema wants it."""
    sld = slide._element
    anchor = sld.find(f'{{{P}}}clrMapOvr')
    if anchor is None:
        anchor = sld.find(f'{{{P}}}cSld')
    anchor.addnext(etree.fromstring(FADE))


prs = Presentation()
prs.slide_width = Emu(1920 * EMU)
prs.slide_height = Emu(1080 * EMU)
blank = prs.slide_layouts[6]
report = []
for s, note in zip(slides, notes):
    sl = prs.slides.add_slide(blank)
    sl.shapes.add_picture(s['bg'], 0, 0, width=prs.slide_width, height=prs.slide_height)
    if note:
        sl.notes_slide.notes_text_frame.text = deckio.clean_note(note)
    add_transition(sl)
    frs = s['frags']
    if not frs:
        continue
    for f in frs:
        cl = f['cls'].split()
        if 'pk' in cl:
            m = re.search(r"path\(['\"]?(.*?)['\"]?\)", f['opath'])
            f['pts'] = pts_of(m.group(1))
            (px, py) = f['pts'][0]
            pic = sl.shapes.add_picture(DOT['pk-o' if 'pk-o' in cl else 'pk'], Emu(int(round((px - DOT_PX / 2) * EMU))),
                                        Emu(int(round((py - DOT_PX / 2) * EMU))), width=Emu(DOT_PX * EMU), height=Emu(DOT_PX * EMU))
        else:
            x, y, w, h = f['box']
            pic = sl.shapes.add_picture(f['png'], Emu(int(round(x * EMU))), Emu(int(round(y * EMU))),
                                        width=Emu(int(round(w * EMU))), height=Emu(int(round(h * EMU))))
        pic.name = f'{s["sid"]} step {f["idx"]} {cl[0]}'
        f['spid'] = pic.shape_id
    tm = Tm()
    groups = sorted(set(f['idx'] for f in frs))
    clicks, prev, stays = [], None, []
    for k in groups:
        g = [f for f in frs if f['idx'] == k]
        auto = k == 0
        effs = []
        for j, f in enumerate(g):
            cl = f['cls'].split()
            node = 'withEffect' if (auto or j > 0) else 'clickEffect'
            if 'pk' in cl:
                d0, du = num(f['delay'], 150), num(f['dur'], 3000)
                x0, y0 = f['pts'][0]
                path = 'M 0 0 ' + ' '.join(f'L {(x - x0) / 1920:.5f} {(y - y0) / 1080:.5f}' for x, y in f['pts'][1:]) + ' E'
                effs.append(effect(tm, 'move', f['spid'], node, d0, du, path=path))
                if 'stay' not in cl:
                    effs.append(effect(tm, 'out', f['spid'], 'withEffect', d0 + du, 250))
            elif 'res' in cl:
                effs.append(effect(tm, 'fade', f['spid'], node, num(f['delay'], 3200), 400))
            elif 'ov' in cl:
                effs.append(effect(tm, 'fade', f['spid'], node, num(f['delay'], 0), 350))
            else:   # the chip
                effs.append(effect(tm, 'fade', f['spid'], node, 0, 400))
        if prev and any('chip' in f['cls'].split() for f in g):   # the previous test leaves
            for f in prev:
                if set(f['cls'].split()) & {'chip', 'res', 'ov'}:
                    effs.append(effect(tm, 'out', f['spid'], 'withEffect', 0, 200))
        new = [f for f in g if {'pk', 'stay'} <= set(f['cls'].split())]
        if new and stays:   # the waiting dot hands over to the next one, at the same spot
            t = min(num(f['delay'], 150) for f in new)
            for f in stays:
                effs.append(effect(tm, 'out', f['spid'], 'withEffect', t, 1))
        if new:
            stays = new
        if not auto:
            prev = g
        clicks.append(wrap(tm, effs, auto))
    timing = (f'<p:timing {NS}><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>'
              f'<p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>{"".join(clicks)}</p:childTnLst></p:cTn>'
              f'<p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>'
              f'<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq>'
              f'</p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>')
    sl._element.append(etree.fromstring(timing))
    report.append((s['sid'], len([k for k in groups if k > 0]), len(frs)))
prs.core_properties.title = deck['title']
prs.core_properties.author = 'Emin Bakhishli'
prs.core_properties.last_modified_by = 'Emin Bakhishli'
prs.save(out_pptx)
for r in report:
    print('animated slide', r[0], 'clicks', r[1], 'objects', r[2])
print('saved', out_pptx)
