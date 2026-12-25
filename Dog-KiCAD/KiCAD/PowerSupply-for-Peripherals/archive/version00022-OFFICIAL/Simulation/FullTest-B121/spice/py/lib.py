import re
from pathlib import Path
B=Path(__file__).resolve().parents[2]/'ref'/'board.txt'
P={}
for l in B.read_text(encoding='utf8').splitlines():
    if l.startswith('NETS'):break
    f=l.split('|')
    if len(f)>=8 and f[0] and not f[0].startswith('PARTS'): P[f[0]]=dict(val=f[1],mpn=f[2],x=float(f[5]),y=float(f[6]),pins=dict(p.split('=',1) for p in f[7].split(' ') if '=' in p))
def R(ref):
    v=P[ref]['val'].split()[0]
    m=re.match(r'^(\d+)k(\d+)$',v)
    if m:return float(m.group(1)+'.'+m.group(2))*1e3
    m=re.match(r'^([\d.]+)([kM]?)$',v);return float(m.group(1))*{'':1,'k':1e3,'M':1e6}[m.group(2)]
def C(ref):
    v=P[ref]['val'].split()[0];m=re.match(r'^(\d+)([unp])(\d*)$',v);return float(m.group(1)+('.'+m.group(3) if m.group(3) else ''))*{'u':1e-6,'n':1e-9,'p':1e-12}[m.group(2)]
def net(ref,pin):return P[ref]['pins'][str(pin)]
if __name__=='__main__':
    for r in 'R1 R2 R3 R4 R5 R6 R7 R8 R34 R88 R110 R111 C42 C44 C81 C97 C126 C129 C109 C110 C13 C78'.split():
        print(r,P[r]['val'],R(r) if r[0]=='R' else C(r),P[r]['pins'])
