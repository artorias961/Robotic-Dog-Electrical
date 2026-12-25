from pathlib import Path
import re,sys,uuid,csv,math
# Run with Python, NumPy, SciPy, PyAMG, Pillow. Only for the B1.16 layout.
b=Path(sys.argv[1]).read_text(encoding='utf8')
import hashlib
assert '(rev "B1.16")' in b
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
 x0,y0,W,H={'GND':(9,9,152,117),'V5':(60,49,42,36),'P5':(40,78,86,18),'OUT3':(73,88,24,35)}[n]
 def pt(x,y):return (round((x-x0)/h),round((y-y0)/h))
 shape=(round(H/h),round(W/h))
 masks=[]
 for side in 'FB':
  im=Image.new('1',shape[::-1]);d=ImageDraw.Draw(im)
  for z in blocks(original,'zone'):
   if '(net "/' not in z or net(z)!=n:continue
   for poly in z.split('(filled_polygon')[1:]:
    if side+'.Cu' in poly[:40]:d.polygon([pt(float(x),float(y))for x,y in re.findall(r'\(xy ([\d.]+) ([\d.]+)',poly)],fill=1)
  def circle(x,y,r):
   i,j=pt(x,y);s=int(r/h);d.ellipse((i-s,j-s,i+s,j+s),fill=1)
  for m,l,x,y,a,c,w,t in obs:
   if m!=n or l not in (side,'X'):continue
   if t==1:
    d.line((pt(x,y),pt(a,c)),fill=1,width=max(1,round(w/h)))
    circle(x,y,w/2);circle(a,c,w/2)
   elif t==2 or l=='X':circle(x,y,(w or a)/2)
   else:d.rectangle([pt(x-a/2,y-c/2),pt(x+a/2,y+c/2)],fill=1)
  masks.append(np.asarray(im))
 mask=np.stack(masks);idx=np.full(mask.shape,-1,dtype=np.int32);idx[mask]=np.arange(mask.sum())
 A=[];B=[];K=[]
 for ax in (1,2):
  r=np.swapaxes(idx,ax,2);a=r[:,:,:-1];b1=r[:,:,1:];ok=(a>=0)&(b1>=0)
  A.append(a[ok]);B.append(b1[ok]);K.append(np.ones(ok.sum()))
 def node(l,x,y):
  i,j=pt(x,y);q=idx['FB'.index(l),j,i];assert q>=0,(x,y);return q
 for t in blocks(original,'via'):
  if net(t)!=n:continue
  x,y=xy(t);dr=float(re.search(r'\(drill ([\d.]+)',t)[1])
  A.append([node('F',x,y)]);B.append([node('B',x,y)]);K.append([math.pi*dr*.020/(1.6*.07)])
 for (r,j),(m,l,x,y) in pads.items():
  if m==n and l=='X':
   A.append([node('F',x,y)]);B.append([node('B',x,y)]);K.append([math.pi*(.95 if r.startswith('C') else 1.7 if r=='J2' else 1.4 if r=='J8' else 4.5)*.02/(1.6*.07)])
 # Approximate equipotential soldered terminals
 for (r,j),(m,l,x,y) in pads.items():
  if m!=n or (r,j) not in [(r0,j0)for r0,j0,w in loads+sense]:continue
  w,hh=next((a,c) for nn,ll,xx,yy,a,c,ww,t in obs if nn==n and ll==l and x==xx and y==yy and t==0)
  for ll in ('FB' if l=='X' else l):
   i,k=pt(x,y);q=int(.45*w/h);z=int(.45*hh/h)
   if l=='X':q=z=int(2.25/h)
   ar=idx['FB'.index(ll),k-z:k+z+1,i-q:i+q+1]
   if l=='X':
    a1,a2=np.ogrid[-q:q+1,-q:q+1];ar=ar[a1**2+a2**2<=q*q]
   ar=ar[ar>=0];ar=ar[ar!=node(ll,x,y)]
   A.append(ar);B.append(np.full(len(ar),node(ll,x,y)));K.append(np.full(len(ar),1.0))
 e=sp.coo_matrix((np.concatenate(K),(np.concatenate(A),np.concatenate(B))),shape=(mask.sum(),)*2).tocsr()
 e=e+e.T
 rhs=np.zeros(mask.sum())
 for r,j,I in loads:
  m,l,x,y=pads[r,j];assert m==n
  if l=='X':
   for l1 in 'FB':rhs[node(l1,x,y)]+=I/2
  else:rhs[node(l,x,y)]+=I
 assert abs(rhs.sum())<1e-6
 _,comp=sp.csgraph.connected_components(e);assert len(set(comp[rhs!=0]))==1
 m=comp==comp[np.flatnonzero(rhs)[0]]
 M=sp.csgraph.laplacian(e).tocsr()[m][:,m]
 anchor=np.argmax(abs(rhs[m]));M[anchor,anchor]+=1
 ml=pyamg.ruge_stuben_solver(M)
 v=np.zeros(len(rhs));v[m]=ml.solve(rhs[m],tol=1e-8,accel='cg',maxiter=150)*.01724/.07
 print(n,h,len(M.data),np.linalg.norm(M@v[m]*.07/.01724-rhs[m]),flush=True)
 def get(r,j):
  _,l,x,y=pads[r,j];return np.mean([v[node(k,x,y)]for k in ('FB' if l=='X' else l)])
 if n=='GND':print('gnd direct, sense correction',get('J3',1)-get('U2',3),7.5*(get('R58',2)-get('U2',3)))
 return sum(get(r,j)*w for r,j,w in sense)
for fac in [1,1.5]:
 g=solve('GND',.2/fac,[('J3',1,3)]+[('J'+str(j),1,.5)for j in range(4,8)]+[('J2',1,5),('J8',1,3),('U1',9,-2.49),('U3',9,-2.577),('U2',9,-2.3625),('U13',9,-1.575),('J1',1,-3.9955)],[('J3',1,1),('U2',3,-8.5),('R58',2,7.5)])
 raw=solve('V5',.08/fac,[('L2',2,3),('U6',5,-1.5),('U11',5,-1.5)],[('R57',1,1),('U6',5,-.5),('U11',5,-.5)])
 o=solve('P5',.08/fac,[('U6',6,1.5),('U11',6,1.5),('U12',25,-3)],[('U6',6,.5),('U11',6,.5),('U12',25,-1)])
 j=solve('OUT3',.08/fac,[('J3',2,-3)]+[('U12',k,3/8) for k in range(17,25)],[('J3',2,-1)]+[('U12',k,1/8) for k in range(17,25)])
 print('mV 20C',g,raw,o,j,'mOhm',sum([g,raw,o,j])/3,flush=True)







