# IT24.1 Final Project: status for future sessions

Emin Bakhishli, student ID 240104003, X = 03, initials EB.
Last updated 15 December 2026.

Course: IT24.1 Introduction to Telecommunications, instructor Novruz Bahramov.
Brief: `IT24.1_Final_Project.docx`. Sample topology from the brief: `FINAL PROJECT TELECOOMUNICATION.png` (example only, ours is our own).

---

## 1. Where things stand

| Item | State |
|---|---|
| Lab file | **Done.** `Emin_Bakhishli_FinalProject.pkt` in this folder (version 5). Saved by Packet Tracer 9.0.1.0858 on 14 Dec 2026 at 19:14, 176,941 bytes, shows the Packet Tracer icon. |
| Backup | `build/saved_v5.pkt` is an identical copy. Older versions: `build/saved_v4.pkt`, `build/saved_v3.pkt`, `build/saved_v2.pkt`. |
| Config check | Every generated IOS command was accepted by PT. `build/diff_v4.txt` only shows IOS defaults and lines PT adds by itself (section 10). |
| Testing | Every brief item was tested on 14 Dec, with screenshots in `screenshots/`, including the full topology (`01_topology.jpg`). Four screenshots are still from v2 (same config, see 2.2). |
| Presentation | **Done (15 Dec).** `Emin_Bakhishli_FinalProject.pptx` in this folder: 13 slides plus a backup IP plan, two explainer slides (Packets, Calls) that say in plain words what each device does, animated packet flows on the Internet, Voice and ACL maps, speaker notes on every slide. Speech: `Desktop/speech.pdf`, about 6 minutes. Built from `presentation/` (section 12). |
| Submission | Package ready (18 Dec): `Desktop/Emin_Bakhishli_FinalProject/` holds the .pkt and .pptx, and `Desktop/Emin_Bakhishli_FinalProject.zip` has that folder inside. Both files are byte-identical to the ones here. Not sent. Deadline 20 December 2026. |

### Teacher's email (14 Dec): requirement check

| Requirement | Status |
|---|---|
| Own lab: two companies, each with an HQ and at least two branches, joined through an ISP | Ulduz Logistics and Yanar Energy, each HQ + 2 branches, through KurNet |
| OSPF, default routing, NAT, DHCP, DNS, IP phones, initial config and security, at least one ACL | all present and tested (section 2.1) |
| Topology in the brief is only an example, design must be unique | own names, cities, domains, addressing, layout, VLAN 21 trick, GRE bonus (section 3) |
| IP addresses and phone numbers based on the last two digits of the ID (03) | 10.3.0.0/16, 10.103.0.0/16, 100.3.0.0/16; extensions 11031 to 23032 all carry 03 |
| All device passwords test123 | enable secret, user admin, console and VTY on all 16 routers and switches are test123. Since v4 the OSPF authentication key is also test123 (it was EB03ospf), so no other secret exists in any config |
| File names | `Emin_Bakhishli_FinalProject.pkt` and `Emin_Bakhishli_FinalProject.pptx` both done |
| Email | to novruz.bahramov@bhos.edu.az, subject `IT24.1 Final Project – Emin Bakhishli`, by 20 Dec 2026 (not sent) |
| Defense | be able to explain every config: sections 7, 8 and 13 |

### What changed in v5 (14 Dec)

- Removed the network description (File, Network Description). It popped up as "IT24.1 Final Project, Emin Bakhishli" every time the file opened. The file now opens straight to the topology. Startup configs PT saved still match the build line for line (`build/diff_v5.txt`).

### What changed in v4 (14 Dec, after the email)

- OSPF MD5 key changed from `EB03ospf` to `test123` on all 18 serial interfaces, so every secret in the file is test123. Nothing else changed: the router configs PT saved match the build exactly (`build/diff_v4.txt`). Retested after reloading: KurNet OSPF neighbors FULL with the new key, branch phones register and call HQ across the serial links (`08e`).

### What changed in v3 (14 Dec)

- **Admin PCs now open the website.** The brief says every PC opens the website by name. `access-list 1` (PAT) on UL-HQ-EB and YE-HQ-EB now also permits the HQ admin VLAN (10.3.19.0/24 and 10.103.19.0/24). Tested from both admin PCs.
- **Plain canvas notes.** The notes are short and factual: student line, company titles, site VLANs and extensions, ISP and Internet zone, GRE tunnel, and one ACL line on YE-BR1. Nothing animated or decorative anywhere in the file (PT's `ANIMATION` flag is just its normal preference).
- **Simpler web page.** It shows the name, "Welcome to www.eminbakhishli.az" and "IT24.1 Final Project: Two Companies, One ISP".
- **DNS:** the extra `www.kurnet.az` record is gone. Records left: `www.eminbakhishli.az`, `eminbakhishli.az`, `dns.kurnet.az`.

Packet Tracer may still be open with a test session (calls, simulation events, one PC was power-cycled by accident). Close it and answer **No** to "save your network". The file on disk is the tested one.

---

## 2. Test status

### 2.1 Tested on the final v3 file (14 Dec)

| Brief item | What was checked | Result | Screenshot |
|---|---|---|---|
| 4.1 Security | SSH v2 as `admin` from YE-ADMIN-PC-EB to YE-BR1-SW-EB 10.103.29.2 across the WAN, banner shown, enable works | works | `02_ssh_admin_to_ye_br1_sw_vlans_trunk_portsec.jpg` |
| 4.1 Security | SSH from data PC YE-HQ-PC1-EB (10.103.10.11) to the same switch | `% Connection refused by remote host` | `02b_ssh_refused_from_data_pc.jpg` |
| 4.2 Switching | `show vlan brief`, trunk Gi0/1 with native 333 and allowed 10,20-21,99,333, port-security on Fa0/1-4 | ok | `02_...` |
| 4.3 OSPF | UL-HQ-EB and UL-BR1-EB: neighbors FULL, O routes to the other sites | ok | `04b_...`, `05_...` |
| Default route | UL-BR1-EB: `O*E2 0.0.0.0/0 via 10.3.255.1`, gateway of last resort set | ok | `04b_ul_br1_default_route_from_ospf.jpg` |
| 4.9 OSPF auth | `show ip ospf interface serial0/3/1` on UL-BR1-EB: "Message digest authentication enabled" | ok | `04c_ospf_md5_on_ul_br1_serial.jpg` |
| 4.4 PAT | `show ip nat translations` on UL-HQ-EB: branch PCs (10.3.20.11, 10.3.30.12) and the admin PC (10.3.19.10) all as 100.3.10.2 | ok | `05_ul_hq_pat_translations_and_phones.jpg` |
| 4.5 DHCP | UL-BR2-PC1-EB `ipconfig /all`: 10.3.30.12, gateway and DHCP server 10.3.30.1, DNS 100.3.200.53, suffix ulduzlogistics.az | ok | `06a_dhcp_and_nslookup_ul_br2_pc1.jpg` |
| 4.6 DNS + web | nslookup and browser by name from UL-BR1-PC1, UL-BR2-PC1, UL-ADMIN-PC, YE-ADMIN-PC | ok | `06a_...`, `06b_website_by_name_ul_br1_pc1.jpg`, `06c_website_by_name_ul_admin_pc.jpg`, `06d_website_by_name_ye_admin_pc.jpg` |
| 4.7 Voice | All 6 Ulduz phones registered (log on UL-HQ-EB). Call 11031 to 12031 (HQ to Ganja) connected | ok | `05_...`, `07a_call_11031_to_12031_ulduz_hq_branch.jpg` |
| Bonus | Call 11032 to 21032 between the companies connected. In simulation the voice crosses KurNet as GRE (protocol 0x2f, 100.3.20.2 to 100.3.10.2) with the private packet inside | ok | `07b_call_11032_to_21032_between_companies.jpg`, `07c_voice_between_companies_inside_gre.jpg` |
| 4.8 ACL | 22032 calls 21031. Phones say Connected (signalling goes through the CME), deny counters rise 0, 2, 3 in both directions | ok | `08a_acl_blocked_call_counters.jpg`, `08b_blocked_call_21031_display.jpg` |
| 4.8 ACL | Simulation, RTP only: both voice streams stop at YE-BR1-EB. PT's own text: inbound BLOCK-22032-21031 denies 10.103.22.32 to 10.103.12.31, outbound denies the reverse | ok | `08c_acl_rtp_dropped_pdu_detail.jpg`, `08c2_acl_rtp_dropped_reverse_direction.jpg`, `08d_acl_rtp_events_stop_at_ye_br1.jpg` |
| 4.8 ACL | Allowed call 22031 to 21031 connected | ok | `08f_allowed_call_21031_display.jpg` |

Small things seen while testing (all normal PT behaviour): the first DNS query from a PC can time out once while ARP warms up, then works. The PC command prompt pauses long output at `--More--` and eats the next key.

### 2.2 Screenshots still from v2 (same config, taken 7 Dec)

The parts below did not change between v2 and v3, so these are still valid, but they include the Windows taskbar. Crop them or retake if wanted.

- `03_ye_hq_phones_registered_dhcp.jpg`, `04_ye_hq_ospf_static_routes_interfaces.jpg`
- `08g_allowed_call_22032_to_21032_counters.jpg`, `08h_allowed_call_21032_display.jpg`

### 2.3 Done since: topology and allowed-call RTP (v4 file)

- `01_topology.jpg`: whole topology, stitched from two captures at the same zoom.
- `08e_allowed_call_22031_to_21031_rtp_arrives.jpg`: simulation, RTP only. 21031's voice passes YE-BR1-EB to PH-22031 and 22031's voice passes YE-BR1-EB and YE-HQ-EB to PH-21031. Compare with `08d`, where the blocked pair stops at YE-BR1-EB.
- Optional only: retake `08g`/`08h` without the taskbar.

After testing, close PT with **No** to saving.

### 2.4 Final recheck on the submitted file (18 Dec)

A copy of the final `.pkt` (same bytes) was opened in PT 9.0.1 and closed without saving.

- Opens straight to the topology, no popup.
- UL-HQ-EB: both OSPF neighbors FULL on the MD5 serial links, all 6 Ulduz phones registered, default route to 100.3.10.1 and 10.103.0.0/16 through the tunnel.
- YE-BR1-EB: both OSPF neighbors FULL, `O*E2 0.0.0.0/0` learned from YE-HQ.
- UL-BR2-PC1-EB: DHCP address 10.3.30.11, `nslookup www.eminbakhishli.az` answers 100.3.200.80, the page opens by name (first load blank while ARP warms up, as in section 10).
- 11032 calls 21032 across the GRE tunnel: Connected.
- 22032 calls 21031: Connected, both deny lines of BLOCK-22032-21031 count up each way (2, then 3). Then 22032 calls 21032: Connected, the deny counters stay at 3 while the permit line keeps rising.

---

## 3. Uniqueness rules, how we met them

| Rule | Ours |
|---|---|
| X = last two digits of the student ID | 240104003, so X = 03 (IP octet 3, extension digits 03) |
| Company A 10.X.0.0/16 | 10.3.0.0/16 |
| Company B 10.(X+100).0.0/16 | 10.103.0.0/16 |
| ISP 100.X.0.0/16 | 100.3.0.0/16 |
| Extensions: company + site + X + phone | 11031, 11032, 12031 ... 23032 |
| Hostnames end with initials | every device ends in `-EB` |
| Full name in every banner | every router and switch, see below |
| Own names and layout | company names, domains, cities, mirrored layout are ours |

Differences from the brief's example topology (for the defense): ISP is a 3-router triangle, not a 4-router diamond; each company is a ring (HQ, BR1, BR2) with two paths per site, not hub and spoke; Internet zone sits above the ISP with a NOC PC; the ACL is in Company B, branch to HQ; GRE tunnel, admin PCs and VLAN 21 are extra.

Kept on purpose (decided 14 Dec): the third-octet plan per site (.10/.11/.19, .20/.21/.29, .30/.31/.39) follows the brief's sample table. With X = 03 the networks are still our own, and renumbering would mean retesting everything and retaking every screenshot. If asked: the brief's rule is X in the first octets, and the sample plan is a clean, readable scheme.

Banner example (all devices use this shape):
`YE-HQ-EB | Yanar Energy headquarters Baku | Authorized access only, all activity is logged | Owner: Emin Bakhishli (240104003) | IT24.1 Final Project`

---

## 4. Names

| | Company A | Company B | ISP |
|---|---|---|---|
| Name | Ulduz Logistics (UL) | Yanar Energy (YE) | KurNet (KN) |
| Domain | ulduzlogistics.az | yanarenergy.az | kurnet.az |
| Block | 10.3.0.0/16 | 10.103.0.0/16 | 100.3.0.0/16 |
| OSPF | process 10, area 0 | process 20, area 0 | process 100, area 0 |
| HQ | Baku | Baku | |
| BR1 | Ganja | Lankaran | |
| BR2 | Sumqayit | Shaki | |
| CME | UL-HQ-EB, 10.3.11.1 | YE-HQ-EB, 10.103.11.1 | |
| Routers | | | KN-WEST-EB (to UL), KN-EAST-EB (to YE), KN-DC-EB (Internet zone) |
| Internet zone | | | KN-DNS-EB 100.3.200.53, KN-WEB-EB 100.3.200.80 |
| Website | | | `www.eminbakhishli.az` |

---

## 5. Devices, ports and layout

45 devices: 9 Cisco 2811 routers, 7 Catalyst 2960-24TT switches, 15 PCs (PC-PT), 12 Cisco 7960 IP phones, 2 servers (Server-PT).

| Per company site | Devices |
|---|---|
| Every site | router, switch, PC1, PC2, two 7960 phones |
| HQ only | admin PC in VLAN 99 (`UL-ADMIN-PC-EB`, `YE-ADMIN-PC-EB`) |

Naming: `UL-HQ-EB` (router), `UL-HQ-SW-EB` (switch), `UL-HQ-PC1-EB`, `UL-HQ-PC2-EB`, `PH-11031-EB` (phone by extension), `UL-ADMIN-PC-EB`. Same for BR1, BR2 and YE. ISP: `KN-WEST-EB`, `KN-EAST-EB`, `KN-DC-EB`, `KN-DC-SW-EB`, `KN-DNS-EB`, `KN-WEB-EB`, `KN-NOC-PC-EB`.

Port map:

| Link | Ports |
|---|---|
| Router to switch (router-on-a-stick trunk) | router Fa0/0 to switch Gi0/1 |
| Switch access ports | Fa0/1 PC1, Fa0/2 PC2, Fa0/3 phone 1, Fa0/4 phone 2, Fa0/5 admin PC (HQ only) |
| Unused | every other Fa0/x and Gi0/2: shut down, VLAN 999 |
| Company WAN triangle | each router's S0/3/0 (DCE, clock rate 2000000) to the next router's S0/3/1: HQ to BR1, BR1 to BR2, BR2 to HQ |
| HQ uplinks | UL-HQ-EB Fa0/1 to KN-WEST-EB Fa0/0, YE-HQ-EB Fa0/1 to KN-EAST-EB Fa0/0 (copper cross-over) |
| ISP triangle | KN-WEST S0/3/0 to KN-EAST S0/3/1, KN-EAST S0/3/0 to KN-DC S0/3/1, KN-DC S0/3/0 to KN-WEST S0/3/1 |
| Internet zone | KN-DC-EB Fa0/0 to KN-DC-SW-EB Gi0/1 (trunk 99, 100), switch Fa0/1 DNS, Fa0/2 Web, Fa0/3 NOC PC |

Canvas layout: Ulduz Logistics on the left (light blue area), KurNet in the middle (grey area, Internet zone at the top, ISP triangle below), Yanar Energy on the right (dashed frame), mirrored so both HQs face the ISP. Branches sit along the bottom. Every site has a note with its VLAN subnets and extensions, the ACL note sits at YE-BR1, a GRE note sits under the ISP, and the bottom left note carries name, ID and X.

---

## 6. IP plan

### 6.1 Sites

| Site | Data VLAN 10 | Voice VLAN 20 | Voice VLAN 21 | Mgmt VLAN 99 | Extensions |
|---|---|---|---|---|---|
| UL-HQ Baku | 10.3.10.0/24 | 10.3.11.0/24 | | 10.3.19.0/24 | 11031, 11032 |
| UL-BR1 Ganja | 10.3.20.0/24 | 10.3.21.0/24 | | 10.3.29.0/24 | 12031, 12032 |
| UL-BR2 Sumqayit | 10.3.30.0/24 | 10.3.31.0/24 | | 10.3.39.0/24 | 13031, 13032 |
| YE-HQ Baku | 10.103.10.0/24 | 10.103.11.0/24 | 10.103.12.0/24 (VOICE-EXEC, phone 21031) | 10.103.19.0/24 | 21031, 21032 |
| YE-BR1 Lankaran | 10.103.20.0/24 | 10.103.21.0/24 | 10.103.22.0/24 (VOICE-LOBBY, phone 22032) | 10.103.29.0/24 | 22031, 22032 |
| YE-BR2 Shaki | 10.103.30.0/24 | 10.103.31.0/24 | | 10.103.39.0/24 | 23031, 23032 |

Pattern: site s uses 10.o2.(10s).0 data, 10.o2.(10s+1).0 voice, 10.o2.(10s+9).0 management, same as the brief's sample.

Host numbers in every subnet: `.1` router subinterface (gateway), `.2` switch SVI (VLAN 99), `.10` admin PC (HQ, static), PCs lease from `.11`, phones from `.31`.

Fixed phone addresses (needed by the ACL):

| Phone | VLAN | Address | Why fixed |
|---|---|---|---|
| 21031 (YE-HQ, "CEO") | 21 | 10.103.12.31 | only host in VLAN 21, pool starts at .31 |
| 22032 (YE-BR1, "lobby") | 21 | 10.103.22.32 | only host in VLAN 21, pool starts at .32 |
| 21032 | 20 | 10.103.11.32 | pool starts at .32 |
| 22031 | 20 | 10.103.21.31 | pool starts at .31 |

Other sites: the two phones get .31 and .32 in boot order.

### 6.2 Point-to-point links (/30)

| Link | Network | S0/3/0 end (DCE) | S0/3/1 end |
|---|---|---|---|
| UL-HQ to UL-BR1 | 10.3.255.0/30 | HQ .1 | BR1 .2 |
| UL-BR1 to UL-BR2 | 10.3.255.4/30 | BR1 .5 | BR2 .6 |
| UL-BR2 to UL-HQ | 10.3.255.8/30 | BR2 .9 | HQ .10 |
| YE-HQ to YE-BR1 | 10.103.255.0/30 | HQ .1 | BR1 .2 |
| YE-BR1 to YE-BR2 | 10.103.255.4/30 | BR1 .5 | BR2 .6 |
| YE-BR2 to YE-HQ | 10.103.255.8/30 | BR2 .9 | HQ .10 |
| KN-WEST to KN-EAST | 100.3.0.0/30 | WEST .1 | EAST .2 |
| KN-EAST to KN-DC | 100.3.0.4/30 | EAST .5 | DC .6 |
| KN-DC to KN-WEST | 100.3.0.8/30 | DC .9 | WEST .10 |

| Link | Network | Addresses |
|---|---|---|
| UL-HQ Fa0/1 to KN-WEST Fa0/0 | 100.3.10.0/30 | KN-WEST .1, UL-HQ .2 (PAT address of Ulduz) |
| YE-HQ Fa0/1 to KN-EAST Fa0/0 | 100.3.20.0/30 | KN-EAST .1, YE-HQ .2 (PAT address of Yanar) |
| GRE Tunnel0 | 10.3.254.0/30 | UL-HQ .1, YE-HQ .2 (source Fa0/1, destination the other HQ's .2) |

### 6.3 ISP LANs

| Network | Use | Addresses |
|---|---|---|
| 100.3.200.0/24, VLAN 100 | Internet zone | KN-DC Fa0/0.100 .1, DNS .53, Web .80 |
| 100.3.99.0/24, VLAN 99 | KurNet NOC | KN-DC Fa0/0.99 .1, KN-DC-SW SVI .2, NOC PC .10 |

### 6.4 VLANs and router IDs

| VLAN | Name | Where |
|---|---|---|
| 10 | DATA | all company sites |
| 20 | VOICE | all company sites |
| 21 | VOICE-EXEC / VOICE-LOBBY | YE-HQ / YE-BR1 only |
| 99 | MGMT (NOC at KurNet) | everywhere |
| 100 | INTERNET-ZONE | KurNet DC switch |
| 333 | NATIVE (no hosts) | every trunk |
| 999 | PARKING | every unused port |

OSPF router IDs: Ulduz 3.1.s.1 (HQ 3.1.1.1, BR1 3.1.2.1, BR2 3.1.3.1), Yanar 3.2.s.1, KurNet 3.100.0.1 (WEST), 3.100.0.2 (EAST), 3.100.0.3 (DC).

---

## 7. Services: what, how, how to show it

Full configs: `build/configs/<HOSTNAME>.txt` (these are exactly what PT loaded). Quote short excerpts from them on the slides.

### 4.1 Initial configuration and security (every router and switch)

```
hostname YE-HQ-EB
service password-encryption
security passwords min-length 6            (routers)
login block-for 120 attempts 3 within 60   (routers)
login on-failure log / login on-success log (routers)
enable secret test123
username admin secret test123
ip ssh version 2
ip ssh time-out 60
no ip domain-lookup
ip domain-name yanarenergy.az
banner motd #... Owner: Emin Bakhishli (240104003) ...#
line con 0: exec-timeout 5 0, password test123, logging synchronous, login
line vty 0 4 (switches also 5 15): exec-timeout 5 0, password test123, login local,
    transport input ssh, access-class 10 in
access-list 10 permit 10.103.19.0 0.0.0.255   (and .29, .39: the three mgmt VLANs)
```
Descriptions on every used interface (trunks, subinterfaces, WAN links, access ports with the device name).
Switch access ports: `switchport port-security` sticky, max 1 (PC) or 2 (phone port), violation shutdown, portfast, bpduguard. Unused ports: VLAN 999 and shutdown. Trunks: native VLAN 333, allowed list, `switchport nonegotiate`.
Show: SSH login from the admin PC with the banner (have it), SSH refused from a data PC (to capture), `show running-config` excerpt.

### 4.2 Switching

Router-on-a-stick: `interface FastEthernet0/0.10`, `encapsulation dot1Q 10`, gateway `.1`; same for 20, 21 where used, 99; `Fa0/0.333` with `encapsulation dot1Q 333 native` and no address.
Switch trunk Gi0/1: `switchport mode trunk`, `native vlan 333`, `allowed vlan 10,20,99,333` (plus 21 at YE-HQ and YE-BR1), `nonegotiate`.
Phone ports: `switchport access vlan 10` + `switchport voice vlan 20` (or 21).
Show: `show vlan brief`, `show interfaces trunk`, `show port-security`, router `show ip interface brief`.

### 4.3 Routing (OSPF)

Each company runs its own OSPF (10 and 20), KurNet runs OSPF 100, all area 0, all separate. LAN subinterfaces are `passive-interface`. Networks are announced with exact wildcards (/24 LANs, /30 links). The ISP does not run OSPF with customers: each HQ has a static default to its ISP edge.
Show: `show ip ospf neighbor` (FULL), `show ip route` (O routes).

### Default routing

HQ: `ip route 0.0.0.0 0.0.0.0 100.3.10.1` (UL) / `100.3.20.1` (YE), plus `default-information originate` under OSPF. Branches learn `O*E2 0.0.0.0/0` from their HQ.
Show: branch `show ip route` with the O*E2 line (to capture), HQ `S* 0.0.0.0/0` (have it in 04).

### 4.4 NAT / PAT

```
ip nat inside source list 1 interface FastEthernet0/1 overload
access-list 1 permit 10.3.10.0 0.0.0.255   (and 10.3.20.0, 10.3.30.0, 10.3.19.0: data VLANs of all sites plus the HQ admin VLAN)
```
`ip nat inside` on every LAN subinterface and both serials of the HQ (branch traffic enters the HQ through the serials), `ip nat outside` on Fa0/1. Voice VLANs and the branch management VLANs are left out on purpose. The HQ admin VLAN is included so the admin PCs can open the website too.
Show: `show ip nat translations` after a PC opens the website (have it in 05).

### 4.5 DHCP

Pools live on each site router (a WAN cut does not stop local DHCP, and no helper address is needed).
```
ip dhcp excluded-address 10.103.10.1 10.103.10.10
ip dhcp pool YE-HQ-DATA
 network 10.103.10.0 255.255.255.0
 default-router 10.103.10.1
 dns-server 100.3.200.53
 domain-name yanarenergy.az
ip dhcp pool YE-HQ-VOICE
 network 10.103.11.0 255.255.255.0
 default-router 10.103.11.1
 option 150 ip 10.103.11.1        (branches point option 150 at their HQ CME too)
```
Show: `ipconfig /all` on a PC, `show ip dhcp binding` on a router (have both).

### 4.6 DNS and website by name

KN-DNS-EB records: `www.eminbakhishli.az` and `eminbakhishli.az` to 100.3.200.80, `dns.kurnet.az` to 100.3.200.53. KN-WEB-EB serves a custom page that names the student, X and the path it took. Every service the servers do not need (FTP, TFTP, syslog, NTP, email, and HTTP on the DNS server) is turned off. DC-PROTECT on KN-DC Fa0/0.100 lets only DNS, HTTP/HTTPS and ping reach the servers.
Show: `nslookup www.eminbakhishli.az`, browser by name (have both).

### 4.7 Voice (CME)

```
telephony-service
 max-ephones 10
 max-dn 10
 ip source-address 10.103.11.1 port 2000
ephone-dn 1
 number 21031          (ephone-dn 1 to 6: 21031, 21032, 22031, 22032, 23031, 23032)
ephone 1
 device-security-mode none
 mac-address 0007.ECF2.D998
 type 7960
 button 1:1
```
One CME per company on the HQ router. Branch phones get option 150 = HQ voice gateway and register over the serial WAN. Extensions are fixed to phones by MAC (no auto assign), so the numbers match the device names.
Show: `show ephone registered` or `show telephony-service ephone` (have YE in 03), calls HQ to branch (YE in 08e to 08h; UL to capture).

### 4.8 ACL: the blocked pair

Story: the lobby phone in Lankaran (22032) must not reach the CEO phone at Baku HQ (21031). Everything else keeps working.

On YE-BR1-EB:
```
ip access-list extended BLOCK-22032-21031
 remark Lobby phone 22032 and CEO phone 21031 may not talk
 deny ip host 10.103.22.32 host 10.103.12.31
 deny ip host 10.103.12.31 host 10.103.22.32
 permit ip any any
interface FastEthernet0/0.21
 ip access-group BLOCK-22032-21031 in
 ip access-group BLOCK-22032-21031 out
```

Why it sits there: Fa0/0.21 carries only phone 22032, so the ACL can never touch anyone else. In and out together cover both directions of the voice stream. The final `permit ip any any` keeps all other traffic, including 22032's own registration with the CME and its calls to anyone else.

Why VLAN 21 exists: an ACL needs fixed addresses. Packet Tracer's DHCP server has no per-MAC reservations and the 7960 cannot take a static address, so with two phones in one voice VLAN the .31 and .32 swap depending on boot order. Putting each phone of the pair alone in its own small voice VLAN makes its address the same every time.

What PT shows (important for the defense): the blocked call still says "Connected" on both phones. Call setup is SCCP between each phone and the CME (10.103.11.1), which the ACL does not touch; only the voice itself (RTP, phone to phone) is dropped. So the proof is the dropped RTP, not the phone display.

How to prove it again:
1. On YE-BR1-EB: `clear access-list counters`.
2. 22032 calls 21031 and the call is answered.
3. `show access-lists` on YE-BR1-EB: the two deny lines count up (`08a`).
4. Simulation mode, Edit Filters, Misc tab: show only RTP. Press play: RTP from 10.103.22.32 stops at YE-BR1-EB, and the PDU details say the ACL dropped it (`08c`, `08d`).
5. Allowed calls: 22031 calls 21031 and RTP arrives (`08e`, `08f`); 22032 calls 21032 and only the permit line counts (deny 0, permit 10, `08g`, `08h`).

### 4.9 Bonus: calls between the companies, OSPF authentication

Inter-company calls: the ISP does not carry private 10.x addresses (anti-spoofing on both sides drops them), so the two HQ routers build a GRE tunnel between their public addresses:
```
interface Tunnel0                         (UL-HQ-EB; YE-HQ-EB mirrors it with .2 and 100.3.10.2)
 ip address 10.3.254.1 255.255.255.252
 tunnel source FastEthernet0/1
 tunnel destination 100.3.20.2
ip route 10.103.0.0 255.255.0.0 10.3.254.2
dial-peer voice 2 voip
 destination-pattern 2....
 session target ipv4:10.103.11.1
```
YE-HQ-EB has `dial-peer voice 1 voip`, `destination-pattern 1....`, `session target ipv4:10.3.11.1` and a route to 10.3.0.0/16 through the tunnel. Branches reach the other company through their HQ's default route.
OSPF authentication: every serial link in all three OSPF domains has `ip ospf authentication message-digest` and `ip ospf message-digest-key 1 md5 test123`.
Show: inter-company call (to capture), `show ip ospf interface` (optional), adjacencies FULL (have it).

---

## 8. Security choices (for the security slide)

| Choice | Why |
|---|---|
| test123 everywhere, with `enable secret` and `service password-encryption` | brief requires test123; secret is hashed, line passwords are not stored in clear text |
| `security passwords min-length 6`, `login block-for 120 attempts 3 within 60`, login logging | slows password guessing, leaves a trace (routers; PT's 2960 has no such commands) |
| SSH v2 only, local user admin, `transport input ssh` | no Telnet, credentials encrypted on the wire |
| VTY `access-class 10`: only the three management VLANs | users in data or voice VLANs cannot even try to log in |
| `exec-timeout 5 0`, `ip ssh time-out 60` | idle sessions close |
| `no ip domain-lookup` | a typo does not hang the CLI on a DNS lookup |
| Unused ports shut, VLAN 999 | nobody plugs into a free port and lands in a real VLAN |
| Port-security sticky, violation shutdown, portfast + bpduguard | a foreign device or a rogue switch shuts the port |
| Native VLAN 333 with no hosts, allowed VLAN list, `nonegotiate` | stops VLAN hopping and DTP tricks on trunks |
| Separate data, voice, management VLANs; VLAN 1 SVI shut | users never share a segment with phones or device management |
| PAT only for data VLANs and the HQ admin VLAN | phones and switch management never get Internet access |
| `INTERNET-IN` on each HQ uplink | drops private and loopback sources from the ISP (anti-spoofing) |
| `CUST-UL-IN` / `CUST-YE-IN` on KurNet edges | ISP accepts only the customer's own public address (BCP38) |
| `DC-PROTECT` in front of the servers | only DNS, web and ping reach the Internet zone |
| Server hardening | only the needed service runs on each server |
| `no cdp enable` on the ISP links | device details are not leaked to the provider |
| OSPF MD5 and passive LAN interfaces | no rogue router can join OSPF; no hellos on user VLANs |
| BLOCK-22032-21031 | the required call restriction, placed where it cannot hit anything else |

---

## 9. Quick test commands

Router: `show ip interface brief`, `show ip ospf neighbor`, `show ip route`, `show ip nat translations`, `show ip dhcp binding`, `show ephone registered`, `show access-lists`, `show interfaces tunnel 0`, `show ip ospf interface s0/3/0`.
Switch: `show vlan brief`, `show interfaces trunk`, `show port-security`, `show port-security interface fa0/3`.
PC: `ipconfig /all`, `ping 100.3.200.80`, `nslookup www.eminbakhishli.az`, Web Browser `http://www.eminbakhishli.az`, `ssh -l admin <switch mgmt IP>` (only from an admin PC).
Login to any device: user `admin`, password `test123`, enable `test123`.

---

## 10. Packet Tracer notes and quirks

- `build/diff_v3.txt` lists what PT shows differently from our configs. All harmless: `mtu 1476` on Tunnel0 (PT default), `no ip address` on Fa0/0.333, PT's own `ip access-list extended sl_def_acl` (not applied anywhere, do not delete it or worry about it), port-security `maximum 1` and `violation shutdown` hidden because they are defaults, sticky MACs learned in the running config, VLAN ranges shown as `10,20-21,99,333`.
- PT's 2960 IOS has no `login block-for` and no `security passwords min-length`, so those are on routers only. Be ready to say so.
- PT refuses `description` on Tunnel0, so the tunnel is the one used interface without a description.
- Text notes on the canvas must not contain `<` or `>`: PT then treats the note as rich text and drops the line breaks.
- First web browser load on a PC can be blank while ARP and DNS warm up. Run `nslookup` or ping once, then load again.
- Double-click devices to open them; a single click sometimes only focuses the window. At far zoom, port labels can cover router icons, so zoom in one step.
- Closing a device window can bring up the "save your network" prompt for the whole file. Answer No or Cancel unless you mean to save.
- The class file from 21 Nov (lab_voIP.pkt) was PT 9.0.1, same as ours. A 9.0 file may not open in an older PT, so if the class machines run another version, check before submitting.

---

## 11. Rebuild pipeline (only if the design must change)

Everything is generated, nothing was typed by hand into PT.

| File | Role |
|---|---|
| `build/design.py` | identity, X, names, addressing, ACL pair, VLAN 21 split, every IOS config |
| `build/build_pkt.py` | builds the PT XML from `build/templates/` (device templates from a PT-saved file), lays out the canvas, writes notes, servers, links, and `configs/*.txt` |
| `build/ptcodec.py` | encrypt and decrypt .pkt files (Twofish-EAX + zlib) |
| `build/compare_saved.py` | decodes a PT-saved .pkt and diffs each device's running config against `configs/<host>.txt` |
| `build/diff_v1.txt`, `build/diff_v2.txt`, `build/diff_v3.txt` | diff results for each build (v3 is final) |
| `build/*_v1.*` | the earlier build, kept for reference |

**Warning:** `python build_pkt.py` with no argument overwrites `Emin_Bakhishli_FinalProject.pkt` with a fresh, not-yet-PT-saved file. To experiment, pass a path: `python build_pkt.py ..\test.pkt`.

Rebuild steps: edit `design.py`, run `python build_pkt.py <out.pkt>` from `build/`, open the file in PT 9.0.1, wait for the devices to boot, save from PT (File, Save), run `python compare_saved.py <out.pkt>`, read the diff (only defaults should appear), then re-test the changed parts.

---

## 12. Presentation (built 15 Dec)

Files: `Emin_Bakhishli_FinalProject.pptx` here (14 slides, 16:9) and the speech `Desktop/speech.pdf` (3 white A4 pages, 782 words and 19 clicks: about 6.2 minutes at 140 words a minute, 6.6 at 130; only a very slow 120 would reach 7). The PPTX speaker notes hold the same text; `[click]` marks each click. Grading for the slides: topology and IP plan 6, every service with proof 8, security choices 3, clarity and design 3, and the defense needs Emin to explain every config himself.

Emin's slide rules, followed: light background, one-word titles, few words (the explanation is in the notes), Open Sans with medium headers, no em or en dashes or dot separators, no icon-plus-text card rows. Design copied from the Guarai white deck (`Desktop/SAD_Presentation_Team05_backup_2026-12-03.zip`): same paddings, title size, tiles, chips, footer and page numbers. Ulduz is blue and Yanar green, as on the PT canvas; orange only for what is dropped.

| # | Slide | Shows | Clicks |
|---|---|---|---|
| 1 | Opening | title, name, ID, school; a dot runs through a small drawing of the two rings and the ISP triangle by itself | 0 |
| 2 | Topology | the PT canvas (`01_topology.jpg`); 2 companies, 3 ISP routers, 12 phones, 45 devices | 0 |
| 3 | Addressing | the three /16s with X in blue, the third-octet table, extension anatomy 1 1 03 1 | 0 |
| 4 | Switching | VLANs 10, 20, 21, 99, 333, 999; show vlan brief, trunk and port-security from YE-BR1-SW-EB | 0 |
| 5 | Routing | OSPF 10, 100, 20; neighbors FULL, static default, O*E2 at a branch, MD5 | 0 |
| 6 | Packets | explainer, a timeline like Guarai's: one web request from PC1, hop by hop (gateway and ARP, VLAN tag, default route from OSPF, PAT, KurNet delivers, reply), with the addresses before and after PAT above | 6 |
| 7 | Internet | map: UL-BR2-PC1 gets its DHCP lease, looks up the site through PAT, opens the page | 3 |
| 8 | Calls | explainer, a ladder: register (option 150), dial, ring, answer, connected through the CME, then the voice phone to phone; last click wraps a call to Yanar in GRE (public 100.3.10.2 to 100.3.20.2 around the private call) | 5 |
| 9 | Voice | map: 11031 calls 12031, then 11032 calls 21032 through the GRE tunnel | 2 |
| 10 | ACL | map: 22032 to the CEO 21031 rings but the voice dies at YE-BR1; 22031 and 21032 still work | 3 |
| 11 | Tests | six proof crops: DHCP, DNS, web page, PAT, both phone displays, ACL counters with the simulation drop | 0 |
| 12 | Security | six measures; SSH works from the admin PC, refused from a data PC; banner with name and ID | 0 |
| 13 | Closing | Thank you, Questions? | 0 |
| 14 | Plan (backup) | the full IP plan, only for questions | 0 |

How it is built (`presentation/`):

- Slides are HTML at 1920x1080 in `deck/project/slides`, styled by `deck/project/deck.css`; `deck.json` holds the order.
- `tools/netmap.py` writes the three map slides (geometry, tests, timings, notes); `tools/explain.py` writes Packets and Calls, where every step stays on screen and the packet waits between clicks. `tools/crops.py` cuts the proof pictures from `../screenshots` into `img/shots`.
- `tools/build_anim_pptx.py` (adapted from the Guarai build) renders each slide in Chrome as one picture, and each click step as transparent pictures with native PowerPoint animations: the chip, tags and result fade in, each packet dot follows a motion path, and the next test clears the previous one. The cover dot starts with the slide.
- `tools/speech_pdf.py` turns the notes into the speech PDF.
- `python build.py` rebuilds everything, then copies the PPTX here and `speech.pdf` to the Desktop. `python build.py --check` also renders previews and lists the animations PowerPoint reads. Needs Chrome, PowerPoint for the check, and internet for the Open Sans font.
- Checked 15 Dec: PowerPoint reads 19 click steps (Packets 6, Internet 3, Calls 5, Voice 2, ACL 3) plus the cover dot, and PowerPoint video exports showed every dot on its path, the explainer steps building up, and PAT, GRE and the drop marker on time.
- The slides are pictures, so text cannot be edited inside PowerPoint: change the HTML (or `netmap.py` for the map slides) and run `python build.py`.

Screenshots in `screenshots/` (1456x819 unless noted):

| File | Shows |
|---|---|
| `02_ssh_admin_to_ye_br1_sw_vlans_trunk_portsec.jpg` | SSH from the YE admin PC to YE-BR1-SW-EB, banner, VLANs incl. 21, trunk native 333, port-security |
| `03_ye_hq_phones_registered_dhcp.jpg` | YE-HQ-EB: OSPF FULL, all 6 YE phones registering (21031 at 10.103.12.31, 22032 at 10.103.22.32), banner, `show ip dhcp binding` |
| `04_ye_hq_ospf_static_routes_interfaces.jpg` | OSPF neighbors FULL, routing table with O, S*, tunnel route, interfaces |
| `05_ul_hq_pat_translations_and_phones.jpg` | UL-HQ-EB: OSPF FULL, all 6 UL phones registering, banner, `show ip nat translations` (10.3.20.12 to 100.3.10.2 for DNS and web) |
| `06a_dhcp_and_nslookup_ul_br2_pc1.jpg` (1266x844) | UL-BR2-PC1 DHCP lease (`ipconfig /all`) and nslookup |
| `06b_website_by_name_ul_br1_pc1.jpg` | the website opened by name from the branch PC |
| `08a_acl_blocked_call_counters.jpg` | blocked call, deny counters on YE-BR1-EB |
| `08b_blocked_call_21031_display.jpg` (411x327) | 21031 display during the blocked call (shows Connected, see 4.8) |
| `08c_acl_rtp_dropped_pdu_detail.jpg` | simulation PDU detail: RTP dropped by the ACL |
| `08d_acl_rtp_events_stop_at_ye_br1.jpg` | simulation event list: RTP stops at YE-BR1-EB |
| `08e_allowed_call_22031_to_21031_rtp_arrives.jpg` | allowed call, RTP arrives |
| `08f_allowed_call_21031_display.jpg` (411x327) | 21031 display, allowed call |
| `08g_allowed_call_22032_to_21032_counters.jpg` | 22032 calls 21032, only the permit line counts |
| `08h_allowed_call_21032_display.jpg` (411x327) | 21032 display, allowed call |

---

## 13. Defense questions to prepare

- **Where does X appear?** 10.3, 10.103, 100.3, and the 03 in every extension (11031 = company 1, site 1, X 03, phone 1).
- **Why does the blocked call show Connected?** Signalling goes phone to CME and is allowed; only the RTP voice between the two phones is dropped.
- **Why VLAN 21?** The ACL needs fixed addresses; PT DHCP has no reservations and the 7960 has no static IP option.
- **Why the ACL on YE-BR1 Fa0/0.21, in and out?** Closest to 22032, only 22032 lives there, both directions of the voice stream are covered.
- **Why GRE for the bonus?** Private addresses do not cross the ISP; the tunnel carries them between the two public HQ addresses, and the dial-peer targets the other CME's private voice address.
- **Why are the HQ serials `ip nat inside`?** Branch traffic enters the HQ through them and must be translated on the way out.
- **Why are voice and management not in the PAT ACL?** They have no reason to reach the Internet.
- **What does option 150 do?** Tells a phone where its CME (TFTP) is, so it can download its config and register.
- **What does default-information originate need?** A default route in the HQ's own table (the static to KurNet).
- **Why is OSPF not run between the companies and KurNet?** Separate administrative domains; a static default is what real customers get.
- **Why native VLAN 333?** No hosts in it, so double-tagging VLAN hopping through VLAN 1 is not possible.
- **Why max 2 MACs on phone ports?** The phone, plus a PC that could sit behind it.
- **What is sl_def_acl?** PT adds it to router configs by itself, it is not applied to any interface.
- **Why no login block-for on switches?** PT's 2960 IOS does not have the command; routers have it.
- **Why DHCP on every site router?** A WAN failure does not stop local addressing, and no ip helper-address is needed.

---

## 14. Submission checklist

- [x] Lab file named `Emin_Bakhishli_FinalProject.pkt`
- [x] Saved by PT 9.0.1, opens with the PT icon
- [x] Admin PCs open the website (v3)
- [x] Every secret is test123 (v4)
- [x] Screenshots for every service (section 2)
- [x] `Emin_Bakhishli_FinalProject.pptx` and `Desktop/speech.pdf` (15 Dec)
- [x] Submission folder and zip on the Desktop, checked against the originals (18 Dec). `Downloads/VoIP_Tasks_Explained (1).pdf` is the 21 Nov class-lab sheet, not this brief, and has no naming rules
- [ ] Rehearse the speech once with the clicks (about 6 minutes)
- [ ] Confirm the class PT version is 9.0.1
- [ ] Email to novruz.bahramov@bhos.edu.az, subject exactly as the brief: `IT24.1 Final Project – Emin Bakhishli`, both files attached, before 20 December 2026
- [ ] Rehearse sections 7, 8 and 13 for the defense
