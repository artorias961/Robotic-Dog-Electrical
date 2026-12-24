"""Second check of the fan oscillator and duty with ngspice. Comparators are behavioural open collectors with a 0.7 us lag."""
import os,sys,ctypes as ct,re,csv
from pathlib import Path
import numpy as np
d=Path(r'C:/Program Files/KiCad/10.0/bin');h=os.add_dll_directory(str(d));lib=ct.CDLL(str(d/'ngspice.dll'));log=[]
F1=ct.CFUNCTYPE(ct.c_int,ct.c_char_p,ct.c_int,ct.c_void_p);F2=ct.CFUNCTYPE(ct.c_int,ct.c_int,ct.c_bool,ct.c_bool,ct.c_int,ct.c_void_p)
a=F1(lambda s,i,u:(log.append(s.decode('utf8','replace')),0)[1]);b=F1(lambda s,i,u:0);c=F2(lambda *x:0)
lib.ngSpice_Init(a,b,c,None,None,None,None);C=lambda s:lib.ngSpice_Command(s.encode())
class V(ct.Structure):_fields_=[('n',ct.c_char_p),('t',ct.c_int),('f',ct.c_short),('r',ct.POINTER(ct.c_double)),('c',ct.c_void_p),('l',ct.c_int)]
lib.ngGet_Vec_Info.restype=ct.POINTER(V);g=lambda n:np.ctypeslib.as_array(lib.ngGet_Vec_Info(n.encode())[0].r,(lib.ngGet_Vec_Info(n.encode())[0].l,)).copy()
def comp(k,p,n,o):return [f'B{k} x{k} 0 V={{0.5*(1+tanh((v({n})-v({p}))/2m))}}',f'R{k}l x{k} y{k} 1k',f'C{k}l y{k} 0 1n',f'B{k}o {o} 0 I={{v({o})/(1e9)+ (0.5*(1+tanh((v(y{k})-0.5)/0.02)))*(v({o})/70)}}']
def deck(turn,V0,X):
    L=['* fan',f'V1 vcc 0 PWL(0 0 2m {V0})','RA vcc h 33k','RB h 0 33k','RF h x 33k','RP vcc x 4.7k','RT x t 26.1k','CT t 0 1.015n']+comp('u','h','t','x')
    L+=['Rtop vcc hi 2.2k','Rbot lo 0 3k','Chi hi 0 100n','Clo lo 0 100n']
    for i,u in enumerate(turn):
        L+=[f'Rp{i}a hi w{i} {max(1,10e3*(1-u)):.1f}',f'Rp{i}b w{i} lo {max(1,10e3*u):.1f}',f'Vf{i} f{i}s 0 5.25',f'Rf{i} f{i}s p{i} 1.05k']+comp(f'c{i}',f'w{i}','t',f'p{i}')+([f'Cx{i} p{i} w{(i+1)%5} {X}p',f'Cy{i} p{i} t {X}p',f'Cw{i} w{i} 0 8p'] if X else [])
    return L+['.tran 50n 6m 4m 50n','.end']
R=[]
for V0,X in((11.58,0),(12.18,0),(12.18,5)):
    T=(0,.25,.5,.75,1);L=deck(T,V0,X);arr=(ct.c_char_p*(len(L)+1))(*[x.encode() for x in L],None);assert lib.ngSpice_Circ(arr)==0;C('run');t=g('time');tri=g('t')
    m=tri>tri.mean();e=np.where(np.diff(m.astype(int))==1)[0];f=1/np.diff(t[e]).mean();s=(t>=t[e[0]])&(t<t[e[-1]])
    row=[V0,X,f,tri[s].min(),tri[s].max()]
    for i in range(5):
        p=g(f'p{i}');dt=np.gradient(t);row+=[100*(dt[s]*(p[s]>1.5)).sum()/dt[s].sum()]
    row+=[max(g(f'p{i}')[s].min() for i in range(4))];R.append(row);C('destroy all');print(['%.4g'%x for x in row])
with (Path(__file__).parent/'Results/FanSpice.csv').open('w',newline='') as f:csv.writer(f).writerows([['V','crosstalk_pF','f_Hz','tri_low','tri_high','duty_0','duty_25','duty_50','duty_75','duty_100','PWM_low_V']]+R)
