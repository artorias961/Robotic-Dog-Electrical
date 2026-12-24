"""B1.18 and B1.22 supervisor time-domain screen with randomised tolerances. Behavioural ICs, real RC values.
Not a TI transistor model. Usage: Supervisor.py [group]  (no argument runs every group in parallel)"""
import sys,csv,subprocess
from pathlib import Path
import numpy as np
out=Path(__file__).resolve().parent/'Results'
N=48;CARM=10e-9;CNT=10e-9;CTK=1e-6
ramps=[.001,.01,.03,.1,.3,.5,1,2,5,10];dips=[.0005,.001,.002,.005,.01,.02,.05,.1,.2];offs=[.0003,.0006,.001,.0015,.002,.003,.005,.008,.012,.02,.03,.05,.1,.2,.4,1.]
S={f'ramp {x:g} s':('ramp',x) for x in ramps}|{f'dip to {v} V {x*1e3:g} ms':('dip',x,v) for x in dips for v in(18,12)}|{f'input open {x*1e3:g} ms':('open',x) for x in offs}|{f'input shorted {x*1e3:g} ms':('off',x) for x in offs}
S|={'J8 short':('j8',0.),'J8 overload 2.69 V':('j8',2.69),'J2 overload 8 V':('j2',8.),'RT1 hot then cool':('hot',0),'RT2 hot then cool':('hot',1),'RT3 hot then cool':('hot',2),'RT4 hot then cool':('hot',3)}
S|={f'RT{i+1} open':('open_ntc',i) for i in range(4)}|{f'RT{i+1} shorted':('short_ntc',i) for i in range(4)}
S|={'hot start RT all 60 C':('warm',60),'cold start 0 C':('warm',0),'power cycle after J8 short':('cycle',0.)}
G=[[k for k in S if k.startswith('ramp') and S[k][1]<=1],[k for k in S if k in('ramp 2 s','ramp 5 s')],['ramp 10 s'],[k for k in S if k.startswith('dip')]]+[[k for k in S if k.startswith(p) and (S[k][1]<.0045)==q] for p in('input open','input shorted') for q in(0,1)]+[[k for k in S if S[k][0] not in('ramp','dip','open','off')]]
def ntc(T):return 1e5*np.exp(4250*(1/(T+273.15)-1/298.15))
def run(names,v19,rng):
    new=True
    M=len(names)*N;sc=np.repeat(np.arange(len(names)),N);u=lambda a,b:rng.uniform(a,b,M);tol=lambda p:u(1-p,1+p)
    K=np.array([S[n][0] for n in names])[sc];A=np.array([float(S[n][1]) for n in names])[sc];V=np.array([float(S[n][2]) if len(S[n])>2 else 0 for n in names])[sc]
    is_=lambda k:K==k
    T0=np.where(is_('ramp'),A,.01);longest=max([S[n][1] for n in names if S[n][0]=='ramp']+[0])
    ev=np.full(M,1.6);tend=max(longest+1.6,3.4 if any(k!='ramp' for k in K) else 0)
    # parts
    R43=(1300 if new else 2200)*tol(.01);Ic=u(.45,1)*(3*1.6e-3+(3 if v19 else 4)*.43e-3);Caux=.8e-6*u(.7,1.1)
    Cd=10e-6*u(.65,1.2);Ra=(68e3 if new else 35.7e3)*tol(.01);Rb=(150e3 if new else 1e5)*tol(.01);Rs=330.
    Cn=(CNT if new else 100e-9)*tol(.12);Rp=np.stack([(80.6e3 if new and i==0 else 59e3 if v19 and i==3 else 68e3)*tol(.01) for i in range(4)])
    r120=6.8e3 if new else 12.4e3;Hf=r120/(1050+35700+r120)*tol(.012);Cf=(35700+r120)/(1050+35700+r120)*u(.9995,1.0005)
    Carm=(CARM if new else 10e-9)*tol(.12);kon=11/111*tol(.02);kfb=22/90*tol(.015);osv=u(-.003,.003)
    a8,b8,c8=33e3*tol(.01),26.1e3*tol(.01),26.1e3*tol(.01);a2,b2,c2=160e3*tol(.01),22e3*tol(.01),33e3*tol(.01);g8=1/a8+1/b8+1/c8;g2=1/a2+1/b2+1/c2
    div8=22/26.7*tol(.01);Pw=rng.choice([.3,5,30,100],M);I8=rng.choice([.006,.1,1,3],M);I2=rng.choice([.006,.5,5],M)
    t8=u(.05,.13);tr8=u(.01,.05);tr2=u(.02,.12);pgf=u(1.3e-6,4e-6);t12=u(.045,.08);cuv=100e-9*tol(.12);pgr=u(1.07e-3,1.6e-3);uvon=20.4*tol(.02);uvoff=19.1*tol(.02);Cbus=140e-6*u(.6,1.1)
    c0=is_('cycle');warm=(np.arange(M)%2==1)&(is_('dip')|is_('open')|is_('off')|is_('ramp')|c0);hot=u(50,73) if new else u(45,56.5);Tamb=np.where(is_('warm'),A,np.where(warm,hot,u(20,45)));z=lambda v=0.:np.full(M,float(v))
    pre,bus,aux,dly,arm=z(),z(),z(),z(),z();nt=np.zeros((4,M));on=np.zeros(M,bool);latch=on.copy();ever=on.copy();ramp=z();pg=on.copy();tpg=z();j8,j2,r1,c8t=z(),z(),z(),z();u15=on.copy();s15=z();j8u=z(.0);j2u=z()
    pull1=on.copy();pull3=on.copy();j8trip=on.copy();j2trip=on.copy();late=on.copy()
    c_ev=is_('cycle');vct=z();c12=z()
    # 10 us steps around edges, 100 us elsewhere (RC nodes use exact exponential updates)
    fine=[(0,.06)]+([(1.6,1.63)]+[(1.6+a-.001,1.6+a+.05) for a in sorted({float(x) for x in A[is_('dip')|is_('off')|is_('open')]})] if not longest else [])+([(2.19,2.25),(2.39,2.46)] if c_ev.any() else [])
    t=0.;dt=0.
    while t<tend:
        t+=dt;dt=1e-5 if any(a<=t<b for a,b in fine) else 1e-4
        vin=np.minimum(24,24*t/T0);act=(t>=ev)&(t<ev+A)
        vin=np.where(is_('dip')&act,V,vin);vin=np.where((is_('off')&act)|(c_ev&(t>=2.2)&(t<2.4)),0,vin);opened=is_('open')&act
        # nodes PRE24 and BUS24
        tied=on&(ramp>=pre-.3)
        ip=np.where(bus>4.5,np.minimum(Pw/np.maximum(bus,4.5),8),bus/2000)
        bus=bus-ip/Cbus*dt
        iaux=(pre-aux)/R43
        pre_o=pre-(iaux+.001)/31e-6*dt
        pre=np.where(opened,pre_o,pre+(vin-pre)*min(1,dt/2e-5))
        ramp=np.where(on,ramp+24/.047*dt,0)
        bus=np.where(on&(bus<np.minimum(ramp,pre)),np.minimum(ramp,pre),bus)
        both=opened&(tied|(bus>pre+.7));q=(bus*Cbus+pre*31e-6)/(Cbus+31e-6);pre=np.where(both,q,pre);bus=np.where(both,q,bus)
        bus=np.where((bus>pre+.7),bus+(pre+.7-bus)*.2,bus);pre=np.maximum(pre,0);bus=np.maximum(bus,0)
        # supervisor supplies
        aux=np.clip(aux+(iaux-np.where(aux>2,Ic,aux/2*Ic)-np.maximum(0,aux-2.5)/4700)*dt/Caux,0,12)
        vr=np.minimum(2.5,.63*aux);live=aux>1.2
        off_low=latch
        # NTC network
        T=np.broadcast_to(Tamb,(4,M)).copy();T[0]=np.minimum(T[0],68.5) if new else T[0]
        for j in range(4):
            T[j]=np.where(is_('hot')&(A==j)&(t>=ev)&(t<ev+.8),90,T[j])
        r=ntc(T)
        for j in range(4):
            r[j]=np.where(is_('open_ntc')&(A==j)&(t>=ev),1e9,r[j]);r[j]=np.where(is_('short_ntc')&(A==j)&(t>=ev),1.,r[j])
        g=1/Rp+1/r;tau=Cn/g;nt=nt+(vr/Rp/g-nt)*(1-np.exp(-dt/tau))
        cm=aux-2
        th=live&((nt<Hf*vr+osv)|((nt>Cf*vr+osv))|((nt>cm)&(Cf*vr>cm)))
        # U4
        alive=pre>4.2;want=alive&np.where(on,pre>uvoff,pre>uvon)&~off_low
        fast=want&~on&(bus>18);ramp=np.where(fast,99,ramp);on=want
        good=alive&np.where(pg,bus>18.,bus>19.2)&(on|pg)
        tpg=np.where(good==pg,0,tpg+dt);flip=tpg>np.where(pg,pgf,pgr);pg=np.where(flip,good,pg);tpg=np.where(flip,0,tpg)
        # DELAY
        gp=np.where(alive&~pg,1/(Rs+70),0) if new else 0
        gd=1/Ra+1/Rb+gp;tgt=vr/Ra/gd;dly=dly+(tgt-dly)*(1-np.exp(-dt*gd/Cd))
        # rails
        src=bus>5;pull3x=pull3
        c8t=np.where(src&~pull3x,c8t+dt,0)
        t8v=3.3*np.clip((c8t-t8)/tr8,0,1)
        fj8=(is_('j8')|c_ev)&(t>=ev)&(t<np.where(c_ev,2.2,99))
        t8v=np.where(fj8,np.minimum(t8v,A),t8v)
        j8=np.where(j8<t8v,t8v,np.maximum(t8v,j8-np.where(fj8,3000,I8)/4.8e-3*dt))
        c12=np.where(bus>13,c12+dt,0);r1t=np.where(c12>t12,2.79,0);r1=np.where(pull1,r1*np.exp(-dt/2e-4),r1+(r1t-r1)*dt/.107)
        s15=np.where((r1>1.2)&(bus>13),s15+dt,0);t2v=12*np.clip(s15/tr2,0,1)
        t2v=np.where(is_('j2')&(t>=ev),np.minimum(t2v,A),t2v);j2=np.where(j2<t2v,t2v,np.maximum(t2v,j2-I2/1.7e-3*dt))
        if new:
            h2=th[0];thc=th[1]|th[2]|th[3]
            j8u=j8u+((j8/a8+vr/c8)/g8-j8u)*(1-np.exp(-dt*g8/cuv));j2u=np.where(h2,0,j2u+((j2/a2+vr/c2)/g2-j2u)*(1-np.exp(-dt*g2/cuv)))
            pull3=live&(j8u<dly+osv);pull1=live&(j2u<dly+osv);chk=thc
        else:
            chk=th.any(0)|(live&(j8*div8<vr+osv))
        if new and CTK:vct=vct+(np.where(chk,vr/2,0)-vct)*(1-np.exp(-dt/(CTK*np.where(chk,5e3,1e4))))
        else:vct=np.where(chk,vr/2,0)
        u27=live&(np.maximum(vr-vct,-.3)<dly+osv)
        arm=arm+(aux*kon-arm)*(1-np.exp(-dt/(9910*Carm)))
        latch=live&(u27|(latch&(arm>kfb*vr)))
        ever|=latch&(t>.2)&~is_('ramp')|latch&is_('ramp')&(t>T0*.9)
        late=latch
    # expected
    return [(n,'B1.22' if v19 else 'B1.18',int((on&~late)[sc==k].sum()),int(((j8>3.1)&on)[sc==k].sum()),int(((j2>11)&on)[sc==k].sum()),int(late[sc==k].sum()),N) for k,n in enumerate(names)]
if len(sys.argv)>1:
    g=int(sys.argv[1]);rows=run(G[g],int(sys.argv[2]),np.random.default_rng(7+g))
    csv.writer(sys.stdout,lineterminator='\n').writerows(rows);sys.exit()
out.mkdir(exist_ok=True)
ps=[subprocess.Popen([sys.executable,'-I',__file__,str(i),str(v)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True) for i in range(len(G)) for v in(0,1)]
rows=[]
for p in ps:
    a,b=p.communicate()
    if p.returncode:raise RuntimeError(b[-1500:])
    rows+=list(csv.reader(a.splitlines()))
with (out/'Supervisor.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['case','board','main_supply_on','J8_on','J2_on','whole_board_latched','runs']);w.writerows(rows)
d={}
for r in rows:d.setdefault(r[0],{})[r[1]]=r[2:]
print('case | B1.18 main/J8/J2/latched | B1.22 main/J8/J2/latched  (of %d)'%N)
for k,v in d.items():print(k,'|','/'.join(v['B1.18'][:4]),'|','/'.join(v['B1.22'][:4]))
