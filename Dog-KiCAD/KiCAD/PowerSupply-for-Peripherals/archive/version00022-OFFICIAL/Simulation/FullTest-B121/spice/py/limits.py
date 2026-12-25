"""Threshold and limit table from real resistors, worst case corners. Writes decks/thresholds.csv"""
import csv,itertools
from pathlib import Path
from lib import R,P
tol=lambda r:.001 if '0.1%' in P[r]['val'] else .01
rows=[]
def corner(f,args):
    v=[f(*c) for c in itertools.product(*args)];return min(v),max(v)
def div(name,top,bot,vt,ileak,note=''):
    t,b=R(top),R(bot);f=lambda v,x,y,i:v*(1+t*x/(b*y))+i*t*x
    a=[vt[::2],(1-tol(top),1+tol(top)),(1-tol(bot),1+tol(bot)),(-ileak,ileak)]
    lo,hi=corner(f,a);rows.append([name,round(lo,3),round(f(vt[1],1,1,0),3),round(hi,3),'V',note])
u4=dict(r=(1.176,1.2,1.224),f=(1.09,1.122,1.15));u5=dict(r=(1.183,1.2,1.223),f=(1.076,1.09,1.116))
div('U4 UVLO start (PRE24)','R2','R3',u4['r'],150e-9);div('U4 UVLO stop (PRE24)','R2','R3',u4['f'],150e-9)
div('U4 OVP trip (PRE24)','R4','R5',u4['r'],150e-9);div('U4 OVP release (PRE24)','R4','R5',u4['f'],150e-9,'README says about 24.7 V')
div('PG24 rise (BUS24)','R7','R8',u4['r'],150e-9);div('PG24 fall (BUS24)','R7','R8',u4['f'],150e-9)
for n_,e,g,o,h,t,k in(('12 V U5/U10','R10','R11','R12','R13','R14','R15'),('5 V U6/U11','R21','R22','R23','R24','R25','R26'),('3.3 V U7/U16','R32','R33','R34','R35','R36','R37')):
    div(n_+' EN rise',e,g,u5['r'],1e-7);div(n_+' EN fall',e,g,u5['f'],1e-7);div(n_+' OV trip',o,h,u5['r'],1e-7);div(n_+' OV release',o,h,u5['f'],1e-7);div(n_+' PG rise',t,k,u5['r'],3e-7);div(n_+' PG fall',t,k,u5['f'],3e-7)
# raw rails
for n_,a,b in(('V12 raw','R65','R66'),('V5 raw','R57','R58'),('V33 raw','R67','R68')):
    lo,hi=corner(lambda v,x,y:v*(1+R(a)*x/(R(b)*y)),[(.591,.609),(.999,1.001),(.999,1.001)]);rows.append([n_+' set point',round(lo,3),round(.6*(1+R(a)/R(b)),3),round(hi,3),'V','VFB 0.591-0.609 over temperature'])
# U8: VREF 2.5 0.1 percent grade A plus 100 ppm/C x 60 C = 0.7 percent, offset 5 mV
for n_,a,b in(('U8 trip 12 V','R51','R52'),('U8 trip 5 V','R53','R54'),('U8 trip 3.3 V','R55','R56')):
    f=lambda v,o,x,y:(v+o)*(1+R(a)*x/(R(b)*y));lo,hi=corner(f,[(2.4825,2.5175),(-.004,.004),(.99,1.01),(.99,1.01)]);rows.append([n_,round(lo,3),round(f(2.5,0,1,1),3),round(hi,3),'V','LM4040A 0.1 % + drift, LM339B offset 4 mV'])
# UV latches J8 and 12 V
def lat(top,bot,up):
    def f(v,o,d1,d2,x,y,z):
        dl=v*R('R126')*d2/(R('R125')*d1+R('R126')*d2)+o
        return R(top)*x*(dl*(1/(R(top)*x)+1/(R(bot)*y)+1/(R(up)*z))-v/(R(up)*z))
    lo,hi=corner(f,[(2.4825,2.5175),(-.004,.004)]+[(.99,1.01)]*5);return lo,f(2.5,0,1,1,1,1,1),hi
for n_,t in(('J8 undervoltage latch (OUT8)',('R121','R122','R128')),('12 V undervoltage latch (OUT2)',('R129','R130','R131'))):
    lo,m,hi=lat(*t);rows.append([n_,round(lo,3),round(m,3),round(hi,3),'V','worst case, all 1 % parts at opposite corners'])
import numpy as np
rng=np.random.default_rng(1)
for n_,(t,b,u) in(('J8 latch 3-sigma band',('R121','R122','R128')),('12 V latch 3-sigma band',('R129','R130','R131'))):
    N=200000;g=lambda:1+rng.normal(0,.01/3,N);v=2.5*(1+rng.normal(0,.007/3,N));o=rng.normal(0,.004/3,N)
    dl=v*R('R126')/(R('R125')*g()/g()+R('R126'))+o;x,y,z=R(t)*g(),R(b)*g(),R(u)*g();q=x*(dl*(1/x+1/y+1/z)-v/z)
    rows.append([n_,round(q.mean()-3*q.std(),3),round(q.mean(),3),round(q.mean()+3*q.std(),3),'V','normal, 1 % = 3 sigma'])
# current limits
def il4(r):
    k=18/(R(r)/1e3);return k*.93*.99,k,k*1.07*1.01
lo,m,hi=il4('R6');rows.append(['U4 overload limit',round(lo,2),round(m,2),round(hi,2),'A','+-7 %% at 3.00 and 4.02 kohm, R6 1 %%. Fast trip about 2x = %.1f A'%(2*m)])
for n_,r in(('U5','R16'),('U10','R59'),('U6','R27'),('U11','R61'),('U7','R38'),('U16','R80')):
    m=3334/R(r);rows.append([n_+' breaker',round(m*.8895*.99,2),round(m,2),round(m*1.0872*1.01,2),'A','table spread at 750 ohm: 3.96 / 4.452 / 4.84 A. Fast trip 2.01x or 22.2 A'])
def ia(r):
    m=1460/R(r)+.11;x=R(r);pts=[(182,7.1/8.13,8.96/8.13),(300,4.36/4.98,5.66/4.98),(773,1.526/2.03,2.48/2.03)]
    lo=np.interp(x,[p[0] for p in pts],[p[1] for p in pts]);hi=np.interp(x,[p[0] for p in pts],[p[2] for p in pts]);return m*lo*.99,m,m*hi*1.01
for n_,r in(('U15 (12 V fans)','R78'),('U12 (J3)','R63'),('U17 (J8)','R82')):
    lo,m,hi=ia(r);rows.append([n_+' limit',round(lo,2),round(m,2),round(hi,2),'A','1460/R+0.11, spread interpolated between table points 182, 300 and 773 ohm'])
print('%-34s %8s %8s %8s'%('item','min','typ','max'))
for r in rows:print('%-34s %8s %8s %8s %s  %s'%tuple(r))
with open(Path(__file__).resolve().parents[1]/'decks'/'thresholds.csv','w',newline='') as f:w=csv.writer(f);w.writerow(['item','min','typical','max','unit','note']);w.writerows(rows)
