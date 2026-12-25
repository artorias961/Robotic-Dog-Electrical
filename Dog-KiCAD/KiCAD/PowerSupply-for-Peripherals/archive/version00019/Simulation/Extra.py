from pathlib import Path
import os,sys,csv,subprocess,zipfile,hashlib,tempfile,urllib.request
import numpy as np
here=Path(__file__).resolve().parent
out=here/'Results';out.mkdir(exist_ok=True)
cache=Path(os.environ['LOCALAPPDATA'])/'DogB112'
if len(sys.argv)>1:
 import ctypes as ct,os
 from pathlib import Path
 dir=Path('C:/Program Files/KiCad/10.0/bin')
 dl=os.add_dll_directory(str(dir))
 lib=ct.CDLL(str(dir/'ngspice.dll'))
 cb=ct.CFUNCTYPE(ct.c_int,ct.c_char_p,ct.c_int,ct.c_void_p)
 @cb
 def log(a,b,c):
  if b'stderr' in a or b'Error' in a:print(a.decode(errors='replace'))
  return 0
 lib.ngSpice_Init(log,None,None,None,None,None,None)
 def cmd(s):return lib.ngSpice_Command(s.encode())
 cmd('set nomoremode')
 cmd('set wr_singlescale')
 cmd('set wr_vecnames')
 os.environ['PATH']=str(dir)+os.pathsep+os.environ['PATH']
 for cm in (dir.parent/'lib/ngspice').glob('*.cm'):
  buf=ct.create_unicode_buffer(1024)
  ct.windll.kernel32.GetShortPathNameW(str(cm),buf,1024)
  cmd('codemodel '+buf.value.replace(chr(92),'/'))
 cmd('set ngbehavior=psa')
 cmd('set noaskquit')
 cmd('source test.cir')
 cmd('run')
 cmd('wrdata data.txt v(o) v(pg) i(v1)')
 sys.exit()
cache.mkdir(exist_ok=True)
z=cache/'slvme16.zip'
if not z.exists():z.write_bytes(urllib.request.urlopen('https://www.ti.com/lit/zip/slvme16',timeout=40).read())
if hashlib.sha256(z.read_bytes()).hexdigest().upper()!='579F929BE36ABE6D44D4D011B82AD2E3C096D5876DB16FC9ABD3C565F462F596':raise RuntimeError('TI archive changed, review before running')
lib=zipfile.ZipFile(z).read('TPS259830LNRGE_PSPICE_TRANS/TPS259830L_TRANS.lib')
with (out/'TI-extra.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['switch','load','uF','PG_ms','peak_after_1p1ms_A','final_V','min_after_85ms_V','status'])
 for u,v,il,im,I in [('U15',12.06,249,511,5),('U12',5.1,412,1000,3),('U17',3.384,412,1000,3)]:
  for mode,C in ([('resistive',470),('resistive',0)] if u=='U15' else [('overload',470)] if u=='U17' else []):
   deck="""TPS259830L startup
.include tps.lib
V1 src 0 12.06
Rs src vin 0.02
V2 en 0 pwl(0 0 1m 0 1.01m 2.8)
V3 logic 0 3.3
Rpg logic pg 10k
Ril il 0 249
Rim im 0 511
C1 dv 0 22n
Resr o co 0.02
C2 co 0 2201u
Rl o 0 1k
Rit it 0 1g
Rnr nr 0 1g
X1 dv en 0 il im vin vin vin vin it nr o o o o o o o o 0 pg 0 TPS259830LNRGE
.options method=gear reltol=0.002 itl4=300 trtol=5
.tran 10u 120m
.end""".replace('12.06',str(v)).replace('249',str(il)).replace('511',str(im)).replace('2201u',str(C+1)+'u')
   if u=='U15':deck=deck.replace('dv 0 22n','dv 0 10n')
   if mode=='resistive':deck=deck.replace('1k',str(v/I))
   else:
    r=.02 if mode=='short' else v/(I*(1.55 if mode=='overload' else 1))
    deck=deck.replace('.options',f'Vstep ctrl 0 PWL(0 0 80m 0 80.01m 3)\nLwire o load 0.5u\nSload load 0 ctrl 0 loadsw\n.model loadsw SW(Ron={r} Roff=1e8 Vt=1.5 Vh=0.05)\n.options')
   key=f'extra-{u}-{mode}-{C}'
   (out/(key+'.cir')).write_text(deck)
   with tempfile.TemporaryDirectory() as tmp:
    t=Path(tmp);(t/'test.cir').write_text(deck);(t/'tps.lib').write_bytes(lib)
    try:
     attempts=[]
     for setting in ['method=gear reltol=.003 itl4=100','method=trap reltol=.004 itl4=500 chgtol=1e-13','method=gear reltol=.005 itl4=500 gmin=1e-10','method=gear reltol=.003 itl4=100','method=gear reltol=.01 itl4=500 abstol=1n vntol=10u','method=trap reltol=.002 itl4=300','method=gear reltol=.001 itl4=300 maxord=1']:
      import re
      circuit=re.sub(r'\.options .*','.options '+setting,deck)
      (t/'test.cir').write_text(circuit)
      (t/'data.txt').unlink(missing_ok=True)
      try:run=subprocess.run([sys.executable,str(Path(__file__).resolve()),'worker'],cwd=t,capture_output=True,timeout=20)
      except subprocess.TimeoutExpired:continue
      if not (t/'data.txt').exists():continue
      a=np.loadtxt(t/'data.txt',skiprows=1)
      if a.ndim!=2 or not np.isfinite(a).all():continue
      attempts.append((a[-1,0],a,circuit,run.stdout+run.stderr))
      if a[-1,0]>=.1199:break
     _,a,circuit,log=max(attempts,key=lambda item:item[0])
     (out/(key+'.cir')).write_text(circuit)
     (out/(key+'.log')).write_bytes(log)
     time,volt,pg,cur=a.T
     np.savetxt(out/(key+'.csv'),a[::max(1,len(a)//800)],delimiter=',',fmt='%.7g',header='s,Vout,PG_V,I_source_A_negative')
     idx=np.flatnonzero(pg>2)
     row=[u,mode,C,round(time[idx[0]]*1000,3) if len(idx) else '',round(-cur[time>.0011].min(),3),round(volt[-1],4),round(volt[time>.085].min(),4) if time[-1]>.085 else '',f'INCOMPLETE {time[-1]*1000:.4f} ms' if time[-1]<.1199 else 'PG high' if pg[-1]>2 else 'PG low']
    except Exception as e:row=[u,mode,C,'','','','','INCOMPLETE '+type(e).__name__]
    print(row,flush=True);w.writerow(row);f.flush()

