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
 cmd('wrdata data.txt v(o) v(pg) i(v1) v(port) i(vsense) v(before) i(lwire) v(gate)')
 sys.exit()
cache.mkdir(exist_ok=True)
z=cache/'slvme16.zip'
if not z.exists():z.write_bytes(urllib.request.urlopen('https://www.ti.com/lit/zip/slvme16',timeout=40).read())
if hashlib.sha256(z.read_bytes()).hexdigest().upper()!='579F929BE36ABE6D44D4D011B82AD2E3C096D5876DB16FC9ABD3C565F462F596':raise RuntimeError('TI archive changed, review before running')
lib=zipfile.ZipFile(z).read('TPS259830LNRGE_PSPICE_TRANS/TPS259830L_TRANS.lib')
with (out/'Live.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['IC','case','bank_or_extra_uF','PG_ms','peak_source_A','Vport_final','max_Q5_W','energy_Q5_J','peak_Q5_A','duration_ms','wire_peak_A','Vgs_max','Vgs_min','solve'])
 for u,v,il,im,I,mode,C in [('U15',12.06,249,511,5,'shorted',2016)]:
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
.tran 10u 180m
.end""".replace('12.06',str(v)).replace('249',str(il)).replace('511',str(im)).replace('2201u',str(C+1)+'u')
   end=.245 if u=='U15' else .18
   if u=='U15':
    deck=deck.replace('V3 logic 0 3.3','Vbias supply 0 24').replace('Rpg logic pg 10k','R91 o pg 33k\nR92 pg 0 10k').replace('dv 0 22n','dv 0 1n').replace('C2 co 0 '+str(C+1)+'u','C2 co 0 1u').replace('Rl o 0 1k',f"""R98 o port 1k
R99 o port 1k
R100 o port 1k
R101 o ref 150k
R102 ref 0 249
R103 port plus 10k
R104 plus 0 10k
C125 o 0 100n
* TL331B open collector approximation, ~1 us input filter
Ebuf buffer 0 plus 0 1
Rflt buffer flt 1k
Cflt flt 0 1n
Bpull pg 0 I=V(pg)*0.02*(0.5+0.5*tanh((V(ref)-V(flt))/.0005))
R93 supply hold 100k
R94 hold 0 33k
R95 supply gate 68k
R96 gate 0 680k
D39 before gate clamp
.model clamp d(bv=12 ibv=5m rs=3)
R107 port 0 4.7k
RMON port 0 45.7k
R97 gate reset 1k
R110 gate slew 330
C109 slew 0 100n
C110 slew 0 220n
M6 hold pg 0 0 ctrl
M7 reset hold 0 0 ctrl
.model ctrl nmos(level=1 vto=1.1 kp=5 rd=.04)
Vsense o d 0
M5 d gate before before fet
.model fet nmos(level=1 vto=2.2 kp=40 rd=.006)
Cgs gate before 4n
Cgd gate d 0.4n
D35 0 before schott
.model schott D(Is=2u Rs=.022 N=1.1)
Coss before d 500p
Rloss before series 50
L9 before series 1u
Rdcr series port .017
Rw port jack .012
Cin jack 0 44u
Lwire jack load .5u
Cport load 0 {C}u
Rl load 0 2.412""").replace('10u 180m','8u 245m')
   else:
    deck=deck.replace('dv 0 22n','dv 0 47n').replace(str(C+1)+'u',str(C+1+(5900 if u=='U17' else 4000))+'u')
    deck=deck.replace('Rl o 0 1k','Rsim before 0 1meg\nVsense o port 0\nRshunt port 0 1meg\nRl port 0 '+str(v/I))
    if mode=='overload':
     deck=deck.replace('.options',f'Bextra port 0 I=V(port)*{.55*I/v}*(.5+.5*tanh((time-.135)/.00001))\n.options')
   if u=='U15':
    deck=deck.replace('Rs src vin 0.02','Rs src pre 0.042\nLtrace pre vin 30n\nCc vin 0 10u')
    if mode=='fast':deck=deck.replace('slew 0 100n','slew 0 60n').replace('slew 0 220n','slew 0 132n').replace('supply 0 24','supply 0 24.24').replace('vto=2.2','vto=1.5')
    if mode=='slow':deck=deck.replace('slew 0 100n','slew 0 110n').replace('slew 0 220n','slew 0 242n').replace('supply 0 24','supply 0 23.76').replace('vto=2.2','vto=3')
    if mode=='shorted':
     deck=deck.replace('Cport load 0','Rbank jack bank .116\nCport bank 0').replace('Lwire jack load .5u','Lwire jack lead .5u\nRlead lead load .012\nVtrip ctl 0 PWL(0 0 80m 0 80.0001m 5)\nSfault load 0 ctl 0 swx\n.model swx SW(Ron=.02 Roff=1e9 Vt=2.5 Vh=.01)').replace('8u 245m','3u 110m')
     end=.11
   key=f'live-{u}-{mode}-{C}'
   (out/(key+'.cir')).write_text(deck)
   with tempfile.TemporaryDirectory() as tmp:
    t=Path(tmp);(t/'test.cir').write_text(deck);(t/'tps.lib').write_bytes(lib)
    try:
     attempts=[]
     for setting in ['method=gear reltol=.005 itl4=200 chgtol=1e-13 trtol=7','method=gear reltol=.003 itl4=100','method=gear reltol=.01 itl4=500 abstol=1n vntol=10u','method=trap reltol=.002 itl4=300','method=gear reltol=.001 itl4=300 maxord=1']:
      import re
      circuit=re.sub(r'\.options .*','.options '+setting,deck)
      (t/'test.cir').write_text(circuit)
      (t/'data.txt').unlink(missing_ok=True)
      try:run=subprocess.run([sys.executable,str(Path(__file__).resolve()),'worker'],cwd=t,capture_output=True,timeout=35)
      except subprocess.TimeoutExpired:continue
      if not (t/'data.txt').exists():continue
      a=np.loadtxt(t/'data.txt',skiprows=1)
      if a.ndim!=2 or not np.isfinite(a).all():continue
      attempts.append((a[-1,0],a,circuit,run.stdout+run.stderr))
      if a[-1,0]>=end-.0001:break
     _,a,circuit,log=max(attempts,key=lambda item:item[0])
     (out/(key+'.cir')).write_text(circuit)
     (out/(key+'.log')).write_bytes(log)
     time,volt,pg,cur,port,ic,before,wire,gate=a.T
     power=np.maximum(0,(volt-before)*ic) if u=="U15" else ic*0
     np.savetxt(out/(key+'.csv'),a[::max(1,len(a)//1500)],delimiter=',',fmt='%.7g',header='s,Vstage,PG_V,I_source_A_negative,Vport,I_pass,Vsource,Iwire,Vgate')
     idx=np.flatnonzero(pg>2)
     row=[u,mode,C,round(time[idx[0]]*1000,3) if len(idx) else '',round(-cur[time>.0011].min(),4),round(port[-1],4),round(power.max(),3),round(float(np.sum((power[1:]+power[:-1])*.5*np.diff(time))),4),round(ic.max(),3),round(time[-1]*1000,4),round(wire.max(),3),round((gate-before).max(),3),round((gate-before).min(),3),'complete' if time[-1]>=end-.0001 else 'INCOMPLETE']
    except Exception as e:row=[u,mode,C,'','','','','','','INCOMPLETE '+str(e)]
    print(row,flush=True);w.writerow(row);f.flush()
