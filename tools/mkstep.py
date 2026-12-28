import sys,os,json
sys.path.insert(0,'/root/w/scripts'); import FreeCAD as App, Part, Import, parts3d as M
OUT='/root/w/k/3d_models'; os.makedirs(OUT,exist_ok=True); rep={}
for nm in M.F['lib']:
    try: R=M.build(nm)
    except Exception as e: import traceback; print(nm,repr(e),traceback.extract_tb(e.__traceback__)[-2].lineno); continue
    if not R: continue
    d=App.newDocument('m'); o=[]
    top=d.addObject('App::Part',nm.replace('-','_').replace('.','_')); top.Label=nm
    for n,s,c in R:
        f=d.addObject('Part::Feature',n); f.Shape=s; f.Label=n
        f.addProperty('App::PropertyColor','Col'); f.Col=c; top.addObject(f); o.append(f)
        (s.isValid() or print("invalid",nm,n))
    b=Part.makeCompound([s for _,s,_ in R]).BoundBox; rep[nm]=[round(v,3) for v in(b.XMin,b.XMax,b.YMin,b.YMax,b.ZMin,b.ZMax)]
    App.closeDocument(d.Name)
json.dump(rep,open('/root/w/bbox.json','w')); print(len(rep),'models valid')
