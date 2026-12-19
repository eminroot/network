"""Decode a Packet Tracer-saved .pkt and diff each IOS device's running
config against the config we generated (configs/<host>.txt).

usage: python compare_saved.py <saved.pkt> [out.xml]
"""
import re, sys, os, html
import ptcodec

HERE = os.path.dirname(os.path.abspath(__file__))


def load_xml(path, cache):
    if cache and os.path.exists(cache) and os.path.getmtime(cache) > os.path.getmtime(path):
        return open(cache, encoding='utf-8').read()
    xml = ptcodec.decode(open(path, 'rb').read()).decode('utf-8')
    if cache:
        open(cache, 'w', encoding='utf-8').write(xml)
    return xml


def devices(xml):
    for m in re.finditer(r'<DEVICE>(.*?)</DEVICE>', xml, re.S):
        d = m.group(1)
        name = html.unescape(re.search(r'<NAME[^>]*>(.*?)</NAME>', d, re.S).group(1))
        run = re.search(r'<RUNNINGCONFIG>(.*?)</RUNNINGCONFIG>', d, re.S)
        start = re.search(r'<STARTUPCONFIG>(.*?)</STARTUPCONFIG>', d, re.S)
        def lines(block):
            if not block:
                return []
            return [html.unescape(x) for x in re.findall(r'<LINE>(.*?)</LINE>', block.group(1), re.S)]
        yield name, lines(run), lines(start), d


def norm(lines):
    out = []
    for l in lines:
        s = l.rstrip()
        if not s.strip() or s.strip() == '!':
            continue
        out.append(s)
    return out


SECRETS = re.compile(r'^(\s*)(enable secret|password|username \S+ secret|username \S+ password)\b.*')


def key(l):
    m = SECRETS.match(l)
    if m:
        return m.group(1) + m.group(2) + ' <hidden>'
    return l


def main():
    src = sys.argv[1]
    cache = sys.argv[2] if len(sys.argv) > 2 else None
    xml = load_xml(src, cache)
    for name, run, start, body in devices(xml):
        cfgp = os.path.join(HERE, 'configs', name + '.txt')
        if not os.path.exists(cfgp):
            continue
        mine = norm(open(cfgp, encoding='utf-8').read().splitlines())
        theirs = norm(run)
        # compare with section context: track parent line for indented lines
        def ctx(lines):
            res, parent = [], ''
            for l in lines:
                if l.startswith(' '):
                    res.append(parent + ' >> ' + key(l.strip()))
                else:
                    parent = key(l)
                    res.append(parent)
            return res
        a, b = ctx(mine), ctx(theirs)
        sa, sb = set(a), set(b)
        missing = [x for x in a if x not in sb]
        extra = [x for x in b if x not in sa]
        print('=' * 70)
        print(f'{name}: mine {len(a)} lines, PT running {len(b)} lines, startup {len(norm(start))}')
        if missing:
            print('  -- in my config but NOT in PT running config:')
            for x in missing:
                print('     ', x)
        if extra:
            print('  ++ in PT running config but not in mine:')
            for x in extra:
                print('     ', x)


if __name__ == '__main__':
    main()
