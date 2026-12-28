# FreeCAD side of the comparison: read the saved assembly and dump positions
import FreeCAD as App, Part, json, os, math
d=App.openDocument('/root/w/fcout/banana_pi_m1s.FCStd'); o={'parts':{},'holes':[]}; lib=json.load(open('/root/w/fps.json'))
for l in d.Objects:
    if l.TypeId=='App::Link' and hasattr(l,'Reference'):
        p=l.Placement; x=p.Rotation.multVec(App.Vector(1,0,0)); z=p.Rotation.multVec(App.Vector(0,0,1)); bb=Part.getShape(l).BoundBox
        o['parts'][l.Reference]=dict(x=p.Base.x,y=p.Base.y,side='top' if z.z>0 else 'bottom',ang=math.degrees(math.atan2(x.y,x.x)),name=l.Name,pads=[[*list(p.multVec(App.Vector(q['x'],q['y'],0)))[:2],str(q.get('n',q.get('num','')))] for q in lib['lib'][lib['place'][l.Reference]['fp']]['pads']],zmin=bb.ZMin,zmax=bb.ZMax,bb=[bb.XMin,bb.YMin,bb.XMax,bb.YMax])
b=d.getObject('PCB_drilled').Shape; o['board']=[b.BoundBox.XMin,b.BoundBox.YMin,b.BoundBox.ZMin,b.BoundBox.XMax,b.BoundBox.YMax,b.BoundBox.ZMax]
for f in b.Faces:
    if f.Surface.TypeId=='Part::GeomCylinder' and abs(f.Surface.Radius-1.1)<1e-6 and abs(f.Surface.Axis.z)>.99: o['holes'].append([f.Surface.Center.x,f.Surface.Center.y,2*f.Surface.Radius])
json.dump(o,open('/root/w/val_fc.json','w')); print(len(o['parts']),o['board'],o['holes'])
