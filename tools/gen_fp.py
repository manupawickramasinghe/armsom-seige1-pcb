import json,math,os,sys
sys.path.insert(0,'/root/w/scripts'); from parts import *
OUT=sys.argv[1]; F=json.load(open('/root/w/fps.json')); D=OUT+'/footprints/sige1.pretty'; os.makedirs(D,exist_ok=True)
A=json.load(open('/root/w/attrs.json')); f4=lambda v:('%.4f'%v).rstrip('0').rstrip('.') if abs(v)>5e-5 else '0'
bodies={}
for nm,f in F['lib'].items():
    P=f['pads']; xs=[p['x'] for p in P]; ys=[p['y'] for p in P]; b=BODY.get(nm,BODY.get(f['base']))
    if nm in CONN or f['base'] in CONN:
        ref,(x0,y0,x1,y1),h,src,conf=CONN.get(nm) or CONN[f['base']]; pl=F['place'][ref]
        cx,cy=(x0+x1)/2-(pl['x'] if pl['side']=='top' else -pl['x']),(y0+y1)/2-pl['y']; a=-math.radians(pl['rot'])
        c=(cx*math.cos(a)-cy*math.sin(a),cx*math.sin(a)+cy*math.cos(a)); L,W=x1-x0,y1-y0
        if pl['rot']%180: L,W=W,L
        bodies[nm]=dict(L=L,W=W,H=h,cx=c[0],cy=c[1],src=src,conf=conf)
    elif b:
        L,W,H,src,conf=b; ex=max(xs)-min(xs); ey=max(ys)-min(ys)
        if len(P)>6 and (L>W)!=(ex>ey) and L!=W: L,W=W,L
        bodies[nm]=dict(L=L,W=W,H=H,cx=0,cy=0,src=src,conf=conf)
    else: bodies[nm]=None
    B=bodies[nm]; o=[]; th=any('hole' in p for p in P); val=nm
    o.append(f'(footprint "{nm}" (version 20241229) (generator "pcbnew") (generator_version "9.0") (layer "F.Cu")')
    o.append(f'(descr "Pads taken 1:1 from the maker placement drawing (DXF). Body: {B["src"] if B else "none"}. Reconstruction, not a maker footprint file.") (tags "sige1 reconstruction")')
    x0,x1=min(p['x']-p['w']/2 for p in P),max(p['x']+p['w']/2 for p in P); y0,y1=min(p['y']-p['h']/2 for p in P),max(p['y']+p['h']/2 for p in P)
    if B: x0,x1=min(x0,B['cx']-B['L']/2),max(x1,B['cx']+B['L']/2); y0,y1=min(y0,B['cy']-B['W']/2),max(y1,B['cy']+B['W']/2)
    small=len(P)<=2 and nm[:1] in 'RCLE'; fs=.4 if small else .8
    o.append(f'(property "Reference" "REF**" (at 0 0 0) (layer "F.Fab") (effects (font (size {fs*.75} {fs*.75}) (thickness {fs*.12:.3f}))))')
    o.append(f'(property "Value" "{nm}" (at 0 {f4(-(y0)+.8)} 0) (layer "F.Fab") (hide yes) (effects (font (size .5 .5) (thickness .08))))')
    for k in('Datasheet','Description'): o.append(f'(property "{k}" "" (at 0 0 0) (layer "F.Fab") (hide yes) (effects (font (size 1 1) (thickness .15))))')
    o.append('(attr '+('exclude_from_pos_files exclude_from_bom' if nm.startswith(('TP','HOLE')) else 'through_hole' if nm.startswith(('USB20','RJ45')) else 'smd')+')')
    if B:
        L,W,cx,cy=B['L'],B['W'],B['cx'],-B['cy']; bx0,bx1,by0,by1=cx-L/2,cx+L/2,cy-W/2,cy+W/2
        ch=0 if len(P)<=2 else min(1,L/4,W/4)
        pts=[(bx0+ch,by0),(bx1,by0),(bx1,by1),(bx0,by1),(bx0,by0+ch)]
        o.append('(fp_poly (pts '+' '.join(f'(xy {f4(a)} {f4(b)})' for a,b in pts)+') (stroke (width 0.05) (type solid)) (fill no) (layer "F.Fab"))')
        # silkscreen outline as on the photographs: none for chip R and C, corner marks for QFN and SOT, full box for the rest
        if not small and not nm.startswith(('TVS','SON10','CM_IND','SOD')):
            m=.12; segs=[((bx0-m,by0-m),(bx1+m,by0-m)),((bx1+m,by0-m),(bx1+m,by1+m)),((bx1+m,by1+m),(bx0-m,by1+m)),((bx0-m,by1+m),(bx0-m,by0-m))]
            def blocked(x,y): return any(abs(x-p['x'])<p['w']/2+.18 and abs(y+p['y'])<p['h']/2+.18 for p in P)
            for (ax,ay),(ex_,ey_) in segs:
                n=max(2,int(math.hypot(ex_-ax,ey_-ay)/.05)); run=None
                for i in range(n+1):
                    x,y=ax+(ex_-ax)*i/n,ay+(ey_-ay)*i/n; bad=blocked(x,y)
                    if not bad and run is None: run=(x,y)
                    if (bad or i==n) and run:
                        e=(ax+(ex_-ax)*(i-1 if bad else i)/n,ay+(ey_-ay)*(i-1 if bad else i)/n)
                        if math.hypot(e[0]-run[0],e[1]-run[1])>.25: o.append(f'(fp_line (start {f4(run[0])} {f4(run[1])}) (end {f4(e[0])} {f4(e[1])}) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))')
                        run=None
        p1=next((p for p in P if p['num'] in('1','A1')),None)
        if p1 and len(P)>2 and not small:
            # triangle just outside the pad row next to pin 1
            hx=abs(p1['x']); dx=-1 if p1['x']-cx<0 else 1; dy=-1 if -p1['y']-cy<0 else 1
            if abs(p1['x']-cx)/L>=abs(-p1['y']-cy)/W: tx,ty=(min(x0,bx0) if dx<0 else max(x1,bx1))+dx*.45,-p1['y']; tri=[(tx,ty),(tx+dx*.6,ty-.35),(tx+dx*.6,ty+.35)]
            else: tx,ty=p1['x'],(min(-y1,by0) if dy<0 else max(-y0,by1))+dy*.45; tri=[(tx,ty),(tx-.35,ty+dy*.6),(tx+.35,ty+dy*.6)]
            o.append('(fp_poly (pts '+' '.join(f'(xy {f4(a)} {f4(b)})' for a,b in tri)+') (stroke (width 0.05) (type solid)) (fill yes) (layer "F.SilkS"))')
    g=.05 if small else .15
    if not nm.startswith('TP'): o.append(f'(fp_rect (start {f4(x0-g)} {f4(-y1-g)}) (end {f4(x1+g)} {f4(-y0+g)}) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd"))')
    else: o.append(f'(fp_circle (center 0 0) (end {f4(x1+g)} 0) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd"))')
    big=max((p['w']*p['h'] for p in P))
    for p in P:
        num='' if p['num']=='NPTH' else p['num']; at=f'(at {f4(p["x"])} {f4(-p["y"])})'; sz=f'(size {f4(p["w"])} {f4(p["h"])})'; sh=p['s']
        if 'hole' in p:
            hw,hh=p['hole']; dr=f'(drill {f4(hw)})' if hw==hh else f'(drill oval {f4(hw)} {f4(hh)})'
            if not p['plated']: o.append(f'(pad "" np_thru_hole circle {at} (size {f4(hw)} {f4(hw)}) {dr} (layers "*.Cu" "*.Mask"))')
            else: o.append(f'(pad "{num}" thru_hole {sh} {at} {sz} {dr} (layers "*.Cu" "*.Mask") (remove_unused_layers no))')
        elif sh=='poly':
            pts=' '.join(f'(xy {f4(a)} {f4(-b)})' for a,b in p['poly'])
            o.append(f'(pad "{num}" smd custom {at} (size .2 .2) (layers "F.Cu" "F.Mask" "F.Paste") (options (clearance outline) (anchor circle)) (primitives (gr_poly (pts {pts}) (width 0) (fill yes))))')
        else:
            paste='' if nm.startswith('TP') or (nm.startswith(('WQFN','QFN')) and p['w']*p['h']==big) else ' "F.Paste"'
            o.append(f'(pad "{num}" smd {sh} {at} {sz} (layers "F.Cu" "F.Mask"{paste}))')
            if not paste and p['w']>2:   # exposed pad: windowed paste
                k=3 if p['w']>3 else 2; s=p['w']/k*.72
                for i in range(k):
                    for j in range(k): o.append(f'(pad "" smd rect (at {f4(p["x"]+(i-(k-1)/2)*p["w"]/k)} {f4(-p["y"]+(j-(k-1)/2)*p["w"]/k)}) (size {f4(s)} {f4(s)}) (layers "F.Paste"))')
    if B: o.append(f'(model "${{KIPRJMOD}}/3d_models/{nm}.step" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))')
    o.append('(embedded_fonts no))'); open(f'{D}/{nm}.kicad_mod','w').write('\n'.join(o)+'\n')
json.dump(bodies,open('/root/w/bodies.json','w')); print(len(F['lib']),'footprints',sum(1 for b in bodies.values() if b),'bodies')
