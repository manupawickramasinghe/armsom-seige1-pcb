# ground stitching vias and vias under the exposed pads, added to a finished routing state
import sys,numpy as np,cv2,json
from scipy import ndimage as ND
G=.05; name={}; P=[]; 
for l in open('/root/w/rt_in.txt'):
    q=l.split()
    if q[0]=='N': name[int(q[1])]=q[3]
    elif q[0]=='P': P.append((q[1],q[2],int(q[3]),int(q[4]),int(q[5]),int(q[6]),float(q[7]),[(float(q[i]),float(q[i+1])) for i in range(9,len(q),2)]))
    elif q[0]=='E': E=[(float(q[i]),float(q[i+1])) for i in range(2,len(q),2)]
gnd=[k for k,v in name.items() if v=='GND'][0]; W,H=1841,1241; S=2; g=G/S   # 0.025 mm raster
c=lambda x,y:(int(round(x/g)),int(round(y/g))); cop=[np.zeros((H*S,W*S),np.uint8) for _ in range(4)]; oth=np.zeros((H*S,W*S),np.uint8); hol=oth.copy(); ep=[]
f=lambda im,p:cv2.fillPoly(im,[np.array([c(*a) for a in p],np.int32)],1)
for r,n,net,m,th,e,cl,p in P:
    if e and net==gnd: ep.append((r,p)); continue
    f(oth,p)
    if r[:3]=='FID': x=sum(a[0] for a in p)/len(p); y=sum(a[1] for a in p)/len(p); cv2.circle(oth,c(x,y),int(1.1/g),1,-1)
    if th or r[0]=='H': f(hol,p)
    if net!=gnd or r[:3]=='FID':
        for l in range(4):
            if m>>l&1: f(cop[l],p)
txt=open(sys.argv[1]).read().splitlines()
for l in txt:
    q=l.split()
    if q[0]=='n': net=int(q[1])
    elif q[0]=='p':
        if net==gnd: continue
        v=list(map(int,q[2:])); N=[v[i:i+4] for i in range(0,len(v),4)]
        for a,b in zip(N,N[1:]): cv2.line(cop[a[0]],(a[1]*S,a[2]*S),(b[1]*S,b[2]*S),1,int((.25 if a[3] and b[3] else .1)/g)+1)
    elif q[0]=='v':
        cv2.circle(hol,(int(q[1])*S,int(q[2])*S),int(.08/g),1,-1)
        if net!=gnd:
            for k in range(4): cv2.circle(cop[k],(int(q[1])*S,int(q[2])*S),int((.225 if q[3]=='1' else .15)/g)+1,1,-1)
D=np.min([ND.distance_transform_edt(x==0) for x in cop],0)*g; Do=ND.distance_transform_edt(oth==0)*g; Dh=ND.distance_transform_edt(hol==0)*g
bd=np.zeros_like(oth); f(bd,E); De=ND.distance_transform_edt(bd)*g
out=[]
def tryv(x,y,pad):
    i,j=y*S,x*S
    if not(0<=i<H*S and 0<=j<W*S): return 0
    if D[i,j]<.225+.105 or De[i,j]<.225+.31 or Dh[i,j]<.2+.12 or (not pad and Do[i,j]<.225+.12): return 0
    if any((x-a)**2+(y-b)**2<(.55/G)**2 for a,b in out[-400:]): return 0
    out.append((x,y)); return 1
e0=0
for r,p in ep:
    x0,x1=min(a[0] for a in p)+.3,max(a[0] for a in p)-.3; y0,y1=min(a[1] for a in p)+.3,max(a[1] for a in p)-.3; k=0
    for y in np.arange(y0,y1+.01,.6):
        for x in np.arange(x0,x1+.01,.6): k+=tryv(int(round(x/G)),int(round(y/G)),True)
    print(r,'vias under the exposed pad',k); e0+=k
st=int(float(sys.argv[3])/G)
for y in range(st//2,H,st):
    for x in range(st//2,W,st):
        for dx,dy in((0,0),(6,0),(-6,0),(0,6),(0,-6),(6,6),(-6,-6),(10,-6),(-10,6)):
            if tryv(x+dx,y+dy,False): break
print('stitching vias',len(out)-e0)
k=next(i for i,l in enumerate(txt) if l.startswith('PRES')); txt[k:k]=[f'n {gnd}']+[f'v {x} {y} 1' for x,y in out]; open(sys.argv[2],'w').write('\n'.join(txt)+'\n')
