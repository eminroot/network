"""The two explainer slides: Packets (one web request, hop by hop) and Calls (how a call works).

Usage: python explain.py SLIDES_DIR

Packets lays the path PC1, switch, UL-BR2, UL-HQ, KurNet, web server on one line. Each click
says what the next device does and moves the packet one hop; the dot waits there for the next
click (class "stay"). Above the line, the addresses the packet carries before and after PAT.
Calls is a ladder: the setup goes through the CME, the voice goes phone to phone, and the last
click wraps a call to Yanar into the GRE tunnel. Every step stays on screen (class "keep"), so
both slides build up. Positions are CSS px on the 1920 x 1080 slide.
"""
import os
import sys

OUT = sys.argv[1]
NAVY, BLUE, SLATE = '#1F2A44', '#2F5BEA', '#475467'


# ---------- glyphs (the map's, drawn bigger) ----------
def g_pc(x, y, s=1.5):
    w = 3 / s
    return (f'<g transform="translate({x} {y}) scale({s})">'
            f'<rect x="-22" y="-18" width="44" height="29" rx="4" fill="#FFFFFF" stroke="{NAVY}" stroke-width="{w:.2f}"/>'
            f'<rect x="-16" y="-12" width="32" height="17" rx="2" fill="#DCE5FD"/>'
            f'<path d="M0 11 V16 M-10 17 H10" stroke="{NAVY}" stroke-width="{w:.2f}" stroke-linecap="round" fill="none"/></g>')


def g_switch(x, y, s=1.5):
    w = 3 / s
    return (f'<g transform="translate({x} {y}) scale({s})">'
            f'<rect x="-30" y="-16" width="60" height="32" rx="7" fill="#FFFFFF" stroke="{NAVY}" stroke-width="{w:.2f}"/>'
            f'<path d="M-15 -5 H13 M8 -9 L14 -5 L8 -1 M15 5 H-13 M-8 1 L-14 5 L-8 9" stroke="{NAVY}" stroke-width="{2.4 / s:.2f}" '
            f'stroke-linecap="round" stroke-linejoin="round" fill="none"/></g>')


def g_phone(x, y, s=1.5):
    w = 3 / s
    dots = ''.join(f'<circle cx="{dx}" cy="{dy}" r="2" fill="{NAVY}"/>' for dx in (-8, 0, 8) for dy in (3, 10))
    return (f'<g transform="translate({x} {y}) scale({s})">'
            f'<rect x="-20" y="-9" width="40" height="26" rx="6" fill="#FFFFFF" stroke="{NAVY}" stroke-width="{w:.2f}"/>'
            f'<rect x="-23" y="-19" width="46" height="10" rx="5" fill="{NAVY}"/>{dots}</g>')


def svg(parts, label):
    return ('<svg style="position:absolute; left:0; top:0" width="1920" height="1080" viewBox="0 0 1920 1080" '
            f'aria-label="{label}">' + ''.join(parts) + '</svg>')


def box(cx, cy, w, h, name, sub, cls='', fs=None):
    st = f' style="font-size:{fs}px"' if fs else ''
    line2 = f'<p class="rt-s">{sub}</p>' if sub else ''
    return (f'<div class="rt {cls}" style="left:{cx - w // 2}px; top:{cy - h // 2}px; width:{w}px; height:{h}px">'
            f'<p class="rt-h"{st}>{name}</p>{line2}</div>')


def label(cx, top, name, sub, w=220):
    return f'<p class="nd" style="left:{cx - w // 2}px; top:{top}px; width:{w}px">{name}<span>{sub}</span></p>'


def frag(k, delay, cls, style, inner):
    return (f'<div class="ov keep fragment {cls}" data-fragment-index="{k}" data-delay="{delay}" '
            f'style="{style}; --delay:{delay}ms">{inner}</div>')


def dot(k, pts, delay, dur, stay=False):
    path = 'M ' + ' L '.join(f'{x} {y}' for x, y in pts)
    return (f'<div class="pk{" stay" if stay else ""} fragment" data-fragment-index="{k}" data-delay="{delay}" data-dur="{dur}" '
            f'style="offset-path: path(\'{path}\'); --delay:{delay}ms; --dur:{dur}ms"></div>')


def write(sid, title, sub, body, notes):
    html = '\n'.join([f'<section id="{sid}" class="foot-pad">', f'<h2 class="t">{title}</h2>',
                      f'<p class="sub" style="margin-top:12px">{sub}</p>', *body,
                      '<div class="foot"><p class="foot-l">Two Companies, One ISP</p><p class="foot-r"></p></div>',
                      f'<aside>{notes}</aside>', '</section>'])
    open(os.path.join(OUT, sid + '.html'), 'w', encoding='utf-8').write(html + '\n')
    print('wrote', sid)


# ---------- Packets: the Guarai timeline (names above the line, the packet on it, steps below) ----------
X = [260, 540, 820, 1100, 1380, 1660]
LY = 640
NODES = [('PC1', '10.3.30.12'), ('Switch', 'Sumqayit'), ('UL-BR2', 'Sumqayit'),
         ('UL-HQ', 'Baku'), ('KurNet', 'ISP'), ('Web', '100.3.200.80')]
HOPS = [   # what each device does, said plainly
    ('Gateway', 'Not on my network, so to 10.3.30.1'),
    ('VLAN tag', 'VLAN 10, up the trunk to the router'),
    ('Default route', 'Learned by OSPF, points to HQ'),
    ('PAT', 'Private source becomes 100.3.10.2'),
    ('Delivery', 'KurNet\'s own OSPF reaches the server'),
    ('Reply', 'Back to 100.3.10.2, PAT finds PC1'),
]
stops = ''.join(f'<circle cx="{x}" cy="{LY}" r="9" fill="#FFFFFF" stroke="{NAVY}" stroke-width="3"/>' for x in X)
body = [svg([f'<path d="M{X[0]} {LY} H{X[-1]}" stroke="#D0D5DD" stroke-width="3" fill="none"/>', stops],
            'The path of one packet from PC1 to the web server')]
body += [f'<p class="tl-n" style="left:{x - 130}px; top:{LY - 128}px; width:260px">{n}<span>{d}</span></p>' for x, (n, d) in zip(X, NODES)]
for k, (key, said) in enumerate(HOPS, 1):
    x = X[k - 1]
    body.append(frag(k, 0, 'hop', f'left:{x - 125}px; top:{LY + 46}px; width:250px',
                     f'<p class="hop-k">{key}</p><p class="hop-d">{said}</p>'))
    if k == 1:   # what the packet says on the private part of the trip
        body.append(frag(k, 0, 'seg', f'left:{X[0]}px; top:{LY - 222}px; width:{X[3] - X[0] - 12}px; height:72px; color:{BLUE}',
                         '<p class="seg-l">10.3.30.12 → 100.3.200.80</p><div class="seg-b"></div>'))
    if k == 4:   # and after PAT
        body.append(frag(k, 300, 'seg', f'left:{X[3] + 12}px; top:{LY - 222}px; width:{X[5] - X[3] - 12}px; height:72px; color:{SLATE}',
                         '<p class="seg-l">100.3.10.2 → 100.3.200.80</p><div class="seg-b"></div>'))
    if k < 6:
        body.append(dot(k, [(x, LY), (X[k], LY)], 400, 1000, stay=True))
    else:        # the answer goes all the way back
        body.append(dot(k, [(X[5], LY), (X[0], LY)], 400, 3000, stay=True))

write('packets', 'Packets', 'One request from PC1 in Sumqayit to the web server', body,
      'How does one packet travel? PC1 in Sumqayit asks the web server for a page. '
      '[click] The server is not on its network, so PC1 sends the packet to its gateway, using ARP to find it. '
      '[click] The switch tags it VLAN 10 and sends it up the trunk. '
      '[click] The branch router has no route to the server, so it takes the default route OSPF learned from headquarters. '
      '[click] At headquarters, PAT swaps the private source for the public 100.3.10.2 and notes the port. '
      '[click] KurNet\'s own OSPF knows the server\'s network and delivers it. '
      '[click] The reply comes back to 100.3.10.2, PAT looks up the port, and it goes back to PC1.')


# ---------- Calls ----------
A, C, B = 300, 740, 1180          # caller 11031, the CME, callee 12031
TOP = 430                          # where the lifelines start


def msg(k, x1, x2, y, text, delay, voice=False):
    left, w = min(x1, x2), abs(x2 - x1)
    a, b = x1 - left, x2 - left
    ly = 46
    col, sw = (BLUE, 5) if voice else (NAVY, 3)
    d = 1 if b > a else -1

    def head(tip, dr):
        return f'<path d="M{tip} {ly} L{tip - dr * 16} {ly - 8} L{tip - dr * 16} {ly + 8} Z" fill="{col}"/>'
    start = a + (d * 14 if voice else 0)
    parts = [f'<path d="M{start} {ly} L{b - d * 14} {ly}" stroke="{col}" stroke-width="{sw}" fill="none"/>', head(b, d)]
    if voice:
        parts.append(head(a, -d))
    return frag(k, delay, 'msg' + (' msg-v' if voice else ''), f'left:{left}px; top:{y - ly}px; width:{w}px; height:{ly + 12}px',
                f'<svg width="{w}" height="{ly + 12}" viewBox="0 0 {w} {ly + 12}">{"".join(parts)}</svg><p class="msg-l">{text}</p>')


GX = [1430, 1581, 1732]           # the GRE panel: UL-HQ, KurNet, YE-HQ
GY = 392
body = [svg([f'<path d="M{A} {TOP} V900 M{B} {TOP} V900 M{C} 382 V900" stroke="#D0D5DD" stroke-width="2" stroke-dasharray="8 8" fill="none"/>',
             g_phone(A, 330), g_phone(B, 330),
             f'<path d="M{GX[0]} {GY} H{GX[2]}" stroke="{NAVY}" stroke-width="3" fill="none"/>'],
            'Ladder of one phone call: 11031, the CME on UL-HQ, 12031'),
        label(A, 366, '11031', 'Baku'),
        label(B, 366, '12031', 'Ganja'),
        box(C, 340, 230, 84, 'UL-HQ', 'CME 10.3.11.1', 'rt-hq'),
        '<p class="gre-h" style="left:1370px; top:296px">To Yanar</p>',
        box(GX[0], GY, 120, 56, 'UL-HQ', '', 'rt-hq', 22),
        box(GX[1], GY, 120, 56, 'KurNet', '', 'rt-isp', 22),
        box(GX[2], GY, 120, 56, 'YE-HQ', '', 'rt-ye rt-hq', 22)]
# 1: both phones register
body += [msg(1, A, C, 480, 'Register', 0), msg(1, B, C, 480, 'Register', 0),
         dot(1, [(A, 480), (C, 480)], 300, 1200), dot(1, [(B, 480), (C, 480)], 300, 1200)]
# 2: dial, the CME rings the other phone
body += [msg(2, A, C, 570, 'Dial 12031', 0), dot(2, [(A, 570), (C, 570)], 300, 1200),
         msg(2, C, B, 630, 'Ring', 1500), dot(2, [(C, 630), (B, 630)], 1600, 1200)]
# 3: answer, the CME connects the two
body += [msg(3, B, C, 712, 'Answer', 0), dot(3, [(B, 712), (C, 712)], 300, 1200),
         msg(3, C, A, 772, 'Connected', 1500), dot(3, [(C, 772), (A, 772)], 1600, 1200)]
# 4: the voice goes phone to phone, both ways
body.append(msg(4, A, B, 858, 'Voice, phone to phone', 0, voice=True))
for i in range(3):
    body += [dot(4, [(A + 14, 858), (B - 14, 858)], 300 + i * 450, 1800), dot(4, [(B - 14, 858), (A + 14, 858)], 300 + i * 450, 1800)]
# 5: to Yanar, wrapped in a public packet
body += [dot(5, [(GX[0], GY), (GX[1], GY), (GX[2], GY)], 300, 1300),
         frag(5, 500, 'env env-o', 'left:1370px; top:470px; width:422px; height:236px',
              '<p class="env-k">Public, what KurNet sees</p><p class="env-v">100.3.10.2 → 100.3.20.2</p>'
              '<div class="env env-i" style="left:22px; top:104px; width:374px; height:108px">'
              '<p class="env-k">Private, inside</p><p class="env-v">11032 → 21032</p></div>'),
         frag(5, 500, 'gre-c', 'left:1370px; top:728px; width:422px',
              '<p class="hop-k" style="text-align:left">GRE tunnel</p><p class="hop-d" style="text-align:left">Numbers starting with 2 go to the Yanar CME</p>')]

write('calls', 'Calls', 'The setup goes through the CME, the voice goes phone to phone', body,
      'A call has two parts: the setup goes through the CME, the voice does not. '
      '[click] A phone gets its address from DHCP, and option 150 tells it where the CME is; it registers and gets its number. '
      '[click] 11031 dials 12031, and the CME makes 12031 ring. '
      '[click] 12031 answers, and the CME connects the call. '
      '[click] Now the voice goes straight from phone to phone, routed like any other packet. '
      '[click] To call Yanar, the CME sends numbers starting with 2 to the Yanar CME. '
      'KurNet drops private addresses, so headquarters wraps each packet in a public one, from 100.3.10.2 to 100.3.20.2: '
      'the GRE tunnel.')
