# exact maker pads -> canonical footprints + placements
import json,math,re,collections
Q=json.load(open('/root/w/assoc.json')); n=json.load(open('/root/w/num.json')); A=json.load(open('/root/w/attrs.json'))
used={int(i) for r,v in n.items() if v['side']=='bottom' for i in v['pads']}
FREE=[p for i,p in enumerate(Q['pads']['bottom']) if i not in used]
NAME={'J2100':'TFP09_MicroSD_PushPush','U2200':'VQFN15_RNM_2R50X3R00','U2800':'QFN48_6R00X6R00X0R85','U3005':'MODULE_LGA50_15R0X13R0'}
def flat(v,seg=16):
    out=[]
    for i,(x,y,b) in enumerate(v):
        x2,y2,_=v[(i+1)%len(v)]; out.append((x,y))
        if abs(b)>1e-6:
            th=4*math.atan(b); d=math.hypot(x2-x,y2-y); R=d/2/math.sin(abs(th)/2); mx,my=(x+x2)/2,(y+y2)/2; h=R*math.cos(th/2)
            s=1 if b>0 else -1; nx,ny=-(y2-y)/d,(x2-x)/d; cx,cy=mx+nx*h*s,my+ny*h*s
            a0=math.atan2(y-cy,x-cx); k=max(2,int(seg*abs(th)/math.pi))
            for j in range(1,k): a=a0+th*j/k; out.append((cx+R*math.cos(a),cy+R*math.sin(a)))
    return out
def rot(p,a): c,s=math.cos(a),math.sin(a); return (p[0]*c-p[1]*s,p[0]*s+p[1]*c)
def shape(p):
    if p['k']=='c': return dict(s='circle',w=p['w'],h=p['w'])
    v=p['v']; f=flat(v); xs=[q[0] for q in f]; ys=[q[1] for q in f]; w,h=max(xs)-min(xs),max(ys)-min(ys); b=[abs(q[2]) for q in v]
    return dict(f=f,nb=sum(x>1e-6 for x in b),n=len(v))
def classify(f,nb,nv):
    xs=[q[0] for q in f]; ys=[q[1] for q in f]; w,h=max(xs)-min(xs),max(ys)-min(ys); cx,cy=(max(xs)+min(xs))/2,(max(ys)+min(ys))/2
    ar=abs(sum(f[i][0]*f[(i+1)%len(f)][1]-f[(i+1)%len(f)][0]*f[i][1] for i in range(len(f))))/2
    r=ar/(w*h) if w*h else 0; m=min(w,h); ov=(w*h-(1-math.pi/4)*m*m)/(w*h)
    if r>.995: return dict(s='rect',w=w,h=h,cx=cx,cy=cy)
    if abs(r-ov)<.02 and nb: return dict(s='oval',w=w,h=h,cx=cx,cy=cy)
    if nv>20 and abs(r-math.pi/4)<.02: return dict(s='circle',w=w,h=h,cx=cx,cy=cy)
    return None
LIB=collections.OrderedDict(); PL={}; odd=collections.Counter()
def drill(ref,num,p):
    """hole (w,h) , plated , source"""
    if ref in('J2700','J2800'): return ((.9,.9),True,'RCH-SP-32 drawing') if num not in('13','14') else ((1.0,2.4),True,'RCH-SP-32 drawing')
    if ref in('J2500','J2501'): return ((.92,.92),True,'TT2090329 drawing') if num not in('5','6') else ((2.3,2.3),True,'TT2090329 drawing')
    if ref=='J2900' and int(num)>=20: return ((.9,2.7) if num in('20','21') else (.9,1.7),True,'H20030 drawing')
    if ref in('J2200','J2502') and num[0]=='H': return ((.6,1.7) if num in('H3','H4') else (.6,1.2),True,'assumed: pad minus 0.25 mm ring')
    if num=='NPTH': return ((.65,.65),False,'pad size in placement drawing')
    if ref[0]=='H': return ((2.2,2.2),True,'maker footprint name HOLE_2R20_4R00')
def build(ref,a):
    v=n[ref]; P=Q['pads'][v['side']]; out=[]; pts=[P[int(i)] for i in v['pads']]
    xs=[p['x'] for p in pts]; ys=[p['y'] for p in pts]; c=((max(xs)+min(xs))/2,(max(ys)+min(ys))/2)
    for i,num in v['pads'].items():
        p=P[int(i)]; q=rot((p['x']-c[0],p['y']-c[1]),-a); s=shape(p); d=dict(num=num,x=q[0],y=q[1])
        if 'f' in s:
            f=[rot(z,-a) for z in s['f']]; k=classify(f,s['nb'],s['n'])
            if k: d.update(s=k['s'],w=k['w'],h=k['h']); d['x']+=k['cx']; d['y']+=k['cy']
            else: d.update(s='poly',poly=f,w=max(z[0] for z in f)-min(z[0] for z in f),h=max(z[1] for z in f)-min(z[1] for z in f))
        else: d.update(s)
        h=drill(ref,num,p)
        if h:
            (hw,hh),pl,src=h
            if d['w']>d['h'] and hw<hh: hw,hh=hh,hw
            if d['w']<d['h'] and hw>hh: hw,hh=hh,hw
            d.update(hole=(hw,hh),plated=pl,hsrc=src)
        out.append(d)
    return c,out
def same(a,b):
    if len(a)!=len(b): return False
    B=collections.defaultdict(list)
    for q in b: B[q['num']].append(q)
    for p in a:
        if not any(abs(p['x']-q['x'])<.03 and abs(p['y']-q['y'])<.03 and abs(p['w']-q['w'])<.03 and abs(p['h']-q['h'])<.03 and p['s']==q['s'] for q in B[p['num']]): return False
    return True
for ref in sorted(n):
    if ref=='R0': continue
    base=NAME.get(ref) or re.sub(r'[^A-Za-z0-9_.-]','_',A[ref].get('fp',['?'])[0]); hit=None; C={}
    for k in range(8):
        a=k*math.pi/4; C[k]=build(ref,a)
    for nm,f in LIB.items():
        if f['base']!=base: continue
        for k in range(8):
            if same(C[k][1],f['pads']): hit=(nm,k); break
        if hit: break
    if not hit:
        best=None
        for k in range(8):
            ps=C[k][1]
            if sum(p['s']=='poly' for p in ps)>sum(p['s']=='poly' for p in C[(k+1)%8][1]): continue
            q=next((p for p in ps if p['num'] in('1','A1','C')),ps[0]); sc=q['x'] if len(ps)==2 else q['x']-1.001*q['y']
            if ref[0] in 'JC' and len(ps)>4: sc=k if k%2==0 else 99   # connectors keep the board orientation
            if best is None or sc<best[0]-1e-6: best=(sc,k)
        nm=base; i=1
        while nm in LIB: i+=1; nm=f'{base}_v{i}'
        LIB[nm]=dict(base=base,pads=C[best[1]][1],first=ref); hit=(nm,best[1])
    c=C[0][0]; PL[ref]=dict(fp=hit[0],x=c[0] if n[ref]['side']=='top' else -c[0],y=c[1],rot=hit[1]*45,side=n[ref]['side'])
    LIB[hit[0]].setdefault('refs',[]).append(ref)
json.dump(dict(lib=LIB,place=PL),open('/root/w/fps.json','w'))
if __name__=='__main__':
    for k,f in LIB.items():
        sh=collections.Counter((p['s'],round(p['w'],2),round(p['h'],2)) for p in f['pads']); print(k,len(f['refs']),len(f['pads']),dict(sh.most_common(4)),f['refs'][:3])
