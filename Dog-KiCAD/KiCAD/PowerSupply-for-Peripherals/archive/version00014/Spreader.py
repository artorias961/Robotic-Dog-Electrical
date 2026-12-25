import sys,csv
from pathlib import Path
import cadquery as cq
p=Path(__file__).resolve().parent
contacts=[[46,61.5,16,16],[92,61.5,16,16],[138,61.5,16,16],[52,17,16,10],[134,45,14,10],[39,79,14,14],[15,76,6,6]]
# Coordinates in mm, top view with KiCad Y inverted. Rear of board z = 0.
plate=cq.Workplane('XY').box(150,100,3).translate((85,-60,-8.5))
for x,y,w,h in contacts:
 boss=cq.Workplane('XY').box(w,h,6).edges('|Z').fillet(.5).translate((x,-y,-4))
 plate=plate.union(boss)
for x in (15,155):
 for y in (15,105):
  plate=plate.cut(cq.Workplane('XY').circle(1.75).extrude(5).translate((x,-y,-11)))
for x,y in [(34.3,89.6),(90,88.45),(148.5,88.4)]:
 plate=plate.cut(cq.Workplane('XY').circle(3).extrude(5).translate((x,-y,-11)))
assert plate.val().isValid()
cq.exporters.export(plate,str(p/'B112-spreader.step'))
print(round(plate.val().Volume()*0.0027,2),'g')
with open(p/'Cooling-BOM.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['Reference','Quantity','Description','Center X mm','Center Y down mm','Width mm','Height mm','Supply'])
 w.writerow(['HS1',1,'Aluminum chassis adapter per B112-spreader.step. Attach to verified heat sink.',85,60,150,100,'Custom'])
 for i,(x,y,a,b) in enumerate(contacts,1):
  w.writerow(['H'+str(i),1,'Electrically insulating gap pad. 1 mm compressed. Installed conductance >=1000 W/m2K.',x,y,a,b,'External'])
 w.writerow(['Mounts',4,'7 mm insulating standoff with M3 hardware. Check compression and board deflection.','','','','','External'])
 w.writerow(['Sink',1,'Chassis or cooled sink. Combined adapter to ambient <=1.5 K/W.','','','','','External'])

