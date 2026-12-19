"""The network map slides: Internet, Voice and ACL.

Usage: python netmap.py SLIDES_DIR

The lab topology is redrawn once here (zones, routers, links) and every map slide
reuses it. Each test is one click: a chip names it, a dot runs along the real
path of the packet, things that happen on the way (PAT, GRE, the drop) show up as
the dot passes, and the result appears when it arrives. Positions are in CSS px
on the 1920 x 1080 slide; the dots move through the centres of the boxes.
"""
import math
import os
import sys

OUT = sys.argv[1]
NAVY, BLUE, ORANGE, ORANGE_D, GREEN = '#1F2A44', '#2F5BEA', '#F97316', '#C2410C', '#079455'
SPEED = 0.36   # px per ms: every dot moves at the same pace

ZONES = {  # key: (left, top, right, bottom, class)
    'net': (600, 96, 1320, 262, 'z-net'),
    'ul': (40, 290, 640, 915, 'z-ul'),
    'isp': (680, 290, 1240, 600, 'z-isp'),
    'ye': (1280, 290, 1880, 915, 'z-ye'),
}
# boxes: key -> (centre x, centre y, width, height, name, second line, classes)
BOX = {
    'DNS': (800, 185, 230, 84, 'DNS', '100.3.200.53', ''),
    'WEB': (1110, 185, 300, 84, 'Web', 'www.eminbakhishli.az', ''),
    'KN-DC': (960, 370, 180, 64, 'KN-DC', '', 'rt-isp'),
    'KN-WEST': (820, 500, 180, 64, 'KN-WEST', '', 'rt-isp'),
    'KN-EAST': (1100, 500, 180, 64, 'KN-EAST', '', 'rt-isp'),
    'UL-HQ': (490, 500, 200, 84, 'UL-HQ', 'Baku', 'rt-hq'),
    'UL-BR1': (190, 730, 200, 84, 'UL-BR1', 'Ganja', ''),
    'UL-BR2': (490, 730, 200, 84, 'UL-BR2', 'Sumqayit', ''),
    'YE-HQ': (1430, 500, 200, 84, 'YE-HQ', 'Baku', 'rt-ye rt-hq'),
    'YE-BR2': (1430, 730, 200, 84, 'YE-BR2', 'Shaki', ''),
    'YE-BR1': (1730, 730, 200, 84, 'YE-BR1', 'Lankaran', ''),
}
LINKS = [('KN-DC', 'DNS'), ('KN-DC', 'WEB'), ('KN-DC', 'KN-WEST'), ('KN-DC', 'KN-EAST'), ('KN-WEST', 'KN-EAST'),
         ('UL-HQ', 'KN-WEST'), ('YE-HQ', 'KN-EAST'),
         ('UL-HQ', 'UL-BR1'), ('UL-HQ', 'UL-BR2'), ('UL-BR1', 'UL-BR2'),
         ('YE-HQ', 'YE-BR1'), ('YE-HQ', 'YE-BR2'), ('YE-BR1', 'YE-BR2')]
# the access switch of each site, drawn only where a slide shows phones or PCs
SW = {'UL-HQ': (290, 500), 'UL-BR1': (190, 830), 'UL-BR2': (490, 830),
      'YE-HQ': (1630, 500), 'YE-BR1': (1730, 830), 'YE-BR2': (1430, 830)}


def P(k):
    """Centre of a box, switch or end device by key."""
    if k in BOX:
        return BOX[k][:2]
    return k


def glyph_pc(x, y):
    return (f'<rect x="{x - 22}" y="{y - 18}" width="44" height="29" rx="4" fill="#FFFFFF" stroke="{NAVY}" stroke-width="2.5"/>'
            f'<rect x="{x - 16}" y="{y - 12}" width="32" height="17" rx="2" fill="#DCE5FD"/>'
            f'<path d="M{x} {y + 11} V{y + 16} M{x - 10} {y + 17} H{x + 10}" stroke="{NAVY}" stroke-width="2.5" stroke-linecap="round" fill="none"/>')


def glyph_phone(x, y):
    dots = ''.join(f'<circle cx="{x + dx}" cy="{y + dy}" r="2" fill="{NAVY}"/>' for dx in (-8, 0, 8) for dy in (3, 10))
    return (f'<rect x="{x - 20}" y="{y - 9}" width="40" height="26" rx="6" fill="#FFFFFF" stroke="{NAVY}" stroke-width="2.5"/>'
            f'<rect x="{x - 23}" y="{y - 19}" width="46" height="10" rx="5" fill="{NAVY}"/>' + dots)


def glyph_switch(x, y):
    return (f'<rect x="{x - 30}" y="{y - 16}" width="60" height="32" rx="7" fill="#FFFFFF" stroke="{NAVY}" stroke-width="2.5"/>'
            f'<path d="M{x - 15} {y - 5} H{x + 13} M{x + 8} {y - 9} L{x + 14} {y - 5} L{x + 8} {y - 1}'
            f' M{x + 15} {y + 5} H{x - 13} M{x - 8} {y + 1} L{x - 14} {y + 5} L{x - 8} {y + 9}" stroke="{NAVY}" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round" fill="none"/>')


def plen(pts):
    return sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))


def build(sid, title, devices, tests, notes, extra_svg='', extra_html='', badges=(), legend=''):
    """devices: key -> (site, kind, x, y, label, sublabel); tests: list of dicts."""
    svg = [extra_svg]
    for a, b in LINKS:
        (x1, y1), (x2, y2) = P(a), P(b)
        svg.append(f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{NAVY}" stroke-width="3" fill="none"/>')
    sites = sorted({d[0] for d in devices.values()})
    for s in sites:   # router to its switch, switch to each device
        (rx, ry), (sx, sy) = P(s), SW[s]
        svg.append(f'<path d="M{rx} {ry} L{sx} {sy}" stroke="{NAVY}" stroke-width="3" fill="none"/>')
    for site, kind, x, y, *_ in devices.values():
        sx, sy = SW[site]
        svg.append(f'<path d="M{sx} {sy} L{x} {y}" stroke="#98A2B3" stroke-width="2.5" fill="none"/>')
    for s in sites:
        svg.append(glyph_switch(*SW[s]))
    for site, kind, x, y, *_ in devices.values():
        svg.append(glyph_pc(x, y) if kind == 'pc' else glyph_phone(x, y))

    o = [f'<section id="{sid}" class="dense">']
    for l, t, r, b, cls in ZONES.values():
        o.append(f'<div class="zone {cls}" style="left:{l}px; top:{t}px; width:{r - l}px; height:{b - t}px"></div>')
    o.append('<p class="zl zl-net" style="left:620px; top:104px">Internet zone</p>')
    o.append('<p class="zl zl-ul" style="left:64px; top:304px">Ulduz Logistics<span>10.3.0.0/16</span></p>')
    o.append('<p class="zl zl-isp" style="left:700px; top:304px">KurNet ISP<span>100.3.0.0/16</span></p>')
    o.append('<p class="zl zl-ye" style="right:64px; top:304px">Yanar Energy<span>10.103.0.0/16</span></p>')
    o.append('<svg style="position:absolute; left:0; top:0" width="1920" height="1080" viewBox="0 0 1920 1080" '
             f'aria-label="{title}: the lab network redrawn">' + ''.join(svg) + '</svg>')
    for key, (cx, cy, w, h, name, sub, cls) in BOX.items():
        line2 = f'<p class="rt-s">{sub}</p>' if sub else ''
        o.append(f'<div class="rt {cls}" style="left:{cx - w // 2}px; top:{cy - h // 2}px; width:{w}px; height:{h}px">'
                 f'<p class="rt-h">{name}</p>{line2}</div>')
    for key, text, cls in badges:
        cx, cy, w, h = BOX[key][:4]
        o.append(f'<p class="badge {cls}" style="left:{cx + w // 2 - 44}px; top:{cy - h // 2 - 17}px">{text}</p>')
    for site, kind, x, y, label, sub in devices.values():
        s = f'<span>{sub}</span>' if sub else ''
        o.append(f'<p class="ep" style="left:{x - 60}px; top:{y + 24}px; width:120px">{label}{s}</p>')
    o.append(extra_html)
    o.append(f'<p class="dg-t">{title}</p>')
    if legend:
        o.append(f'<p class="dg-k" style="left:1440px; top:30px; width:440px">{legend}</p>')

    for i, t in enumerate(tests, 1):
        o.append(f'<p class="chip fragment" data-fragment-index="{i}" style="left:40px; top:948px; width:1100px">{t["chip"]}</p>')
        end = 0
        for d in t['dots']:
            pts = [P(k) if isinstance(k, str) else k for k in d['path']]
            dur = d.get('dur') or max(1400, round(plen(pts) / SPEED))
            delay = d.get('delay', 150)
            end = max(end, delay + dur)
            d['_pts'], d['_dur'], d['_delay'] = pts, dur, delay
            path = 'M ' + ' L '.join(f'{x} {y}' for x, y in pts)
            o.append(f'<div class="pk fragment{" pk-o" if d.get("orange") else ""}" data-fragment-index="{i}" '
                     f'data-delay="{delay}" data-dur="{dur}" style="offset-path: path(\'{path}\'); --delay:{delay}ms; --dur:{dur}ms"></div>')
        for ov in t.get('ovs', []):
            d = t['dots'][ov.get('dot', 0)]
            pts = d['_pts']
            if 'at' in ov:   # the moment the dot passes this point
                k = pts.index(P(ov['at']) if isinstance(ov['at'], str) else ov['at'])
                delay = d['_delay'] + round(d['_dur'] * plen(pts[:k + 1]) / plen(pts))
            else:            # when the dot arrives
                delay = d['_delay'] + d['_dur']
            o.append(f'<div class="ov {ov["cls"]} fragment" data-fragment-index="{i}" data-delay="{delay}" '
                     f'style="left:{ov["x"]}px; top:{ov["y"]}px; --delay:{delay}ms">{ov.get("html", "")}</div>')
        col = ORANGE_D if t.get('bad') else BLUE
        o.append(f'<p class="res fragment" data-fragment-index="{i}" data-delay="{end + 100}" '
                 f'style="left:1180px; top:947px; width:700px; color:{col}; --delay:{end + 100}ms">{t["res"]}</p>')
    o.append(f'<aside>{notes}</aside>')
    o.append('</section>')
    open(os.path.join(OUT, sid + '.html'), 'w', encoding='utf-8').write('\n'.join(o) + '\n')
    print('wrote', sid, [(t['chip'][:24], [d['_dur'] for d in t['dots']]) for t in tests])


# ---------- Internet: a branch PC gets an address, a name and the page ----------
PC1 = (585, 830)
to_hq = [PC1, SW['UL-BR2'], 'UL-BR2', 'UL-HQ', 'KN-WEST', 'KN-DC']
pat = {'at': 'UL-HQ', 'x': 300, 'y': 396, 'cls': 'tag', 'html': '<b>PAT</b> 10.3.30.12 → 100.3.10.2'}
build('internet', 'Internet',
      {'pc1': ('UL-BR2', 'pc', *PC1, 'PC1', '')},
      [
          {'chip': 'Test 1: PC1 in Sumqayit asks for an address',
           'dots': [{'path': [PC1, SW['UL-BR2'], 'UL-BR2', SW['UL-BR2'], PC1]}],
           'res': '10.3.30.12 from the branch router'},
          {'chip': 'Test 2: PC1 looks up www.eminbakhishli.az',
           'dots': [{'path': to_hq + ['DNS']}], 'ovs': [pat],
           'res': 'DNS answers 100.3.200.80'},
          {'chip': 'Test 3: PC1 opens the page by name',
           'dots': [{'path': to_hq + ['WEB']}], 'ovs': [dict(pat)],
           'res': 'The page opens'},
      ],
      'Here is the whole visit on the map. '
      '[click] First PC1 gets its address, gateway and DNS server from its own branch router, by DHCP. '
      '[click] Then it asks the DNS server for www.eminbakhishli.az and gets 100.3.200.80. '
      '[click] Then comes the trip we just followed, and the page opens.')

# ---------- Voice: a call inside Ulduz, and the bonus call between the companies ----------
tunnel = (f'<path d="M{BOX["UL-HQ"][0]} {BOX["UL-HQ"][1]} L{BOX["YE-HQ"][0]} {BOX["YE-HQ"][1]}" '
          f'stroke="{BLUE}" stroke-opacity="0.16" stroke-width="34" stroke-linecap="round" fill="none"/>')
build('voice', 'Voice',
      {'11031': ('UL-HQ', 'ph', 150, 430, '11031', ''), '11032': ('UL-HQ', 'ph', 150, 570, '11032', ''),
       '12031': ('UL-BR1', 'ph', 285, 830, '12031', ''), '21032': ('YE-HQ', 'ph', 1770, 570, '21032', '')},
      [
          {'chip': 'Test 1: 11031 in Baku calls 12031 in Ganja',
           'dots': [{'path': [(150, 430), SW['UL-HQ'], 'UL-HQ', 'UL-BR1', SW['UL-BR1'], (285, 830)]}],
           'res': 'Connected'},
          {'chip': 'Test 2: 11032 calls 21032 at Yanar Energy',
           'dots': [{'path': [(150, 570), SW['UL-HQ'], 'UL-HQ', 'KN-WEST', 'KN-EAST', 'YE-HQ', SW['YE-HQ'], (1770, 570)]}],
           'ovs': [{'at': 'UL-HQ', 'x': 770, 'y': 546, 'cls': 'tag', 'html': '<b>GRE</b> 100.3.10.2 → 100.3.20.2'}],
           'res': 'Connected, through the tunnel'},
      ],
      'And the calls on the map. '
      '[click] 11031 in Baku calls 12031 in Ganja, across the serial link, and it connects. '
      '[click] For the bonus, 11032 calls 21032 at Yanar through the GRE tunnel, and that connects too.',
      extra_svg=tunnel,
      extra_html='<p class="ml" style="left:760px; top:612px; width:400px">GRE tunnel 10.3.254.0/30</p>',
      badges=[('UL-HQ', 'CME', ''), ('YE-HQ', 'CME', 'badge-g')])

# ---------- ACL: the lobby phone may not reach the CEO, everyone else may ----------
L22032, L22031, C21031, C21032 = (1825, 830), (1635, 830), (1770, 430), (1770, 570)
up = [SW['YE-BR1'], 'YE-BR1', 'YE-HQ', SW['YE-HQ']]
BR1_DOOR = (BOX['YE-BR1'][0], BOX['YE-BR1'][1] + BOX['YE-BR1'][3] // 2 + 4)   # where Fa0/0.21 meets the router
build('acl', 'ACL',
      {'21031': ('YE-HQ', 'ph', *C21031, '21031', 'CEO'), '21032': ('YE-HQ', 'ph', *C21032, '21032', ''),
       '22031': ('YE-BR1', 'ph', *L22031, '22031', ''), '22032': ('YE-BR1', 'ph', *L22032, '22032', 'lobby')},
      [
          {'chip': 'Test 1: the lobby phone 22032 calls the CEO on 21031',
           'dots': [{'path': [L22032, SW['YE-BR1'], 'YE-BR1', 'YE-HQ']},
                    {'path': [L22032, SW['YE-BR1'], BR1_DOOR], 'orange': True, 'delay': 2500, 'dur': 1100}],
           'ovs': [{'dot': 1, 'x': BR1_DOOR[0] - 23, 'y': BR1_DOOR[1] - 23, 'cls': 'xm',
                    'html': '<svg width="46" height="46" viewBox="0 0 46 46"><path d="M15 15 L31 31 M31 15 L15 31" '
                            'stroke="#FFFFFF" stroke-width="4.5" stroke-linecap="round"/></svg>'}],
           'res': 'It rings, but the voice is dropped', 'bad': True},
          {'chip': 'Test 2: 22031 calls the CEO',
           'dots': [{'path': [L22031] + up + [C21031]}],
           'res': 'Voice gets through'},
          {'chip': 'Test 3: the lobby phone calls 21032',
           'dots': [{'path': [L22032] + up + [C21032]}],
           'res': 'Voice gets through'},
      ],
      'Now the ACL. The lobby phone in Lankaran, 22032, must not talk to the CEO, 21031. An ACL needs fixed addresses, '
      'and Packet Tracer\'s DHCP has no reservations, so each phone sits alone in VLAN 21. The ACL sits on '
      'that subinterface, in and out. '
      '[click] The lobby calls the CEO: the setup goes through the CME, so the phone shows Connected, '
      'but the voice is dropped at the branch router. '
      '[click] Another phone still reaches the CEO. [click] And the lobby still reaches everyone else.',
      badges=[('YE-HQ', 'CME', 'badge-g'), ('YE-BR1', 'ACL', 'badge-o')],
      legend='<span style="color:#2F5BEA">blue: allowed</span><br><span style="color:#C2410C">orange: dropped</span>')
