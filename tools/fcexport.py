# opens the saved assembly: STEP, STL, renders (top, bottom, isometric, exploded)
import sys,os,time,traceback
import FreeCAD as App, FreeCADGui as Gui, Part, ImportGui, Mesh, MeshPart
from FreeCAD import Vector as V
log=open('/root/w/fc'+os.environ.get('WHAT','render')+'.log','w',buffering=1); P=lambda *a:log.write(' '.join(map(str,a))+'\n'); WHAT=os.environ.get('WHAT','render')
OUT='/root/w/fcout'
try:
    d=App.openDocument(OUT+'/banana_pi_m1s.FCStd'); G=[d.getObject(n) for n in('PCB','ICs','Passives','Connectors','Mechanical','Labels')]; P('open',[g.Name for g in G])
    if WHAT=='step':
        t=time.time(); ImportGui.export(G,OUT+'/step/banana_pi_m1s_assembly.step'); P('step',os.path.getsize(OUT+'/step/banana_pi_m1s_assembly.step')//1024,'KiB',round(time.time()-t))
    if WHAT=='stl':
        t=time.time(); ms=Mesh.Mesh()
        for g in G:
            if g.Name=='Labels': continue
            m=MeshPart.meshFromShape(Shape=Part.getShape(g),LinearDeflection=.05,AngularDeflection=.5); m.write(f'{OUT}/stl/{g.Name}.stl'); ms.addMesh(m)
        ms.write(OUT+'/stl/banana_pi_m1s_assembly.stl'); P('stl facets',ms.CountFacets,round(time.time()-t),[ (f,os.path.getsize(OUT+'/stl/'+f)//1024) for f in os.listdir(OUT+'/stl')])
    if WHAT=='render':
        os.makedirs(OUT+'/renders',exist_ok=True); v=Gui.ActiveDocument.ActiveView; v.setCameraType('Orthographic'); v.setAxisCross(False)
        def sh(n,b='White'):
            v.fitAll(); Gui.updateGui(); v.saveImage(f'{OUT}/renders/{n}.png',2000,1400,b); P(n)
        v.viewTop(); sh('top'); v.viewBottom(); sh('bottom'); v.viewIsometric(); sh('isometric')
        off={'Connectors':40,'Mechanical':40,'ICs':24,'Passives':12}
        for g in G:
            k=off.get(g.Name)
            if g.Name=='Labels':
                for o in g.Group:
                    if 'mark' in o.Name.lower(): o.Placement.Base+=V(0,0,24 if o.Name.startswith('U') else -12)
            if not k: continue
            for l in g.Group:
                p=l.Placement; p.Base=p.Base+V(0,0,k if l.Side=='top' else -k); l.Placement=p
        d.recompute(); sh('exploded')
except Exception: P(traceback.format_exc())
P('END'); log.close(); os._exit(0)
