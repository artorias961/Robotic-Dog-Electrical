"""Fan speed control: oscillator frequency and duty range with part tolerances. Behavioural comparator, not a TI model."""
import numpy as np,csv,sys
from pathlib import Path
O=Path(__file__).parent/'Results';rng=np.random.default_rng(21);N=20000
RA=RB=RF=33e3;RP=4.7e3;RT=26.1e3;CT=1e-9;POT=10e3;TOP=2.2e3;BOT=3.0e3
def run(V,n,tol=True,td=None):
    u=lambda t:1+(rng.uniform(-t,t,n) if tol else np.zeros(n))
    ra,rb,rf,rp,rt,top,bot=[x*u(.01) for x in(RA,RB,RF,RP,RT,TOP,BOT)];ct=CT*u(.06)+15e-12*(rng.uniform(.5,2,n) if tol else 1)
    g=sum(1/(POT*u(.10)) for _ in range(5));pot=1/g
    tr,tf=[(rng.uniform(.3e-6,1.5e-6,n) if tol else np.full(n,.7e-6)) for _ in(0,1)]
    vol=rng.uniform(.05,.4,n) if tol else np.full(n,.15);os=(rng.uniform(-4e-3,4e-3,n) if tol else 0)
    # output released: node X pulled up through rp, loaded by rf to H and rt to the capacitor
    lo=(V/ra+vol/rf)/(1/ra+1/rb+1/rf)+os
    def high(vc):   # solve X and H for a given capacitor voltage
        a=1/rp+1/rf+1/rt;h=1/ra+1/rb+1/rf;x=(V/rp+vc/rt+V/ra/(rf*h))/(a-1/(rf*rf*h));return x,(V/ra+x/rf)/h
    hi=np.full(n,2*V/3)
    for _ in range(20):hi=high(hi)[1]+os
    # capacitor charge: exact exponential toward the Thevenin source
    x0=high(np.zeros(n))[0];x1=high(np.ones(n))[0];k=x1-x0;ve=x0/(1-k);tc=ct*rt/(1-k);td_=ct*rt
    top_=ve-(ve-hi)*np.exp(-tr/tc);bot_=vol+(lo-vol)*np.exp(-tf/td_)
    t1=tc*np.log((ve-bot_)/(ve-top_));t2=td_*np.log((top_-vol)/(bot_-vol));T=t1+t2
    def duty(w):
        w=np.clip(w,bot_,top_);return (tc*np.log((ve-bot_)/(ve-w))+td_*np.log((w-vol)/(bot_-vol)))/T
    I=V/(top+pot+bot);wl,wh=I*bot,I*(bot+pot);vs=rng.uniform(-4e-3,4e-3,n) if tol else 0
    return dict(f=1/T,lo=bot_,hi=top_,wl=wl,wh=wh,dmin=duty(wl+vs),dmax=duty(wh+vs),margin=wh-top_,mid=duty((wl+wh)/2),i=I+V/3/1e4,q1=duty(wl+.25*(wh-wl)),q3=duty(wl+.75*(wh-wl)))
if __name__=='__main__':
    R=[]
    for V in(10.5,11.58,12,12.18,13.2):
        a=run(V,1,False);b=run(V,N)
        R.append([V]+['%.4g'%a[k][0] for k in('f','lo','hi','wl','wh')]+['%.1f'%(100*a[k][0]) for k in('dmin','q1','mid','q3','dmax')]+['%.4g'%b['f'].min(),'%.4g'%b['f'].max(),'%.1f'%(100*b['dmin'].min()),'%.1f'%(100*b['dmin'].max()),'%.1f'%(100*b['dmax'].min()),'%.3f'%b['margin'].min()])
    H='V,f_nominal_Hz,triangle_low_V,triangle_high_V,wiper_min_V,wiper_max_V,duty_min_pct,duty_quarter,duty_half,duty_three_quarter,duty_max_pct,f_low_Hz,f_high_Hz,duty_min_low,duty_min_high,duty_max_low,top_margin_V'.split(',')
    with (O/'Fan.csv').open('w',newline='') as f:csv.writer(f).writerows([H]+R)
    for r in R:print(dict(zip(H,r)))
