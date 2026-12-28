import sys,os,json,traceback
sys.path.insert(0,'/root/w/scripts')
import FreeCAD as App, FreeCADGui as Gui, Part, ImportGui, parts3d as M
OUT='/root/w/k/3d_models'; os.makedirs(OUT,exist_ok=True); n=0; log=open('/root/w/mkstep.log','w')
try:
    for nm in M.F['lib']:
        R=M.build(nm)
        if not R: continue
        d=App.newDocument('m'); top=d.addObject('App::Part','P'); top.Label=nm
        for q,s,c in R:
            f=d.addObject('Part::Feature',q); f.Shape=s; f.ViewObject.ShapeAppearance=(App.Material(DiffuseColor=c),); top.addObject(f)
        d.recompute(); ImportGui.export([top],f'{OUT}/{nm}.step'); App.closeDocument(d.Name); n+=1
    log.write(f'{n} exported\n')
except Exception: log.write(traceback.format_exc())
log.close(); os._exit(0)
