# power pours: every power net gets the copper around its own tracks and pads, split at the half-way line to its neighbours
import json,numpy as np,cv2,sys
from scipy import ndimage as ND
from shapely.geometry import Polygon
OX,OY=.0181,.0402; G=.05; g=.1; W,H=int(92/g)+1,int(62/g)+1
name={};cls={}
P=[]
for l in open('/root/w/rt_in.txt'):
    q=l.split()
    if q[0]=='N': name[int(q[1])]=q[3].replace('~',' '); cls[int(q[1])]=q[2]
    elif q[0]=='P': P.append((int(q[3]),int(q[4]),[(float(q[i])+OX,float(q[i+1])+OY) for i in range(9,len(q),2)]))
    elif q[0]=='E': E=[(float(q[i])+OX,float(q[i+1])+OY) for i in range(2,len(q),2)]
LAB=[np.zeros((H,W),np.int32) for _ in range(4)]; c=lambda x,y:(int(round(x/g)),int(round(y/g)))
def poly(im,p,v): cv2.fillPoly(im,[np.array([c(*a) for a in p],np.int32)],v)
sig=[np.zeros((H,W),np.uint8) for _ in range(4)]
for n,m,p in P:
    for l in range(4):
        if m>>l&1:
            if cls.get(n)=='P': poly(LAB[l],p,n)
            else: poly(sig[l],p,1)
for l in open(sys.argv[1]):
    q=l.split()
    if q[0]=='n': n=int(q[1])
    elif q[0]=='p' and cls[n]=='P':
        v=list(map(int,q[2:])); N=[v[i:i+4] for i in range(0,len(v),4)]
        for a,b in zip(N,N[1:]): cv2.line(LAB[a[0]],c(a[1]*G+OX,a[2]*G+OY),c(b[1]*G+OX,b[2]*G+OY),n,3 if a[3] else 2)
    elif q[0]=='v' and cls[n]=='P':
        for l in range(4): cv2.circle(LAB[l],c(int(q[1])*G+OX,int(q[2])*G+OY),2,n,-1)
R=[1.2,2.5,6.0,1.2]; out=[]
bm=np.zeros((H,W),np.uint8); poly(bm,E,1); bm=cv2.erode(bm,np.ones((3,3),np.uint8),iterations=3)
for l in range(4):
    d,ix=ND.distance_transform_edt(LAB[l]==0,return_indices=True); near=LAB[l][ix[0],ix[1]]; near[d*g>R[l]]=0; near[bm==0]=0
    if l in(0,3): # outer layers: keep to the power side of nearby signal pads
        ds=ND.distance_transform_edt(sig[l]==0); near[(d>ds)]=0
    for n in np.unique(near):
        if not n: continue
        m=(near==n).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
        cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
        for k in cs:
            if len(k)<8 or cv2.contourArea(k)*g*g<.25: continue
            p=Polygon([(a[0][0]*g,a[0][1]*g) for a in k]).buffer(0).simplify(.07)
            for q in (p.geoms if p.geom_type=='MultiPolygon' else [p]):
                if q.area>(1.5 if l in(0,3) else 2.0): out.append((l,name[int(n)],round(q.area,2),[(round(x,3),round(y,3)) for x,y in q.exterior.coords[:-1]]))
json.dump(out,open('/root/w/pours.json','w')); print(len(out),'pour areas',[sum(1 for o in out if o[0]==l) for l in range(4)])
