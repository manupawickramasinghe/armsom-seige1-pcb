# KiCad side of the comparison
import pcbnew,json,sys
b=pcbnew.LoadBoard(sys.argv[1]); o={'parts':{},'holes':[]}
for f in b.GetFootprints():
    p=f.GetPosition(); q=lambda a:[(a.x/1e6-40),(102-a.y/1e6)]
    P=[q(a.GetPosition())+[a.GetNumber()] for a in f.Pads()]
    x,y=q(p); o['parts'][f.GetReference()]=dict(x=x,y=y,side='bottom' if f.IsFlipped() else 'top',ang=f.GetOrientationDegrees(),npads=len(P),pads=P,value=f.GetValue(),fp=str(f.GetFPID().GetLibItemName()))
    for a in f.Pads():
        if a.GetDrillSizeX()==2200000: o['holes'].append(q(a.GetPosition())+[2.2])
e=b.GetBoardEdgesBoundingBox(); o['board']=[e.GetX()/1e6-40,102-(e.GetY()+e.GetHeight())/1e6,0,(e.GetX()+e.GetWidth())/1e6-40,102-e.GetY()/1e6,b.GetDesignSettings().GetBoardThickness()/1e6]
json.dump(o,open('/w/val_kc.json','w')); print(len(o['parts']),o['board'],o['holes'])
