"""Run one .cir through KiCad's ngspice.dll in this process; print meas results as JSON. usage: run.py deck.cir [param=value ...]"""
import os,sys,ctypes as ct,re,json,tempfile
from pathlib import Path
d=Path(r'C:/Program Files/KiCad/10.0/bin');h=os.add_dll_directory(str(d));lib=ct.CDLL(str(d/'ngspice.dll'));log=[]
CB1=ct.CFUNCTYPE(ct.c_int,ct.c_char_p,ct.c_int,ct.c_void_p);CB2=ct.CFUNCTYPE(ct.c_int,ct.c_int,ct.c_bool,ct.c_bool,ct.c_int,ct.c_void_p)
cb_a=CB1(lambda s,i,u:(log.append(s.decode('utf8','replace')),0)[1]);cb_b=CB1(lambda s,i,u:0);cb_c=CB2(lambda *x:0)
lib.ngSpice_Init(cb_a,cb_b,cb_c,None,None,None,None)
def cmd(s): return lib.ngSpice_Command(s.encode())
deck=Path(sys.argv[1]).resolve();txt=deck.read_text();ov=dict(x.split('=',1) for x in sys.argv[2:] if '=' in x and not x.startswith('--'))
for k,v in ov.items():
    txt,n=re.subn(r'(?m)^(\.param\s+%s\s*=\s*)\S+'%re.escape(k),lambda m:m.group(1)+v,txt)
    if n!=1: print(json.dumps({'error':f'param {k} matched {n}'}),flush=True);os._exit(2)
for k,o in(('tend','3.499'),('tdip','1.999')):
    if k in ov: txt=txt.replace('at='+o,'at=%.6f'%(float(ov[k])-.001))
work=deck.parent.parent/'work';work.mkdir(exist_ok=True)
f=work/f'{deck.stem}_{os.getpid()}.cir';f.write_text(txt);os.chdir(work)
cmd('source '+f.as_posix())
res={}
for s in log:
    m=re.match(r'\s*(?:stdout|stderr)?\s*([a-z_][\w]*)\s*=\s*([-+0-9.eE]+)\b',s)
    if m:
        try:res[m.group(1)]=float(m.group(2))
        except ValueError:pass
bad=[s for s in log if re.search(r'rror|imestep|bort|ingular|failed|nknown|no such|out of interval',s)]
print(json.dumps({'res':res,'bad':bad[:8]}))
if '--log' in sys.argv: print('\n'.join(log))
sys.stdout.flush()
try:f.unlink()
except OSError:pass
os._exit(0)
