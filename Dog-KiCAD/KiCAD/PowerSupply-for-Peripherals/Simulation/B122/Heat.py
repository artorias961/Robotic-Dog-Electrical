from pathlib import Path
import re,sys,uuid,csv,math
# Run with Python, NumPy, SciPy, PyAMG, Pillow. Only for the B1.22 layout.
b=Path(sys.argv[1]).read_text(encoding='utf8')
import hashlib
assert '(rev "B1.22")' in b or '(rev "B1.23")' in b # B1.23 only adds bare test pads
def blocks(s,t):return re.findall(r'(?ms)^\t\('+t+r'\s.*?^\t\)',s)
def xy(t):return tuple(map(float,re.search(r'\(at ([-.0-9]+) ([-.0-9]+)',t).groups()))
def ref(f):return re.search(r'property "Reference" "([^"]*)"',f)[1]
def net(f):return re.search(r'\(net "/([^"]+)"',f)[1]
def se(f):return [tuple(map(float,z)) for z in re.findall(r'\((?:start|end) ([-.0-9]+) ([-.0-9]+)',f)]

obs=[];pads={}
def addobs(n,l,x,y,a,c,w=0,typ=0):obs.append((n,l,x,y,a,c,w,typ))
original=b
for t in blocks(b,'footprint'):
 x,y=xy(t);r=ref(t)
 for a in re.findall(r'(?ms)^\t\t\(pad .*?^\t\t\)',t):
  if '.Cu"' not in a:continue
  dx,dy=xy(a);w,h=map(float,re.search(r'\(size ([0-9.]+) ([0-9.]+)',a).groups())
  l='X' if 'thru_hole' in a else re.search(r'layer "([FB]).Cu',t)[1]
  m=net(a) if '(net "/' in a else 'NC'
  addobs(m,l,x+dx,y+dy,w,h)
  pads[r,int(re.search(r'\(pad "(\d*)"',a)[1] or 0)]=(m,l,x+dx,y+dy)
for t in blocks(b,'segment'):
 ((x,y),(a,c))=se(t)
 addobs(net(t),re.search(r'layer "([FB]).Cu',t)[1],x,y,a,c,float(re.search(r'\(width ([0-9.]+)',t)[1]),1)
for t in blocks(b,'via'):
 x,y=xy(t)
 addobs(net(t),'X',x,y,x,y,float(re.search(r'\(size ([0-9.]+)',t)[1]),2)


import numpy as np,pyamg,scipy.sparse as sp
from PIL import Image,ImageDraw
def solve(n,h,loads,sense):
 x0,y0,W,H=10,10,150,115
 def pt(x,y):return (round((x-x0)/h),round((y-y0)/h))
 shape=(round(H/h),round(W/h))
 masks=[]
 for side in 'FB':
  im=Image.new('1',shape[::-1]);d=ImageDraw.Draw(im)
  for z in blocks(original,'zone'):
   if '(net "/' not in z:continue
   for poly in z.split('(filled_polygon')[1:]:
    if side+'.Cu' in poly[:40]:d.polygon([pt(float(x),float(y))for x,y in re.findall(r'\(xy ([\d.]+) ([\d.]+)',poly)],fill=1)
  def circle(x,y,r):
   i,j=pt(x,y);s=int(r/h);d.ellipse((i-s,j-s,i+s,j+s),fill=1)
  for m,l,x,y,a,c,w,t in obs:
   if l not in (side,'X'):continue
   if t==1:
    d.line((pt(x,y),pt(a,c)),fill=1,width=max(1,round(w/h)))
    circle(x,y,w/2);circle(a,c,w/2)
   elif t==2 or l=='X':circle(x,y,(w or a)/2)
   else:d.rectangle([pt(x-a/2,y-c/2),pt(x+a/2,y+c/2)],fill=1)
  masks.append(np.asarray(im))

 return np.stack(masks)
# Board finite volume, 0.5 mm cells, top/bottom half-core + effective copper
from scipy.sparse.linalg import factorized
out=Path(__file__).parent/'Results'
cov=solve(None,.1,None,None).reshape(2,230,5,300,5).mean(axis=(2,4))
ix=np.arange(cov.size).reshape(cov.shape)
def loc(l,x,y):return ix[int(l=='B'),int((y-10)*2),int((x-10)*2)]
contacts=[[46,61.5,16,16],[92,61.5,16,16],[138,61.5,16,16],[52,17,16,10],[134,45,14,10],[39,79,14,14],[15,76,6,6]]
def matrix(h,connect):
 sheet=.3*.00073+385*.000070*cov**connect
 ga=[];gb=[];gw=[]
 for axis in (1,2):
  f=np.swapaxes(sheet,axis,2);m=np.swapaxes(ix,axis,2)
  ga.append(m[:,:,:-1].ravel());gb.append(m[:,:,1:].ravel())
  gw.append((2/(1/f[:,:,:-1]+1/f[:,:,1:])).ravel())
 thru=np.full((230,300),.3*.0005**2/.00146)
 for n,l,x,y,a,c,w,t in obs:
  if l=='X' and (t==2 or t==0 and a==6):
   dr=(.3 if w<.7 else .35) if t else 4.5
   thru[int((y-10)*2),int((x-10)*2)]+=385*math.pi*dr*.02/1600
 ga.append(ix[0].ravel());gb.append(ix[1].ravel());gw.append(thru.ravel())
 e=sp.coo_matrix((np.concatenate(gw),(np.concatenate(ga),np.concatenate(gb))),shape=(ix.size,ix.size)).tocsr()
 return sp.csgraph.laplacian(e+e.T).tocsc()
# U1 to U3 loss against load current in A, W. Cubic fits to the TI TPS56637 efficiency curves less the inductor loss: (typical, high reading).
# B1.21 and earlier used a formula that gave about 1.1 W at 5 A for U2. The TI curve gives 1.3 to 2.3 W.
FIT={1:((.2427,.0959,.0899,-.0228),(.2934,.0959,.1019,-.0228)),2:((.3104,.1351,.0124,.0034),(.3518,.1391,.0424,.0015)),3:((.148,.1558,.0173,-.0012),(.1985,.1558,.0222,-.0012))}
# injected heat approximations, W. Loss paths estimated at operating temperature.
def loss(load,stress):
 pc,i12,i33=load;i5=pc
 r=.045 if stress else .034
 P={}
 for n,l,i,v,dr in [(1,1,i12,12.06,.006),(2,2,i5,5.1,.0027),(3,3,i33,3.384,.0018)]:
  rms2=i*i+.5
  P['U'+str(n)]=sum(q*i**k for k,q in enumerate(FIT[n][stress]))
  P['L'+str(l)]=1.2*dr*rms2+.12
 P.update({'L9':i12**2*(.019 if stress else .014),'Q5':i12**2*(.016 if stress else .010),'U15':i12**2*(.0055 if stress else .0035),
 'U5':r*(i12/2)**2,'U10':r*(i12/2)**2,'U6':r*(i5/2)**2,'U11':r*(i5/2)**2,'U7':r*(i33/2)**2,'U16':r*(i33/2)**2,
 'U12':pc**2*(.0055 if stress else .0035),'F2':.009*i12**2,'U17':(.0055 if stress else .0035)*i33**2,'R43':.111,'D26':.04,'U30':.05})
 P.update({'F2%d'%k:(i12/5)**2*(.27 if stress else .13) for k in range(1,6)})
 for k,i in enumerate([i12,i5,i33]):
  P['F'+str(9+k)]=[.022,.06,.16][k]*((i*[12,5.1,3.3][k]+P['U'+str(k+1)]+P.get('D'+str(k+2),0)+P['L'+str(k+1)])/23.5)**2
 watt=12.06*i12+5.1*i5+3.384*i33
 fixed=sum(P.values())+.009*(i5*i5+i12*i12+i33*i33)+.25
 amp=watt/24
 for _ in range(6):
  P.update(U4=amp**2*(.053 if stress else .038),Q1=amp**2*.010,F1=amp**2*.009)
  total=fixed+P['U4']+P['Q1']+P['F1']
  amp=(watt+total)/24
 return P,total,amp
def sources(P,total):
 a=np.ones(ix.size)*(total-sum(P.values()))/ix.size
 for r,w in P.items():
  points=[]
  for (rr,j),(m,l,x,y) in pads.items():
   if rr!=r:continue
   if r in ('Q1','Q5') and j!=2 or r=='U4' and j!=25:continue
   rad={'L9':1.8,'Q1':4,'Q5':2.8,'U4':1.2,'D2':1.45,'D4':1.45,'L1':1.8,'L2':1.8,'L3':1.8}.get(r,.5)
   for dx in np.arange(-rad,rad,.5):
    for dy in np.arange(-rad,rad,.5):points.append(loc(l,x+dx,y+dy))
  assert points,r
  np.add.at(a,points,w/len(points))
 return a
h=6.8/43.55
trip=[1/(1/298.15+math.log(p*h/(1-h)/100)/4250)-273.15 for p in(80.6,68,68,59)]
print('trips',[round(x,1) for x in trip])
rows=[];details=[]
for h,expo,rt,hc in [(10,2,1.5,1000),(10,2,5,300),(10,2,None,0),(5,2,None,0)]:
 air=np.full(ix.shape,float(h));pad=np.zeros_like(air)
 if rt:
  air[1]*=.5
  for X,Y,W,H in contacts:
   sl=(1,slice(int(2*Y-20-H),int(2*Y-20+H)),slice(int(2*X-20-W),int(2*X-20+W)))
   air[sl]=0;pad[sl]=hc
 air=air.flatten()*.0005**2;pad=pad.flatten()*.0005**2
 f=factorized(matrix(h,expo)+sp.diags(air+pad,format='csc'))
 response=f(pad)
 for title,load,stress in [('full: 5 V 5 A, 3.3 V 3 A, five 0.5 A fans',(5,2.5,3),False),('high-loss full',(5,2.5,3),True),('light + five 0.2 A fans',(.7,1,.5),False),('light + five 0.5 A fans',(.7,2.5,.5),False),('5V 5 A only',(5,.01,.01),False),('high 5V 5 A only',(5,.01,.01),True),('5V 5 A + 3V3 3 A',(5,.01,3),False),('high 5V 5 A + 3V3 3 A',(5,.01,3),True),('5V 3 A only',(3,.01,.01),False),('light 0.7 A 5V + 0.5 A 3V3',(.7,.01,.5),False),('no load',(.001,.001,.001),False)]:
  P,total,amp=loss(load,stress)
  power=sources(P,total)
  rise=f(power)
  plate=(pad@rise)/(1/rt+pad.sum()-pad@response) if rt else 0
  rise+=response*plate
  assert abs(air@rise+(plate/rt if rt else 0)-total)<1e-4
  for ta in [40]:
   T=rise+ta
   parts={}
   for r in list(P)+['RT1','RT2','RT3','RT4']:
    ls=[T[loc(l,x,y)]for (rr,j),(m,l,x,y) in pads.items() if r==rr]
    parts[r]=np.mean(ls)
    details.append([rt,hc,h,expo,title,ta,r,round(P.get(r,0),4),round(parts[r],2)])
   nt=[parts['RT'+str(i)]for i in [1,2,3,4]]
   flags=','.join('RT'+str(i+1) for i,x in enumerate(nt)if x>=trip[i]) or 'none'
   row=[rt,hc,round(ta+plate,2) if rt else "",h,expo,title,ta,*[round(k,2)for k in (total,amp,max(T),parts['U1'],parts['U2'],parts['U3'],parts['U4'],*nt)],flags];rows.append(row)
   reg=[(10,56),(56,100),(120,160)]
   M=T.reshape(ix.shape);pk=[round(M[:,(40 if q<3 else 60):180 if q<3 else 100,int((x0-10)*2):int((x1-10)*2)].max(),1) for q,(x0,x1) in enumerate(reg)]
   print(rt,hc,h,title,'peak',round(max(T),1),'RT',[round(k,1) for k in nt],'converter-area peaks U1,U2,U3',pk,'peak when RT trips',[round(ta+(p-ta)*(t-ta)/(n-ta),0) for p,t,n in zip(pk,trip,nt)],'trips',flags)
   if 0 and (title[:4]=='full' or ta==40 and title in ('high-loss','PC+legs')):print(row)
for name,header,data in [('Thermal','sink_K_W,interface_W_m2K,plate_C,h_W_m2K,coverage_power,case,ambient_C,loss_W,input_A,peak_board_C,U1_board,U2_board,U3_board,U4_board,RT1,RT2,RT3,RT4,inhibit',rows),('Parts','sink_K_W,interface_W_m2K,h_W_m2K,coverage_power,case,ambient_C,part,heat_W,mean_pad_region_C',details)]:
 with (out/(name+'.csv')).open('w',newline='')as file:
  w=csv.writer(file);w.writerow(header.split(','));w.writerows(data)



