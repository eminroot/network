"""Design data and IOS configs for the IT24.1 final project (Two Companies, One ISP).

Everything that depends on the uniqueness rules lives at the top: X, initials,
full name. All device configs are generated from the tables below, so a change
here (company name, addressing, extensions) flows into every device.
"""
import ipaddress

# ---------------------------------------------------------------- identity
STUDENT = 'Emin Bakhishli'
STUDENT_ID = '240104003'
XX = STUDENT_ID[-2:]          # '03'  (used in extensions)
X = int(XX)                   # 3     (used in IP octets)
INIT = 'EB'                   # every hostname ends with -EB
PW = 'test123'                # brief: all passwords test123
OSPF_KEY = 'test123'         # OSPF MD5 key (bonus)
CLOCK = 2000000               # serial DCE clock rate

ISP = dict(code='KN', name='KurNet', domain='kurnet.az', ospf=100)
WEB_NAME = 'www.eminbakhishli.az'
DNS_IP = f'100.{X}.200.53'
WEB_IP = f'100.{X}.200.80'
DC_NET = f'100.{X}.200.0'     # Internet zone (VLAN 100)
NOC_NET = f'100.{X}.99.0'     # ISP NOC / management (VLAN 99)

VL_DATA, VL_VOICE, VL_MGMT, VL_NATIVE, VL_PARK = 10, 20, 99, 333, 999
VL_VOICE2 = 21                # second voice VLAN, only where one phone must have a fixed address
VL_DC = 100

COMPANIES = [
    dict(key='A', num=1, code='UL', name='Ulduz Logistics', domain='ulduzlogistics.az',
         o2=X, ospf=10, isp='KN-WEST', uplink=f'100.{X}.10', tun=(f'10.{X}.254.1', f'10.{X}.254.2'),
         sites=[(1, 'HQ', 'Baku'), (2, 'BR1', 'Ganja'), (3, 'BR2', 'Sumqayit')]),
    dict(key='B', num=2, code='YE', name='Yanar Energy', domain='yanarenergy.az',
         o2=X + 100, ospf=20, isp='KN-EAST', uplink=f'100.{X}.20', tun=(f'10.{X}.254.2', f'10.{X}.254.1'),
         sites=[(1, 'HQ', 'Baku'), (2, 'BR1', 'Lankaran'), (3, 'BR2', 'Shaki')]),
]
COMP = {c['code']: c for c in COMPANIES}

# The ACL pair (4.8): lobby phone at Yanar Energy Lankaran may not call the CEO phone at HQ.
BLOCK = dict(company='YE', site=2, caller='22032', callee='21031')

# Packet Tracer's DHCP server has no per-MAC reservations and the 7960 cannot take a static
# address, so two phones that share a voice VLAN get .31/.32 in whatever order they boot.
# The ACL needs fixed addresses, so each of the two phones in the blocked pair sits alone in
# its own small voice VLAN 21: its pool hands out exactly one address, every time.
SPLIT = {('YE', 1): dict(phone=1, name='VOICE-EXEC', label='Executive voice'),
         ('YE', 2): dict(phone=2, name='VOICE-LOBBY', label='Lobby voice')}


def ext(c, s, p):
    return f"{c['num']}{s}{XX}{p}"


def split(c, s):
    return SPLIT.get((c['code'], s))


def site_nets(c, s):
    o2 = c['o2']
    n = dict(data=f'10.{o2}.{s * 10}.0', voice=f'10.{o2}.{s * 10 + 1}.0', mgmt=f'10.{o2}.{s * 10 + 9}.0')
    if split(c, s):
        n['voice2'] = f'10.{o2}.{s * 10 + 2}.0'
    return n


def phone_vlan(c, s, p):
    sp = split(c, s)
    return VL_VOICE2 if sp and sp['phone'] == p else VL_VOICE


def phone_net(c, s, p):
    return site_nets(c, s)['voice2' if phone_vlan(c, s, p) == VL_VOICE2 else 'voice']


def phone_ip(c, s, p):
    """Fixed only where the phone is alone in its voice VLAN (the pool then starts at
    .3p, so the host part is the last two digits of the extension). None = DHCP order."""
    if not split(c, s):
        return None
    return add(phone_net(c, s, p), 30 + p)


def voice_pools(c, s):
    """(kind, vlan, net, first_free_host) for every voice VLAN of the site."""
    sp = split(c, s)
    nets = site_nets(c, s)
    if not sp:
        return [('voice', VL_VOICE, nets['voice'], 31)]
    other = 3 - sp['phone']
    return [('voice', VL_VOICE, nets['voice'], 30 + other), ('voice2', VL_VOICE2, nets['voice2'], 30 + sp['phone'])]


def gw(net):
    return net[:-1] + '1'


def wan_links(c):
    """Company triangle HQ -> BR1 -> BR2 -> HQ. Each router's S0/3/0 is the DCE end
    towards the next router's S0/3/1. Returns list of (a_site, b_site, net)."""
    o2 = c['o2']
    return [(1, 2, f'10.{o2}.255.0'), (2, 3, f'10.{o2}.255.4'), (3, 1, f'10.{o2}.255.8')]


def isp_links():
    """ISP triangle WEST -> EAST -> DC -> WEST, same S0/3/0 = DCE rule."""
    return [('KN-WEST', 'KN-EAST', f'100.{X}.0.0'), ('KN-EAST', 'KN-DC', f'100.{X}.0.4'),
            ('KN-DC', 'KN-WEST', f'100.{X}.0.8')]


def add(ip, n):
    return str(ipaddress.ip_address(ip) + n)


def hn(*parts):
    return '-'.join(parts + (INIT,))


# ---------------------------------------------------------------- common blocks
def banner(host, role):
    return (f'banner motd #{host} | {role} | Authorized access only, all activity is logged | '
            f'Owner: {STUDENT} ({STUDENT_ID}) | IT24.1 Final Project#')


def header(host, ios, router=True):
    """Packet Tracer's 2960 IOS has no 'security passwords' or 'login block-for' family,
    so switches get them left out (they are kept on every router)."""
    L = ['!', f'version {ios}', 'no service timestamps log datetime msec',
         'no service timestamps debug datetime msec', 'service password-encryption']
    if router:
        L.append('security passwords min-length 6')
    L += ['!', f'hostname {host}', '!']
    if router:
        L += ['login block-for 120 attempts 3 within 60', 'login on-failure log', 'login on-success log', '!']
    L += [f'enable secret {PW}', '!']
    return L


def ssh_block(domain):
    return [f'username admin secret {PW}', '!', 'ip ssh version 2', 'ip ssh time-out 60',
            'no ip domain-lookup', f'ip domain-name {domain}', '!']


def mgmt_acl(nets, remark):
    L = [f'access-list 10 remark {remark}']
    for n in nets:
        L.append(f'access-list 10 permit {n} 0.0.0.255')
    return L


def lines_block(router):
    L = ['line con 0', ' exec-timeout 5 0', f' password {PW}', ' logging synchronous', ' login', '!']
    if router:
        L += ['line aux 0', ' exec-timeout 5 0', ' login local', '!']
    vtys = ['0 4'] if router else ['0 4', '5 15']
    for v in vtys:
        L += [f'line vty {v}', ' exec-timeout 5 0', f' password {PW}', ' login local',
              ' transport input ssh', ' access-class 10 in']
    L += ['!', '!', 'end']
    return L


def ospf_auth():
    return [' ip ospf authentication message-digest', f' ip ospf message-digest-key 1 md5 {OSPF_KEY}']


# ---------------------------------------------------------------- devices
def company_router(c, s, serial_no, phones_mac, pcs_mac):
    """phones_mac[(s, p)] -> MAC used by CME (BUILD_IN_ADDR); pcs_mac[(s, p)] -> PC NIC MAC."""
    tag, city = c['sites'][s - 1][1], c['sites'][s - 1][2]
    host = hn(c['code'], tag)
    o2 = c['o2']
    nets = site_nets(c, s)
    cme = gw(site_nets(c, 1)['voice'])
    hq = s == 1
    role = f"{c['name']} {'headquarters' if hq else 'branch'} {city}"
    L = header(host, '15.1')
    # DHCP: data + voice of this site (local pools so a WAN cut does not stop DHCP).
    # PCs lease from .11, phones from .31 (a single-phone VLAN starts at .3p, see SPLIT).
    sp = split(c, s)
    vpools = voice_pools(c, s)
    L.append(f"ip dhcp excluded-address {gw(nets['data'])} {add(nets['data'], 10)}")
    for kind, vl, net, first in vpools:
        L.append(f"ip dhcp excluded-address {gw(net)} {add(net, first - 1)}")
    L.append('!')
    L += [f'ip dhcp pool {c["code"]}-{tag}-DATA', f" network {nets['data']} 255.255.255.0",
          f" default-router {gw(nets['data'])}", f' dns-server {DNS_IP}', f" domain-name {c['domain']}"]
    for kind, vl, net, first in vpools:
        pname = f'{c["code"]}-{tag}-VOICE' if vl == VL_VOICE else f"{c['code']}-{tag}-{sp['name']}"
        L += ['!', f'ip dhcp pool {pname}', f" network {net} 255.255.255.0",
              f" default-router {gw(net)}", f' option 150 ip {cme}']
    L += ['!', '!', 'no ip cef', 'no ipv6 cef', '!']
    L += ssh_block(c['domain'])
    L += [f'license udi pid CISCO2811/K9 sn {serial_no}', '!', 'spanning-tree mode pvst', '!']
    # interfaces
    links = wan_links(c)
    out_link = next(l for l in links if l[0] == s)     # S0/3/0, DCE
    in_link = next(l for l in links if l[1] == s)      # S0/3/1, DTE
    if hq:
        a, b = c['tun']
        peer = COMP['YE' if c['code'] == 'UL' else 'UL']
        L += ['interface Tunnel0',
              f' ip address {a} 255.255.255.252', ' tunnel source FastEthernet0/1',
              f" tunnel destination {peer['uplink']}.2", '!']
    sw = hn(c['code'], tag, 'SW')
    L += ['interface FastEthernet0/0', f' description Trunk to {sw} Gi0/1', ' no ip address',
          ' duplex auto', ' speed auto', '!']
    subifs = [(VL_DATA, 'data', 'Data'), (VL_VOICE, 'voice', 'Voice')]
    if sp:
        subifs.append((VL_VOICE2, 'voice2', sp['label']))
    subifs.append((VL_MGMT, 'mgmt', 'Management'))
    blk = None
    if c['code'] == BLOCK['company'] and s == BLOCK['site']:
        blk = phone_vlan(c, s, int(BLOCK['caller'][-1]))
    for vl, kind, label in subifs:
        L += [f'interface FastEthernet0/0.{vl}', f' description {tag} {label} VLAN {vl}',
              f' encapsulation dot1Q {vl}', f" ip address {gw(nets[kind])} 255.255.255.0"]
        if hq:
            L.append(' ip nat inside')
        if vl == blk:
            acl = f"BLOCK-{BLOCK['caller']}-{BLOCK['callee']}"
            L += [f' ip access-group {acl} in', f' ip access-group {acl} out']
        L.append('!')
    L += [f'interface FastEthernet0/0.{VL_NATIVE}', f' description Native VLAN {VL_NATIVE}, no hosts',
          f' encapsulation dot1Q {VL_NATIVE} native', '!']
    if hq:
        isp_r = hn(c['isp'])
        L += ['interface FastEthernet0/1', f' description Uplink to {ISP["name"]} {isp_r} Fa0/0',
              f" ip address {c['uplink']}.2 255.255.255.252", ' ip access-group INTERNET-IN in',
              ' ip nat outside', ' duplex auto', ' speed auto', ' no cdp enable', '!']
    else:
        L += ['interface FastEthernet0/1', ' description Unused', ' no ip address', ' duplex auto',
              ' speed auto', ' shutdown', '!']
    nxt = c['sites'][out_link[1] - 1][1]
    prv = c['sites'][in_link[0] - 1][1]
    L += ['interface Serial0/3/0', f" description WAN to {hn(c['code'], nxt)} S0/3/1",
          f" ip address {add(out_link[2], 1)} 255.255.255.252"]
    if hq:
        L.append(' ip nat inside')
    L += ospf_auth() + [f' clock rate {CLOCK}', '!']
    L += ['interface Serial0/3/1', f" description WAN to {hn(c['code'], prv)} S0/3/0",
          f" ip address {add(in_link[2], 2)} 255.255.255.252"]
    if hq:
        L.append(' ip nat inside')
    L += ospf_auth() + ['!']
    L += ['interface Vlan1', ' no ip address', ' shutdown', '!']
    # OSPF
    L += [f"router ospf {c['ospf']}", f" router-id {X}.{c['num']}.{s}.1", ' log-adjacency-changes']
    for vl, kind, label in subifs:
        L.append(f' passive-interface FastEthernet0/0.{vl}')
    for vl, kind, label in subifs:
        L.append(f" network {nets[kind]} 0.0.0.255 area 0")
    L.append(f" network {out_link[2]} 0.0.0.3 area 0")
    L.append(f" network {in_link[2]} 0.0.0.3 area 0")
    if hq:
        L.append(' default-information originate')
    L.append('!')
    if hq:
        peer = COMP['YE' if c['code'] == 'UL' else 'UL']
        L += [f"ip nat inside source list 1 interface FastEthernet0/1 overload"]
    L += ['ip classless']
    if hq:
        L += [f"ip route 0.0.0.0 0.0.0.0 {c['uplink']}.1",
              f"ip route 10.{peer['o2']}.0.0 255.255.0.0 {c['tun'][1]}"]
    L += ['!', 'ip flow-export version 9', '!']
    # ACLs
    if hq:
        # Every PC must open the website, so the HQ admin PC's VLAN 99 is translated too.
        L.append('access-list 1 remark PAT for the data VLANs and the HQ admin VLAN')
        for ss in (1, 2, 3):
            L.append(f"access-list 1 permit {site_nets(c, ss)['data']} 0.0.0.255")
        L.append(f"access-list 1 permit {nets['mgmt']} 0.0.0.255")
    L += mgmt_acl([site_nets(c, ss)['mgmt'] for ss in (1, 2, 3)], 'SSH only from the management VLANs')
    if hq:
        L += ['ip access-list extended INTERNET-IN', ' remark Anti-spoofing on the ISP uplink',
              ' deny ip 10.0.0.0 0.255.255.255 any', ' deny ip 172.16.0.0 0.15.255.255 any',
              ' deny ip 192.168.0.0 0.0.255.255 any', ' deny ip 127.0.0.0 0.255.255.255 any',
              ' permit ip any any']
    if c['code'] == BLOCK['company'] and s == BLOCK['site']:
        bc = COMP[BLOCK['company']]
        caller_ip = phone_ip(bc, int(BLOCK['caller'][1]), int(BLOCK['caller'][-1]))
        callee_ip = phone_ip(bc, int(BLOCK['callee'][1]), int(BLOCK['callee'][-1]))
        assert caller_ip and callee_ip, 'both phones of the blocked pair need a fixed address'
        L += [f"ip access-list extended BLOCK-{BLOCK['caller']}-{BLOCK['callee']}",
              f" remark Lobby phone {BLOCK['caller']} and CEO phone {BLOCK['callee']} may not talk",
              f' deny ip host {caller_ip} host {callee_ip}', f' deny ip host {callee_ip} host {caller_ip}',
              ' permit ip any any']
    L += ['!', banner(host, role), '!']
    if hq:
        L += [f"dial-peer voice {peer['num']} voip",
              f" destination-pattern {peer['num']}....",
              f" session target ipv4:{gw(site_nets(peer, 1)['voice'])}", '!']
        L += ['telephony-service', ' max-ephones 10', ' max-dn 10',
              f" ip source-address {cme} port 2000", '!']
        n = 0
        for ss in (1, 2, 3):
            for p in (1, 2):
                n += 1
                L += [f'ephone-dn {n}', f' number {ext(c, ss, p)}', '!']
        n = 0
        for ss in (1, 2, 3):
            for p in (1, 2):
                n += 1
                L += [f'ephone {n}', ' device-security-mode none', f' mac-address {phones_mac[(ss, p)]}',
                      ' type 7960', f' button 1:{n}', '!']
    L += lines_block(router=True)
    return host, L


def access_port(desc, vlan, voice=None, maxmac=1):
    L = [f' description {desc}', f' switchport access vlan {vlan}', ' switchport mode access']
    if voice:
        L.append(f' switchport voice vlan {voice}')
    L += [' switchport port-security', f' switchport port-security maximum {maxmac}',
          ' switchport port-security mac-address sticky', ' switchport port-security violation shutdown',
          ' spanning-tree portfast', ' spanning-tree bpduguard enable']
    return L


def switch_cfg(host, role, domain, ports, trunk_desc, allowed, mgmt_ip, mgmt_gw, mgmt_nets):
    L = header(host, '15.0', router=False)
    L += ssh_block(domain)
    L += ['spanning-tree mode rapid-pvst', 'spanning-tree extend system-id', '!']
    for i in range(1, 25):
        L.append(f'interface FastEthernet0/{i}')
        L += ports.get(i, [' description Unused, parked in VLAN 999', f' switchport access vlan {VL_PARK}',
                           ' switchport mode access', ' shutdown'])
        L.append('!')
    L += ['interface GigabitEthernet0/1', f' description {trunk_desc}',
          f' switchport trunk native vlan {VL_NATIVE}', f' switchport trunk allowed vlan {allowed}',
          ' switchport mode trunk', ' switchport nonegotiate', '!',
          'interface GigabitEthernet0/2', ' description Unused, parked in VLAN 999',
          f' switchport access vlan {VL_PARK}', ' switchport mode access', ' shutdown', '!',
          'interface Vlan1', ' no ip address', ' shutdown', '!',
          f'interface Vlan{VL_MGMT}', ' description Management SVI', f' ip address {mgmt_ip} 255.255.255.0', '!',
          f'ip default-gateway {mgmt_gw}', '!']
    L += mgmt_acl(mgmt_nets, 'SSH only from the management VLANs')
    L += ['!', banner(host, role), '!']
    L += lines_block(router=False)
    return L


def company_switch(c, s):
    tag, city = c['sites'][s - 1][1], c['sites'][s - 1][2]
    host = hn(c['code'], tag, 'SW')
    nets = site_nets(c, s)
    ports = {}
    sp = split(c, s)
    for p in (1, 2):
        pv = phone_vlan(c, s, p)
        ports[p] = access_port(f"PC {hn(c['code'], tag, f'PC{p}')} data VLAN {VL_DATA}", VL_DATA)
        ports[2 + p] = access_port(f"IP phone {ext(c, s, p)} voice VLAN {pv}", VL_DATA, pv, 2)
    if s == 1:
        ports[5] = access_port(f"Admin PC {hn(c['code'], 'ADMIN', 'PC')} management VLAN {VL_MGMT}", VL_MGMT)
    allowed = f'{VL_DATA},{VL_VOICE},{VL_VOICE2},{VL_MGMT},{VL_NATIVE}' if sp else \
        f'{VL_DATA},{VL_VOICE},{VL_MGMT},{VL_NATIVE}'
    L = switch_cfg(host, f"{c['name']} {tag} {city} access switch", c['domain'], ports,
                   f"Trunk to {hn(c['code'], tag)} Fa0/0", allowed, add(nets['mgmt'], 2), gw(nets['mgmt']),
                   [site_nets(c, ss)['mgmt'] for ss in (1, 2, 3)])
    vlans = [(1, 'default'), (VL_DATA, 'DATA'), (VL_VOICE, 'VOICE')]
    if sp:
        vlans.append((VL_VOICE2, sp['name']))
    vlans += [(VL_MGMT, 'MGMT'), (VL_NATIVE, 'NATIVE'), (VL_PARK, 'PARKING')]
    return host, L, vlans


def dc_switch():
    host = hn('KN', 'DC', 'SW')
    ports = {1: access_port(f"DNS server {hn('KN', 'DNS')} VLAN {VL_DC}", VL_DC),
             2: access_port(f"Web server {hn('KN', 'WEB')} VLAN {VL_DC}", VL_DC),
             3: access_port(f"NOC PC {hn('KN', 'NOC', 'PC')} VLAN {VL_MGMT}", VL_MGMT)}
    allowed = f'{VL_MGMT},{VL_DC},{VL_NATIVE}'
    L = switch_cfg(host, 'KurNet data centre switch (Internet zone)', ISP['domain'], ports,
                   f"Trunk to {hn('KN', 'DC')} Fa0/0", allowed, add(NOC_NET, 2), gw(NOC_NET), [NOC_NET])
    vlans = [(1, 'default'), (VL_MGMT, 'NOC'), (VL_DC, 'INTERNET-ZONE'), (VL_NATIVE, 'NATIVE'), (VL_PARK, 'PARKING')]
    return host, L, vlans


ISP_ROUTERS = {
    'KN-WEST': dict(rid=f'{X}.100.0.1', role='KurNet edge towards Ulduz Logistics', cust='UL'),
    'KN-EAST': dict(rid=f'{X}.100.0.2', role='KurNet edge towards Yanar Energy', cust='YE'),
    'KN-DC': dict(rid=f'{X}.100.0.3', role='KurNet data centre router (Internet zone)', cust=None),
}


def isp_router(name, serial_no):
    info = ISP_ROUTERS[name]
    host = hn(name)
    L = header(host, '15.1')
    L += ['!', 'no ip cef', 'no ipv6 cef', '!']
    L += ssh_block(ISP['domain'])
    L += [f'license udi pid CISCO2811/K9 sn {serial_no}', '!', 'spanning-tree mode pvst', '!']
    links = isp_links()
    out_link = next(l for l in links if l[0] == name)
    in_link = next(l for l in links if l[1] == name)
    nets = []
    if info['cust']:
        c = COMP[info['cust']]
        L += ['interface FastEthernet0/0', f" description Customer link to {c['name']} {hn(c['code'], 'HQ')} Fa0/1",
              f" ip address {c['uplink']}.1 255.255.255.252", f" ip access-group CUST-{c['code']}-IN in",
              ' duplex auto', ' speed auto', ' no cdp enable', '!',
              'interface FastEthernet0/1', ' description Unused', ' no ip address', ' duplex auto', ' speed auto',
              ' shutdown', '!']
        nets.append(f"{c['uplink']}.0")
        passive = ['FastEthernet0/0']
    else:
        L += ['interface FastEthernet0/0', f" description Trunk to {hn('KN', 'DC', 'SW')} Gi0/1", ' no ip address',
              ' duplex auto', ' speed auto', '!',
              f'interface FastEthernet0/0.{VL_MGMT}', f' description NOC management VLAN {VL_MGMT}',
              f' encapsulation dot1Q {VL_MGMT}', f' ip address {gw(NOC_NET)} 255.255.255.0', '!',
              f'interface FastEthernet0/0.{VL_DC}', f' description Internet zone VLAN {VL_DC}',
              f' encapsulation dot1Q {VL_DC}', f' ip address {gw(DC_NET)} 255.255.255.0',
              ' ip access-group DC-PROTECT out', '!',
              f'interface FastEthernet0/0.{VL_NATIVE}', f' description Native VLAN {VL_NATIVE}, no hosts',
              f' encapsulation dot1Q {VL_NATIVE} native', '!',
              'interface FastEthernet0/1', ' description Unused', ' no ip address', ' duplex auto', ' speed auto',
              ' shutdown', '!']
        passive = [f'FastEthernet0/0.{VL_MGMT}', f'FastEthernet0/0.{VL_DC}']
    L += ['interface Serial0/3/0', f" description Core link to {hn(out_link[1])} S0/3/1",
          f" ip address {add(out_link[2], 1)} 255.255.255.252"] + ospf_auth() + [f' clock rate {CLOCK}', '!']
    L += ['interface Serial0/3/1', f" description Core link to {hn(in_link[0])} S0/3/0",
          f" ip address {add(in_link[2], 2)} 255.255.255.252"] + ospf_auth() + ['!']
    L += ['interface Vlan1', ' no ip address', ' shutdown', '!']
    L += [f"router ospf {ISP['ospf']}", f" router-id {info['rid']}", ' log-adjacency-changes']
    L += [f' passive-interface {p}' for p in passive]
    L += [f' network {out_link[2]} 0.0.0.3 area 0', f' network {in_link[2]} 0.0.0.3 area 0']
    for n in nets:
        L.append(f' network {n} 0.0.0.3 area 0')
    if not info['cust']:
        L += [f' network {NOC_NET} 0.0.0.255 area 0', f' network {DC_NET} 0.0.0.255 area 0']
    L += ['!', 'ip classless', '!', 'ip flow-export version 9', '!']
    L += mgmt_acl([NOC_NET], 'SSH only from the KurNet NOC VLAN')
    if info['cust']:
        c = COMP[info['cust']]
        L += [f"ip access-list extended CUST-{c['code']}-IN",
              ' remark Accept only the public address of this customer',
              f" permit ip host {c['uplink']}.2 any", ' deny ip any any']
    else:
        L += ['ip access-list extended DC-PROTECT', ' remark Internet zone: only DNS, web and ping reach the servers',
              f' permit udp any host {DNS_IP} eq domain', f' permit tcp any host {DNS_IP} eq domain',
              f' permit tcp any host {WEB_IP} eq www', f' permit tcp any host {WEB_IP} eq 443',
              ' permit icmp any any', f' permit ip {NOC_NET} 0.0.0.255 {DC_NET} 0.0.0.255',
              ' deny ip any any']
    L += ['!', banner(host, info['role']), '!']
    L += lines_block(router=True)
    return host, L


WEB_PAGE = f"""<html>
<center><font size='+2' color='blue'>{STUDENT}</font></center>
<hr>Welcome to {WEB_NAME}
<p>IT24.1 Final Project: Two Companies, One ISP</p>
</html>"""

DNS_RECORDS = [(WEB_NAME, WEB_IP), ('eminbakhishli.az', WEB_IP), (f"dns.{ISP['domain']}", DNS_IP)]
