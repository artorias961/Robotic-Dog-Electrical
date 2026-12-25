import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1])
def poly(net):
    n=b.FindNet(net);tr=[t for t in b.GetTracks() if t.GetNetname()==net]
    L={}
    for t in tr:
        if t.Type()==pcbnew.PCB_VIA_T: L.setdefault('via',[0,0]);L['via'][0]+=1;continue
        k=(b.GetLayerName(t.GetLayer()),round(t.GetWidth()/1e6,2));L[k]=L.get(k,0)+t.GetLength()/1e6
    z=[(b.GetLayerName(x.GetFirstLayer()) if hasattr(x,'GetFirstLayer') else x.GetLayerName(),round(x.GetFilledArea()/1e12,0)) for x in b.Zones() if x.GetNetname()==net]
    print(net,L,'ZONES',z)
for n in sys.argv[2:]: poly("/"+n)
print('cu thickness', [ (b.GetLayerName(l)) for l in b.GetEnabledLayers().CuStack()])
