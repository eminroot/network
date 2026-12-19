"""Assemble the Packet Tracer 9.0.1 file from the class lab's device templates.

Usage: python build_pkt.py [output.pkt]
Writes the .pkt, the plain XML next to it (for diffing) and configs/<device>.txt.
"""
import os
import random
import re
import sys
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ptcodec  # noqa: E402
from design import *  # noqa: E402,F401,F403
import design as D  # noqa: E402

R = random.Random(int(D.STUDENT_ID))
TD = os.path.join(HERE, 'templates')


def rd(name):
    return open(os.path.join(TD, name), encoding='utf-8').read()


LAB = rd('lab_voIP.xml')
TPL = {'router': rd('dev_Router.xml'), 'switch': rd('dev_Switch.xml'), 'pc': rd('dev_Pc.xml'),
       'phone': rd('dev_IpPhone.xml'), 'server': rd('dev_Server_DNS.xml')}

# ------------------------------------------------------------------ id helpers
OUIS = ['0001.42', '0001.43', '0001.63', '0001.64', '0001.96', '0001.97', '0001.C7', '0001.C9', '0002.16',
        '0002.17', '0002.4A', '0003.E4', '0004.9A', '0005.5E', '0006.2A', '0007.EC', '0009.7C', '000A.41',
        '000A.F3', '000B.BE', '000C.85', '000C.CF', '000D.BD', '0010.11', '0030.A3', '0030.F2', '0040.0B',
        '0050.0F', '0060.2F', '0060.3E', '0060.47', '0060.5C', '0060.70', '0090.0C', '0090.21', '0090.2B',
        '00D0.58', '00D0.97', '00D0.BA', '00D0.D3', '00D0.FF', '00E0.8F', '00E0.A3', '00E0.B0', '00E0.F7',
        '00E0.F9']
_used = set()


def mac():
    while True:
        m = f'{R.choice(OUIS)}{R.randrange(256):02X}.{R.randrange(65536):04X}'
        if m not in _used:
            _used.add(m)
            return m


def ll(m):
    h = m.replace('.', '')
    b = [int(h[i:i + 2], 16) for i in range(0, 12, 2)]
    b[0] ^= 2
    g = [(b[0] << 8) | b[1], (b[2] << 8) | 0xFF, (0xFE << 8) | b[3], (b[4] << 8) | b[5]]
    return 'FE80::' + ':'.join(f'{x:X}' for x in g)


def uid():
    return '{' + str(uuid.UUID(int=R.getrandbits(128), version=4)) + '}'


def refid():
    return f'save-ref-id:{R.getrandbits(63)}'


_mem = set()


def mem():
    while True:
        v = R.randrange(2_290_000_000_000, 2_299_999_999_999, 8)
        if v not in _mem:
            _mem.add(v)
            return str(v)


def alnum(n):
    return ''.join(R.choice('ABCDEFGHJKLMNPQRSTUVWXYZ0123456789') for _ in range(n))


def serial(kind):
    if kind == 'router':
        return f'FTX{R.randrange(1000, 1999)}{alnum(4)}-'
    if kind == 'switch':
        return f'FOC{R.randrange(1000, 1999)}{alnum(4)}-'
    return f'PTT0810{alnum(4)}'


def fake_rsa():
    w = [f'0000{R.randrange(0x8000):04x}' for _ in range(23)] + [f'{R.randrange(0x10000):04x}']
    rows = ['  '.join(w[i:i + 8]) for i in range(0, 24, 8)]
    return ' ' + '\n '.join(rows)


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def set_tag(s, tag, val, count=1):
    return re.sub(rf'<{tag}/>|<{tag}>[^<]*</{tag}>', lambda m: f'<{tag}>{val}</{tag}>', s, count=count)


# ------------------------------------------------------------------ physical workspace
PH_INTERCITY = '{1a5e5a71-3148-41c4-a7a9-fa82a3bf1dc8}'
PH_CITY = '{0cbb1be4-b4f1-4a74-83fb-772daab6900e}'
PH_BUILDING = '{48bce7c1-edf9-4fff-95b9-fed38e1108bd}'
PH_CLOSET = '{d351b694-79a5-4146-821f-79695c8446ae}'
PH_RACK = '{66926490-ac0e-447a-ac66-e9a75c165e26}'
rack_nodes, floor_nodes = [], []
_rack_x = [4]
_floor_i = [0]


def phys_node(name, x, y, u, indent):
    i = ' ' * indent
    body = [f'<X>{x}</X>', f'<Y>{y}</Y>', '<TYPE>6</TYPE>', f'<NAME translate="true">{esc(name)}</NAME>',
            '<SX>1e-05</SX>', '<SY>1e-05</SY>', '<W>0.001</W>', '<H>0.001</H>', '<D>0</D>',
            '<PATH isanim="false">../art/Background/grid_100x100.png</PATH>', '<CHILDREN/>',
            '<MANUAL_SCALING>false</MANUAL_SCALING>', '<SCALED_PIXMAP_WIDTH>0</SCALED_PIXMAP_WIDTH>',
            '<SCALED_PIXMAP_HEIGHT>0</SCALED_PIXMAP_HEIGHT>', '<INIT_WIDTH>0.001</INIT_WIDTH>',
            '<INIT_HEIGHT>0.001</INIT_HEIGHT>', '<INIT_DEPTH>0</INIT_DEPTH>', '<INIT_SX>1e-05</INIT_SX>',
            '<INIT_SY>1e-05</INIT_SY>', '<INIT_SZ>1e-05</INIT_SZ>', '<BG_TILED>false</BG_TILED>',
            '<CUSTOM_IMAGE_WIDTH>-1</CUSTOM_IMAGE_WIDTH>', '<CUSTOM_IMAGE_HEIGHT>-1</CUSTOM_IMAGE_HEIGHT>',
            '<SCALE_FACTOR>1</SCALE_FACTOR>', f'<UUID_STR>{u}</UUID_STR>', '<SLOT>0</SLOT>',
            '<SUB_SLOT>0</SUB_SLOT>', '<ICP_CSX>0</ICP_CSX>', '<ICP_CSY>0</ICP_CSY>']
    return f'{i}<NODE>\n' + ''.join(f'{i} {b}\n' for b in body) + f'{i}</NODE>\n'


def place_physical(name, in_rack, units=4):
    u = uid()
    if in_rack:
        x, y = _rack_x[0], 0
        _rack_x[0] += units
        rack_nodes.append(phys_node(name, x, y, u, 12))
        path = ','.join([PH_INTERCITY, PH_CITY, PH_BUILDING, PH_CLOSET, PH_RACK, u])
        parent = ','.join([PH_INTERCITY, PH_CITY, PH_BUILDING, PH_CLOSET])
        cont = PH_RACK
        xpn, ypn = round(0.3 + 0.004 * x, 6), 0.13875
    else:
        k = _floor_i[0]
        _floor_i[0] += 1
        x, y = 86 + 86 * (k % 19), 215 + 215 * (k // 19)
        floor_nodes.append(phys_node(name, x, y, u, 8))
        path = ','.join([PH_INTERCITY, PH_CITY, PH_BUILDING, u])
        parent = ','.join([PH_INTERCITY, PH_CITY, PH_BUILDING])
        cont = PH_BUILDING
        xpn, ypn = round(x / 3444, 6), round(y / 2138, 6)
    return dict(path=path, parent=parent, cont=cont, x=x, y=y, xpn=xpn, ypn=ypn)


# ------------------------------------------------------------------ device builder
PORT_RE = re.compile(r'<PORT>\s*<ACL_IN_ID>.*?</PORT>', re.S)


def edit_ports(block, fn):
    k = [0]

    def rep(m):
        r = fn(k[0], m.group(0))
        k[0] += 1
        return r
    return PORT_RE.sub(rep, block)


def port_common(p, m, power):
    p = set_tag(p, 'MACADDRESS', m)
    p = set_tag(p, 'BIA', m)
    p = set_tag(p, 'POWER', 'true' if power else 'false')
    if '<IPV6_DEFAULT_LINK_LOCAL' in p:
        p = set_tag(p, 'IPV6_DEFAULT_LINK_LOCAL', ll(m))
    return p


def lines_xml(L, indent='      '):
    return ''.join(f'\n{indent}<LINE>{esc(x)}</LINE>' for x in L) + '\n     '


def set_configs(b, L):
    body = lines_xml(L)
    b = re.sub(r'<RUNNINGCONFIG/>|<RUNNINGCONFIG>.*?</RUNNINGCONFIG>',
               lambda m: f'<RUNNINGCONFIG>{body}</RUNNINGCONFIG>', b, count=1, flags=re.S)
    b = re.sub(r'<STARTUPCONFIG/>|<STARTUPCONFIG>.*?</STARTUPCONFIG>',
               lambda m: f'<STARTUPCONFIG>{body}</STARTUPCONFIG>', b, count=1, flags=re.S)
    return b


def set_security(b, keyname):
    sec = (f'<SECURITY>\n      <KEY_NAME>{keyname}</KEY_NAME>\n      <TEMP_KEY_NAME>{keyname}.server</TEMP_KEY_NAME>\n'
           f'      <RSA_KEY>{fake_rsa()}</RSA_KEY>\n      <TEMP_RSA_KEY>{fake_rsa()}</TEMP_RSA_KEY>\n'
           f'      <TIME_DATE>0:4:36 UTC Mar 1 1993</TIME_DATE>\n      <ENABLED>1</ENABLED>\n'
           f'      <MODULUS_BITS>1024</MODULUS_BITS>\n     </SECURITY>')
    return re.sub(r'<SECURITY>.*?</SECURITY>', lambda m: sec, b, count=1, flags=re.S)


def set_vlans(b, vl):
    std = [(1002, 'fddi-default'), (1003, 'token-ring-default'), (1004, 'fddinet-default'), (1005, 'trnet-default')]
    allv = vl + std
    def rep(m):
        ind = m.group(1)
        items = ''.join(f'\n{ind} <VLAN name="{nm}" number="{no}" rspan="0"/>' for no, nm in allv)
        return f'{ind}<VLANS>{items}\n{ind}</VLANS>'
    b = re.sub(r'([ \t]*)<VLANS>.*?</VLANS>', rep, b, flags=re.S)
    b = re.sub(r'<VLAN_COUNT>\d+</VLAN_COUNT>', f'<VLAN_COUNT>{len(allv)}</VLAN_COUNT>', b)
    return b


DEVICES = []      # dicts: name, kind, block, ref, dev_addr
BYNAME = {}


def make_device(kind, name, x, y, sys_name=None, build_addr=None, port_fn=None, extra=None):
    b = TPL[kind]
    b = re.sub(r'<NAME translate="true">[^<]*</NAME>', f'<NAME translate="true">{esc(name)}</NAME>', b, count=1)
    if sys_name:
        b = set_tag(b, 'SYS_NAME', esc(sys_name))
    sn = serial(kind)
    b = set_tag(b, 'SERIALNUMBER', sn)
    ref = refid()
    b = set_tag(b, 'SAVE_REF_ID', ref)
    b = set_tag(b, 'BUILD_IN_ADDR', build_addr or mac())
    b = edit_ports(b, port_fn or (lambda k, p: port_common(p, mac(), True)))
    if extra:
        b = extra(b, sn)
    # workspace
    dev_addr = mem()
    in_rack = kind in ('router', 'switch', 'server')
    ph = place_physical(name, in_rack, 16 if kind == 'server' else 4)
    ws = re.search(r'<WORKSPACE>.*?</WORKSPACE>', b, re.S)
    w = ws.group(0)
    lg = re.search(r'<LOGICAL>.*?</LOGICAL>', w, re.S).group(0)
    lg2 = set_tag(set_tag(set_tag(set_tag(lg, 'X', x), 'Y', y), 'MEM_ADDR', mem()), 'DEV_ADDR', dev_addr)
    w = w.replace(lg, lg2)
    w = set_tag(w, 'PHYSICAL', ph['path'])
    cp = re.search(r'<PHYSICAL_CPUR>.*?</PHYSICAL_CPUR>', w, re.S).group(0)
    cp2 = cp
    for tag, val in (('X_PN', ph['xpn']), ('Y_PN', ph['ypn']), ('X', ph['x']), ('Y', ph['y']),
                     ('PARENT_PATH', ph['parent']), ('CONTAINER_ID', ph['cont']), ('ORIGINAL_DEVICE_UUID', uid())):
        cp2 = set_tag(cp2, tag, val)
    w = w.replace(cp, cp2)
    b = b[:ws.start()] + w + b[ws.end():]
    d = dict(name=name, kind=kind, block=b, ref=ref, dev=dev_addr, serial=sn)
    DEVICES.append(d)
    BYNAME[name] = d
    return d


CONFIGS = {}


def ios_device(kind, name, x, y, cfg_fn, port_plan, vlans=None, domain='local'):
    """port_plan: {index: dict(power, ip, mask, dce)}; unspecified ports are powered off."""
    def pf(k, p):
        plan = port_plan.get(k)
        p = port_common(p, mac(), bool(plan))
        if plan and plan.get('ip'):
            p = set_tag(p, 'IP', plan['ip'])
            p = set_tag(p, 'SUBNET', plan['mask'])
        if plan and plan.get('dce'):
            p = set_tag(p, 'CLOCKRATE', str(D.CLOCK))
        return p

    def extra(b, sn):
        L = cfg_fn(sn)
        CONFIGS[name] = L
        b = set_configs(b, L)
        b = set_security(b, f'{name}.{domain}')
        if vlans:
            b = set_vlans(b, vlans)
        return b
    return make_device(kind, name, x, y, sys_name=name, port_fn=pf, extra=extra)


def host_device(kind, name, x, y, ip=None, mask='255.255.255.0', gateway=None, dns=None, nic_mac=None,
                build_addr=None, extra=None):
    """PCs and servers: static when ip is given, DHCP otherwise. Phones: build_addr = CME MAC."""
    def pf(k, p):
        m = nic_mac if (k == 0 and nic_mac) else mac()
        p = port_common(p, m, kind != 'pc' or k == 0)
        if k == 0 and kind in ('pc', 'server'):
            if ip:
                p = set_tag(p, 'IP', ip)
                p = set_tag(p, 'SUBNET', mask)
                p = set_tag(p, 'PORT_DHCP_ENABLE', 'false')
                if dns:
                    p = set_tag(p, 'PORT_DNS', dns)
            else:
                p = set_tag(p, 'PORT_DHCP_ENABLE', 'true')
        return p

    def ex(b, sn):
        if kind in ('pc', 'server'):
            b = set_tag(b, 'GATEWAY', gateway or '')
            b = re.sub(r'(<DNS_CLIENT>\s*)(<SERVER_IP/>|<SERVER_IP>[^<]*</SERVER_IP>)',
                       lambda m: f'{m.group(1)}<SERVER_IP>{dns or ""}</SERVER_IP>', b, count=1)
            if not ip:
                b = re.sub(r'<DHCP_CLIENT>\s*<PORT_DATA_MAP/>\s*</DHCP_CLIENT>',
                           '<DHCP_CLIENT>\n      <PORT_DATA_MAP>\n       <PORT_DATA_ENTRY>\n'
                           '        <PORT>FastEthernet0</PORT>\n       </PORT_DATA_ENTRY>\n'
                           '      </PORT_DATA_MAP>\n     </DHCP_CLIENT>', b, count=1)
        if extra:
            b = extra(b)
        return b
    return make_device(kind, name, x, y, build_addr=build_addr, port_fn=pf, extra=ex)


# ------------------------------------------------------------------ layout
# Company A on the left, mirrored for Company B on the right; ISP in the middle,
# Internet zone on top. Mirror: x' = MIRROR - x.
MIRROR = 1760
POS = {
    'HQ': (560, 500), 'HQ-SW': (420, 500), 'HQ-COL': 280, 'HQ-ROWS': [360, 430, 500, 570, 640],
    'BR1': (160, 820), 'BR1-SW': (160, 930), 'BR1-ROW': [32, 117, 203, 288],
    'BR2': (560, 820), 'BR2-SW': (560, 930), 'BR2-ROW': [432, 517, 603, 688],
    'ROW-Y': 1040,
}


def mx(c, x):
    return x if c['code'] == 'UL' else MIRROR - x


# ------------------------------------------------------------------ build devices
LINKS = []


def link(a, ap, b, bp, kind='straight', dce=None):
    LINKS.append(dict(a=a, ap=ap, b=b, bp=bp, kind=kind, dce=dce))


phone_macs, pc_macs = {}, {}
for c in D.COMPANIES:
    phone_macs[c['code']] = {(s, p): mac() for s in (1, 2, 3) for p in (1, 2)}
    pc_macs[c['code']] = {(s, p): mac() for s in (1, 2, 3) for p in (1, 2)}

for c in D.COMPANIES:
    code = c['code']
    for s, tag, city in c['sites']:
        rname = D.hn(code, tag)
        rx, ry = POS[tag]
        hq = s == 1
        plan = {2: dict(), 0: dict(ip=D.add(next(l for l in D.wan_links(c) if l[0] == s)[2], 1),
                                    mask='255.255.255.252', dce=True),
                1: dict(ip=D.add(next(l for l in D.wan_links(c) if l[1] == s)[2], 2), mask='255.255.255.252')}
        if hq:
            plan[3] = dict(ip=f"{c['uplink']}.2", mask='255.255.255.252')
        ios_device('router', rname, mx(c, rx), ry,
                   lambda sn, c=c, s=s: D.company_router(c, s, sn, phone_macs[c['code']], pc_macs[c['code']])[1],
                   plan, domain=c['domain'])
        swname, swcfg, vl = (lambda r: r)(D.company_switch(c, s))
        sx, sy = POS[f'{tag}-SW']
        used = {0: {}, 1: {}, 2: {}, 3: {}, 24: {}}
        if hq:
            used[4] = {}
        ios_device('switch', swname, mx(c, sx), sy, lambda sn, L=swcfg: L, used, vlans=vl, domain=c['domain'])
        link(rname, 'FastEthernet0/0', swname, 'GigabitEthernet0/1')
        nets = D.site_nets(c, s)
        # end devices
        names = [D.hn(code, tag, 'PC1'), D.hn(code, tag, 'PC2'), f"PH-{D.ext(c, s, 1)}-{D.INIT}",
                 f"PH-{D.ext(c, s, 2)}-{D.INIT}"]
        if hq:
            names.append(D.hn(code, 'ADMIN', 'PC'))
        if hq:
            coords = [(POS['HQ-COL'], y) for y in POS['HQ-ROWS']]
        else:
            coords = [(x, POS['ROW-Y']) for x in POS[f'{tag}-ROW']]
        for i, nm in enumerate(names):
            ex_, ey = coords[i]
            ex_ = mx(c, ex_)
            if i < 2:
                host_device('pc', nm, ex_, ey, nic_mac=pc_macs[code][(s, i + 1)])
                link(swname, f'FastEthernet0/{i + 1}', nm, 'FastEthernet0')
            elif i < 4:
                host_device('phone', nm, ex_, ey, build_addr=phone_macs[code][(s, i - 1)])
                link(swname, f'FastEthernet0/{i + 1}', nm, 'Switch')
            else:
                host_device('pc', nm, ex_, ey, ip=D.add(nets['mgmt'], 10), gateway=D.gw(nets['mgmt']), dns=D.DNS_IP)
                link(swname, 'FastEthernet0/5', nm, 'FastEthernet0')

# ISP routers
ISP_POS = {'KN-WEST': (740, 430), 'KN-EAST': (1020, 430), 'KN-DC': (880, 290)}
for nm, (x, y) in ISP_POS.items():
    out_l = next(l for l in D.isp_links() if l[0] == nm)
    in_l = next(l for l in D.isp_links() if l[1] == nm)
    plan = {0: dict(ip=D.add(out_l[2], 1), mask='255.255.255.252', dce=True),
            1: dict(ip=D.add(in_l[2], 2), mask='255.255.255.252'), 2: dict()}
    cust = D.ISP_ROUTERS[nm]['cust']
    if cust:
        plan[2] = dict(ip=f"{D.COMP[cust]['uplink']}.1", mask='255.255.255.252')
    ios_device('router', D.hn(nm), x, y, lambda sn, nm=nm: D.isp_router(nm, sn)[1], plan, domain=D.ISP['domain'])

dcsw, dccfg, dcvl = D.dc_switch()
ios_device('switch', dcsw, 880, 150, lambda sn: dccfg, {0: {}, 1: {}, 2: {}, 24: {}}, vlans=dcvl, domain=D.ISP['domain'])
link(D.hn('KN-DC'), 'FastEthernet0/0', dcsw, 'GigabitEthernet0/1')


def dns_server(b):
    recs = ''.join(f'\n       <RESOURCE-RECORD>\n        <TYPE>A-REC</TYPE>\n        <NAME>{n}</NAME>\n'
                   f'        <TTL>86400</TTL>\n        <IPADDRESS>{ip}</IPADDRESS>\n       </RESOURCE-RECORD>'
                   for n, ip in D.DNS_RECORDS)
    b = re.sub(r'<DNS_SERVER>.*?</DNS_SERVER>', lambda m: '<DNS_SERVER>\n      <ENABLED>1</ENABLED>\n'
               f'      <NAMESERVER-DATABASE>{recs}\n      </NAMESERVER-DATABASE>\n     </DNS_SERVER>', b,
               count=1, flags=re.S)
    return harden(b, keep=('dns',))


def web_server(b):
    page = esc(D.WEB_PAGE).replace('&gt;', '>')
    b = re.sub(r'(<NAME>index.html</NAME>.*?<TEXT>).*?(</TEXT>)', lambda m: m.group(1) + page + m.group(2), b,
               count=1, flags=re.S)
    return harden(b, keep=('http',))


def harden(b, keep):
    """Turn off every server service the box does not need."""
    def en(tag, inner, on):
        return re.sub(rf'(<{tag}>\s*<{inner}>)\d(</{inner}>)', lambda m: f'{m.group(1)}{1 if on else 0}{m.group(2)}',
                      b, count=1)
    b = en('HTTP_SERVER', 'ENABLED', 'http' in keep)
    b = en('HTTPS_SERVER', 'HTTPSENABLED', 'http' in keep)
    b = en('TFTP_SERVER', 'ENABLED', False)
    b = en('FTP_SERVER', 'ENABLED', False)
    b = en('SYSLOG_SERVER', 'ENABLED', False)
    b = en('NTP_SERVER', 'ENABLED', False)
    b = re.sub(r'<SMTP_ENABLED>1</SMTP_ENABLED>', '<SMTP_ENABLED>0</SMTP_ENABLED>', b, count=1)
    b = re.sub(r'<POP3_ENABLED>1</POP3_ENABLED>', '<POP3_ENABLED>0</POP3_ENABLED>', b, count=1)
    if 'dns' not in keep:
        b = re.sub(r'(<DNS_SERVER>\s*<ENABLED>)\d', r'\g<1>0', b, count=1)
    return b


host_device('server', D.hn('KN', 'DNS'), 770, 40, ip=D.DNS_IP, gateway=D.gw(D.DC_NET), dns=D.DNS_IP, extra=dns_server)
host_device('server', D.hn('KN', 'WEB'), 990, 40, ip=D.WEB_IP, gateway=D.gw(D.DC_NET), dns=D.DNS_IP, extra=web_server)
host_device('pc', D.hn('KN', 'NOC', 'PC'), 1010, 160, ip=D.add(D.NOC_NET, 10), gateway=D.gw(D.NOC_NET), dns=D.DNS_IP)
link(dcsw, 'FastEthernet0/1', D.hn('KN', 'DNS'), 'FastEthernet0')
link(dcsw, 'FastEthernet0/2', D.hn('KN', 'WEB'), 'FastEthernet0')
link(dcsw, 'FastEthernet0/3', D.hn('KN', 'NOC', 'PC'), 'FastEthernet0')

# WAN links
for c in D.COMPANIES:
    tags = {s: t for s, t, _ in c['sites']}
    for a, b_, _net in D.wan_links(c):
        link(D.hn(c['code'], tags[a]), 'Serial0/3/0', D.hn(c['code'], tags[b_]), 'Serial0/3/1', 'serial', dce='a')
    link(D.hn(c['code'], 'HQ'), 'FastEthernet0/1', D.hn(c['isp']), 'FastEthernet0/0', 'cross')
for a, b_, _net in D.isp_links():
    link(D.hn(a), 'Serial0/3/0', D.hn(b_), 'Serial0/3/1', 'serial', dce='a')


# ------------------------------------------------------------------ links xml
def link_xml(l):
    A, B = BYNAME[l['a']], BYNAME[l['b']]
    if l['kind'] == 'serial':
        typ, tail, color = 'eSerial', (f"     <DCEDEV>{A['ref']}</DCEDEV>\n     <DCEPORT>{l['ap']}</DCEPORT>\n"), '#1e59a5'
    else:
        ct = 'eStraightThrough' if l['kind'] == 'straight' else 'eCrossOver'
        typ, tail, color = 'eCopper', f'     <TYPE>{ct}</TYPE>\n', '#6ba72e' if l['kind'] == 'straight' else '#f7990d'
    return ('   <LINK>\n'
            f'    <TYPE>{typ}</TYPE>\n'
            '    <CABLE>\n'
            '     <LENGTH>1</LENGTH>\n'
            '     <FUNCTIONAL>true</FUNCTIONAL>\n'
            f"     <FROM>{A['ref']}</FROM>\n"
            f"     <PORT>{l['ap']}</PORT>\n"
            f"     <TO>{B['ref']}</TO>\n"
            f"     <PORT>{l['bp']}</PORT>\n"
            f"     <FROM_DEVICE_MEM_ADDR>{A['dev']}</FROM_DEVICE_MEM_ADDR>\n"
            f"     <TO_DEVICE_MEM_ADDR>{B['dev']}</TO_DEVICE_MEM_ADDR>\n"
            f'     <FROM_PORT_MEM_ADDR>{mem()}</FROM_PORT_MEM_ADDR>\n'
            f'     <TO_PORT_MEM_ADDR>{mem()}</TO_PORT_MEM_ADDR>\n'
            f'     <GEO_VIEW_COLOR>{color}</GEO_VIEW_COLOR>\n'
            '     <IS_MANAGED_IN_RACK_VIEW>false</IS_MANAGED_IN_RACK_VIEW>\n'
            f'{tail}'
            '    </CABLE>\n'
            '   </LINK>\n')


# ------------------------------------------------------------------ canvas: zones and notes
RECTS = [  # (x1, y1, x2, y2, (r, g, b))
    (10, 300, 742, 1110, (221, 235, 247)),      # Ulduz Logistics
    (1018, 300, 1750, 1110, (226, 239, 218)),   # Yanar Energy
    (700, 255, 1060, 520, (237, 237, 237)),     # KurNet core
    (700, 0, 1110, 235, (252, 228, 214)),       # Internet zone
]
NOTES = [
    (16, 1118, f"Emin Bakhishli | student ID {D.STUDENT_ID} | X = {D.XX} | IT24.1 Final Project: Two Companies, One ISP"),
    (18, 306, f"ULDUZ LOGISTICS (Company A)  10.{D.X}.0.0/16  OSPF 10, area 0, MD5\nCME on UL-HQ-EB, ext 1s{D.XX}p, PAT on UL-HQ-EB"),
    (1026, 306, f"YANAR ENERGY (Company B)  10.{D.X + 100}.0.0/16  OSPF 20, area 0, MD5\nCME on YE-HQ-EB, ext 2s{D.XX}p, PAT on YE-HQ-EB"),
    (706, 258, f"KURNET ISP  100.{D.X}.0.0/16\nOSPF 100, area 0, MD5"),
    (706, 4, f"INTERNET ZONE  VLAN 100  {D.DC_NET}/24\nDNS {D.DNS_IP}  |  {D.WEB_NAME} = {D.WEB_IP}"),
    (1016, 205, f"NOC VLAN 99  {D.NOC_NET}/24"),
]
for c in D.COMPANIES:
    for s, tag, city in c['sites']:
        n = D.site_nets(c, s)
        txt = (f"{tag} {city}\nV10 {n['data']}/24\nV20 {n['voice']}/24\nV99 {n['mgmt']}/24\n"
               f"ext {D.ext(c, s, 1)}, {D.ext(c, s, 2)}")
        rx, ry = POS[tag]
        if tag == 'HQ':
            nx, ny = mx(c, 470) - (0 if c['code'] == 'UL' else 0), 560
        else:
            nx, ny = mx(c, rx + 70), ry - 70
        if c['code'] == 'YE':
            nx -= 60
        NOTES.append((nx, ny, txt))
bc = D.COMP[D.BLOCK['company']]
NOTES.append((mx(bc, 250), 700, f"ACL BLOCK-{D.BLOCK['caller']}-{D.BLOCK['callee']} on {D.hn(bc['code'], 'BR1')} Fa0/0.20\n"
                                 f"phone {D.BLOCK['caller']} cannot call {D.BLOCK['callee']}"))
NOTES.append((790, 560, f"GRE Tunnel0 UL-HQ-EB 10.{D.X}.254.1 <-> YE-HQ-EB 10.{D.X}.254.2\n"
                        "inter-company calls (dial-peer) ride inside it"))


def rect_xml(r):
    x1, y1, x2, y2, (cr, cg, cb) = r
    return (f' <RECTANGLE uuid="{uid()}">\n   <TopLeftX>{x1}</TopLeftX>\n   <TopLeftY>{y1}</TopLeftY>\n'
            f'   <BottomRightX>{x2}</BottomRightX>\n   <BottomRightY>{y2}</BottomRightY>\n   <Color>\n'
            f'    <Red>{cr}</Red>\n    <Green>{cg}</Green>\n    <Blue>{cb}</Blue>\n   </Color>\n'
            '   <Filled OUTLINECOLOR="#7f8c9a" OUTLINED="true">1</Filled>\n   <RECTCLUSTERID>1-1</RECTCLUSTERID>\n'
            f'   <MEM_ADDR>{mem()}</MEM_ADDR>\n   <DevicePlacement_ShapeName></DevicePlacement_ShapeName>\n'
            f'   <DevicePlacement_ShapeX>{(x1 + x2) / 2}</DevicePlacement_ShapeX>\n'
            f'   <DevicePlacement_ShapeY>{(y1 + y2) / 2}</DevicePlacement_ShapeY>\n'
            '   <DevicePlacement_ShapeZ>0.21</DevicePlacement_ShapeZ>\n  </RECTANGLE>\n')


def note_xml(x, y, z, text, cluster='1-1'):
    return (f'   <NOTE uuid="{uid()}">\n    <X>{x}</X>\n    <Y>{y}</Y>\n    <Z>{z}</Z>\n'
            f'    <TEXT translate="true">{esc(text)}</TEXT>\n    <NOTECLUSTERID>{cluster}</NOTECLUSTERID>\n'
            f'    <MEM_ADDR>{mem()}</MEM_ADDR>\n   </NOTE>\n')


# ------------------------------------------------------------------ assemble
def assemble():
    head = LAB[:LAB.find('<DEVICES>') + len('<DEVICES>')]
    out = [head, '\n']
    out += [d['block'] if d['block'].startswith('<DEVICE>') else d['block'] for d in DEVICES]
    out.append('  </DEVICES>\n  <LINKS>\n')
    out += [link_xml(l) for l in LINKS]
    out.append('  </LINKS>\n')
    rest = LAB[LAB.find('</LINKS>') + len('</LINKS>'):]
    rest = rest.replace('<DESCRIPTION translate="true"></DESCRIPTION>\n </NETWORK>',
                        f'<DESCRIPTION translate="true">{esc("IT24.1 Final Project, " + D.STUDENT)}</DESCRIPTION>\n </NETWORK>', 1)
    # physical workspace: drop old device nodes, add ours
    ps, pe = rest.find('<PHYSICALWORKSPACE>'), rest.find('</PHYSICALWORKSPACE>')
    pw = rest[ps:pe]
    pw = re.sub(r'[ \t]*<NODE>\s*<X>[^<]*</X>\s*<Y>[^<]*</Y>\s*<TYPE>6</TYPE>.*?</NODE>\n', '', pw, flags=re.S)
    i = pw.find('<NAME translate="true">Rack</NAME>')
    j = pw.find('<CHILDREN>', i) + len('<CHILDREN>')
    pw = pw[:j] + '\n' + ''.join(rack_nodes) + pw[j:]
    i = pw.find('<NAME translate="true">Corporate Office</NAME>')
    j = pw.find('<CHILDREN>', i) + len('<CHILDREN>')
    pw = pw[:j] + '\n' + ''.join(floor_nodes) + pw[j:]
    notes = ''.join(note_xml(x, y, 40000 + k, t) for k, (x, y, t) in enumerate(NOTES))
    notes += ''.join(note_xml((r[0] + r[2]) / 2, (r[1] + r[3]) / 2, 0.21, '', '') for r in RECTS)
    pw = re.sub(r'<NOTES>.*?</NOTES>|<NOTES/>', lambda m: f'<NOTES>\n{notes}  </NOTES>', pw[::-1], count=1,
                flags=re.S)[::-1] if False else replace_last_notes(pw, notes)
    rest = rest[:ps] + pw + rest[pe:]
    rest = re.sub(r'<RECTANGLES>.*?</RECTANGLES>|<RECTANGLES/>',
                  lambda m: '<RECTANGLES>\n ' + ''.join(rect_xml(r) for r in RECTS) + ' </RECTANGLES>', rest, count=1,
                  flags=re.S)
    rest = re.sub(r'<ELLIPSES>.*?</ELLIPSES>', '<ELLIPSES/>', rest, count=1, flags=re.S)
    rest = re.sub(r'<COMMAND_LOGS>.*?</COMMAND_LOGS>', '<COMMAND_LOGS/>', rest, count=1, flags=re.S)
    out.append(rest)
    return ''.join(out)


def replace_last_notes(pw, notes):
    k = pw.rfind('<NOTES>')
    e = pw.find('</NOTES>', k) + len('</NOTES>')
    return pw[:k] + '<NOTES>\n' + notes + '  </NOTES>' + pw[e:]


if __name__ == '__main__':
    dst = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(HERE), 'Emin_Bakhishli_FinalProject.pkt')
    xml = assemble()
    open(os.path.join(HERE, 'out.xml'), 'w', encoding='utf-8', newline='').write(xml)
    data = ptcodec.encode(xml.encode('utf-8'))
    open(dst, 'wb').write(data)
    cdir = os.path.join(HERE, 'configs')
    os.makedirs(cdir, exist_ok=True)
    for n, L in CONFIGS.items():
        open(os.path.join(cdir, f'{n}.txt'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print('devices', len(DEVICES), 'links', len(LINKS), 'xml', len(xml), '->', dst, len(data))
