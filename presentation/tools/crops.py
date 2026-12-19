"""Cut the proof pictures for the slides out of the lab screenshots.

Usage: python crops.py SCREENSHOTS_DIR OUT_DIR [name ...]

Every crop is one or more boxes (left, top, right, bottom) in the screenshot's own
pixels. Two boxes from the same window are stacked with a dashed gap between them,
so a cut never looks like one continuous output. Pictures are saved at twice their
size (Lanczos), so slides rendered at 1.5x stay sharp. A slide shows a crop at
(source width x scale) CSS px; sizes.json lists the source sizes.
"""
import json
import os
import sys

from PIL import Image, ImageDraw

SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
UP = 2
GAP = 14   # source px between two boxes of one crop

S02 = '02_ssh_admin_to_ye_br1_sw_vlans_trunk_portsec.jpg'
CROPS = {
    'topology': ('01_topology.jpg', [None]),
    'vlans': (S02, [(22, 254, 530, 444)]),
    'trunk': (S02, [(22, 489, 470, 562)]),
    'portsec': (S02, [(22, 642, 480, 740)]),
    'ssh_ok': (S02, [(22, 156, 1060, 222)]),
    'ssh_in': (S02, [(22, 156, 330, 174), (22, 254, 330, 272)]),
    'banner': (S02, [(686, 204, 1052, 222)]),
    'ssh_no': ('02b_ssh_refused_from_data_pc.jpg', [(26, 257, 440, 274), (26, 482, 440, 529)]),
    'nbr': ('04_ye_hq_ospf_static_routes_interfaces.jpg', [(20, 411, 520, 424), (20, 447, 520, 481)]),
    'static': ('04_ye_hq_ospf_static_routes_interfaces.jpg', [(20, 481, 520, 527)]),
    'default_o': ('04b_ul_br1_default_route_from_ospf.jpg', [(26, 360, 560, 380), (26, 676, 560, 694)]),
    'md5': ('04c_ospf_md5_on_ul_br1_serial.jpg', [(26, 204, 520, 263)]),
    'pat': ('05_ul_hq_pat_translations_and_phones.jpg', [(26, 448, 500, 552)]),
    'dhcp': ('06a_dhcp_and_nslookup_ul_br2_pc1.jpg', [(24, 288, 440, 365), (24, 394, 440, 425)]),
    'web': ('06b_website_by_name_ul_br1_pc1.jpg', [(16, 74, 520, 95), (16, 138, 520, 196)]),
    'dns': ('06a_dhcp_and_nslookup_ul_br2_pc1.jpg', [(20, 690, 440, 819)]),
    'call_in': ('07a_call_11031_to_12031_ulduz_hq_branch.jpg', [(347, 148, 553, 292)]),
    'call_x': ('07b_call_11032_to_21032_between_companies.jpg', [(347, 148, 553, 292)]),
    'call_blk': ('08b_blocked_call_21031_display.jpg', [(347, 148, 553, 292)]),
    'acl_cnt': ('08a_acl_blocked_call_counters.jpg', [(26, 647, 550, 708)]),
    'acl': ('08a_acl_blocked_call_counters.jpg', [(26, 647, 550, 708), ('08c_acl_rtp_dropped_pdu_detail.jpg', (10, 338, 585, 408))]),
    'acl_pdu': ('08c_acl_rtp_dropped_pdu_detail.jpg', [(10, 338, 585, 408)]),
}

only = set(sys.argv[3:])
sizes = {}
sp = os.path.join(OUT, 'sizes.json')
if os.path.exists(sp):
    sizes = json.load(open(sp))
for name, (fn, boxes) in CROPS.items():
    if only and name not in only:
        continue
    im = Image.open(os.path.join(SRC, fn)).convert('RGB')
    parts = []
    for b in boxes:
        if b is None:
            parts.append(im)
        elif isinstance(b[0], str):      # (other file, box): a part cut from another screenshot
            parts.append(Image.open(os.path.join(SRC, b[0])).convert('RGB').crop(b[1]))
        else:
            parts.append(im.crop(b))
    w = max(p.size[0] for p in parts)
    h = sum(p.size[1] for p in parts) + GAP * (len(parts) - 1)
    last = parts[-1]   # the window's own background: the commonest colour on the last part's bottom row
    row = [last.getpixel((x, last.size[1] - 1)) for x in range(last.size[0])]
    bg = max(set(row), key=row.count)
    out = Image.new('RGB', (w, h), bg)
    y = 0
    for k, p in enumerate(parts):
        out.paste(p, (0, y))
        y += p.size[1]
        if k < len(parts) - 1:
            dr = ImageDraw.Draw(out)
            dark = sum(bg) < 384
            col = (110, 110, 110) if dark else (190, 196, 206)
            for x in range(8, w - 8, 12):
                dr.line((x, y + GAP // 2, x + 6, y + GAP // 2), fill=col, width=1)
            y += GAP
    big = out.resize((w * UP, h * UP), Image.LANCZOS)
    big.save(os.path.join(OUT, name + '.png'))
    sizes[name] = [w, h]
    print(name, (w, h))
json.dump(sizes, open(sp, 'w'), indent=1)
