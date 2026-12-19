import re,sys,glob,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from ptany import decode_any
base=r"C:/Program Files/Cisco Packet Tracer 9.0.1/saves"
files=sorted(glob.glob(base+'/**/*.pkt',recursive=True),key=os.path.getsize)
out=open('templates/notes_scan.txt','w',encoding='utf-8')
for f in files:
    try:
        x=decode_any(open(f,'rb').read()).decode('utf-8','replace')
    except Exception as e:
        continue
    ver=re.search(r'<VERSION>([^<]*)</VERSION>',x).group(1)
    hasnote='<NOTE>' in x
    hasrect=bool(re.search(r'<RECTANGLES>\s*<',x))
    haspoly=bool(re.search(r'<ELLIPSES>\s*<',x))
    if hasnote or hasrect:
        out.write(f'{ver}\t{hasnote}\t{hasrect}\t{haspoly}\t{os.path.getsize(f)}\t{f}\n'); out.flush()
        if ver.startswith(('8','9')) and hasrect and hasnote:
            open('templates/sample_v9_annot.xml','w',encoding='utf-8').write(x)
out.write('DONE\n')
