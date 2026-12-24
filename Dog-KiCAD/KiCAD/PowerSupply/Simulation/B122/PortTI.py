"""J3 at 5 A: TI TPS259830L transient model with the B1.22 values. Usage: PortTI.py (all cases) or PortTI.py run <case>"""
from pathlib import Path
import os,sys,csv,subprocess,zipfile,hashlib,tempfile,re
import numpy as np
me=Path(__file__).resolve();out=me.parent/'Results';cache=Path(os.environ['LOCALAPPDATA'])/'DogB112'/'slvme16.zip'
SHA='579F929BE36ABE6D44D4D011B82AD2E3C096D5876DB16FC9ABD3C565F462F596'
# name: (R_ILIM, R_IMON, load during start in ohm or 0, step at 150 ms in A or 'short')
CASES={'start no load':(249,511,0,0),'start into 5 A':(249,511,1,0),'step to 5 A':(249,511,0,5),'overload 6.5 A':(249,511,0,6.5),'overload 7.75 A':(249,511,0,7.75),'overload 10 A':(249,511,0,10),'short 20 mohm':(249,511,0,'short'),'B1.18 setting, step to 5 A':(412,1000,0,5)}
SOLVE=['method=gear reltol=.003 itl4=100','method=gear reltol=.01 itl4=500 abstol=1n vntol=10u','method=trap reltol=.004 itl4=500 chgtol=1e-13','method=trap reltol=.002 itl4=300','method=gear reltol=.001 itl4=300 maxord=1','method=gear reltol=.005 itl4=500 gmin=1e-10','method=gear reltol=.02 itl4=1000 abstol=1u vntol=100u gmin=1e-9 maxord=1']
def ng():
    import ctypes as ct
    d=Path('C:/Program Files/KiCad/10.0/bin');os.add_dll_directory(str(d));lib=ct.CDLL(str(d/'ngspice.dll'));cb=ct.CFUNCTYPE(ct.c_int,ct.c_char_p,ct.c_int,ct.c_void_p)
    @cb
    def log(a,b,c):return 0
    lib.ngSpice_Init(log,None,None,None,None,None,None);cmd=lambda s:lib.ngSpice_Command(s.encode())
    for s in('set nomoremode','set wr_singlescale','set wr_vecnames'):cmd(s)
    os.environ['PATH']=str(d)+os.pathsep+os.environ['PATH']
    for cm in (d.parent/'lib/ngspice').glob('*.cm'):
        b=ct.create_unicode_buffer(1024);ct.windll.kernel32.GetShortPathNameW(str(cm),b,1024);cmd('codemodel '+b.value.replace(chr(92),'/'))
    for s in('set ngbehavior=psa','set noaskquit','source test.cir','run','wrdata data.txt v(o) v(pg) i(v1) v(vin)'):cmd(s)
def case(name):
    ril,rim,start,step=CASES[name]
    load='Rl o 0 %g'%(5.0/5 if start else 1000)
    sw='' if not step else 'Vstep ctrl 0 PWL(0 0 150m 0 150.01m 3)\nLwire o load 0.5u\nSload load 0 ctrl 0 loadsw\n.model loadsw SW(Ron=%g Roff=1e8 Vt=1.5 Vh=0.05)\n'%(.02 if step=='short' else 5.0/step)
    # The dead short only converges with one lumped capacitor bank. Its peak source current is a model artefact.
    bank='Resr o co 0.02\nC2 co 0 3300u\n' if step=='short' else 'Resr o co 0.006\nC2 co 0 3000u\nResm o cm 0.002\nC3 cm 0 300u\n'
    deck=f"""J3 {name}
.include tps.lib
V1 src 0 5.1
Rs src vin 0.02
V2 en 0 pwl(0 0 1m 0 1.01m 2.8)
V3 logic 0 3.3
Rpg logic pg 10k
Ril il 0 {ril}
Rim im 0 {rim}
C1 dv 0 47n
{bank}{load}
Rit it 0 1g
Rnr nr 0 1g
X1 dv en 0 il im vin vin vin vin it nr o o o o o o o o 0 pg 0 TPS259830LNRGE
{sw}.options method=gear reltol=.003 itl4=100
.tran 20u 200m
.end"""
    z=cache.read_bytes();assert hashlib.sha256(z).hexdigest().upper()==SHA
    lib=zipfile.ZipFile(cache).read('TPS259830LNRGE_PSPICE_TRANS/TPS259830L_TRANS.lib');best=None
    with tempfile.TemporaryDirectory() as tmp:
        t=Path(tmp);(t/'tps.lib').write_bytes(lib)
        for s in SOLVE:
            (t/'test.cir').write_text(re.sub(r'\.options .*','.options '+s,deck));(t/'data.txt').unlink(missing_ok=True)
            try:subprocess.run([sys.executable,str(me),'ng'],cwd=t,capture_output=True,timeout=40)
            except subprocess.TimeoutExpired:continue
            if not (t/'data.txt').exists():continue
            a=np.loadtxt(t/'data.txt',skiprows=1)
            if a.ndim!=2 or not np.isfinite(a).all():continue
            if best is None or a[-1,0]>best[-1,0]:best=a
            if best[-1,0]>.1999:break
    if best is None:return [name,'','','','','','','NO RESULT']
    T,v,pg,i,vin=best.T;i=-i;pre=T<.149;post=T>.16;idx=np.flatnonzero(pg>2);p=np.interp(T,T,(vin-v)*i)
    np.savetxt(out/('J3 '+name.replace(',','').replace('.','p')+'.csv'),best[::max(1,len(best)//900)],delimiter=',',fmt='%.6g',header='s,Vout,PG,I_source_negative,Vin')
    f=lambda x:round(float(x),3)
    return [name,f(T[idx[0]]*1e3) if len(idx) else 'none',f(i[pre&(T>.0011)].max()),f(v[pre][-1]),f(i[(T>.1499)&(T<.16)].max()) if step and T[-1]>.1501 else '',f(i[-1]),f(v[-1]),f(p[-1]),'PG '+('high' if pg[-1]>2 else 'low')+('' if T[-1]>.1999 else ' INCOMPLETE at %.2f ms'%(T[-1]*1e3))]
if __name__=='__main__':
    if sys.argv[1:2]==['ng']:ng();sys.exit()
    out.mkdir(exist_ok=True)
    if sys.argv[1:2]==['run']:csv.writer(sys.stdout,lineterminator='\n').writerow(case(sys.argv[2]));sys.exit()
    ps=[subprocess.Popen([sys.executable,str(me),'run',c],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True) for c in CASES];rows=[]
    for p in ps:
        a,b=p.communicate();rows+=list(csv.reader(a.splitlines())) if not p.returncode else [['FAILED',b[-300:]]]
    with (out/'J3-TI.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['case','PG_ms','peak_start_A','V_before_step','peak_after_step_A','final_A','final_V','switch_W_at_end','state']);w.writerows(rows)
    for r in rows:print(r)
