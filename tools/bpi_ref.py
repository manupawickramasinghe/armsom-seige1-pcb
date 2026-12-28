import cv2,numpy as np,sys
O=sys.argv[1]; im=cv2.imread('/root/w/photo/bpi2.jpg'); im=im[30:]; cv2.imwrite(O+'/bananapi_docs_interfaces_cc-by-sa.jpg',im,[cv2.IMWRITE_JPEG_QUALITY,90]); S=12
def ref(x,y,r=12):
    p=im[int(y)-r:int(y)+r,int(x)-r:int(x)+r]; hsv=cv2.cvtColor(p,cv2.COLOR_BGR2HSV); m=(hsv[...,1]>60)&(hsv[...,0]>10)&(hsv[...,0]<35)&(hsv[...,2]>130)
    ys,xs=np.nonzero(m); return (x-r+(xs.min()+xs.max())/2,y-r+(ys.min()+ys.max())/2) if len(xs)>20 else (x,y)
for nm,src,dst in(('top',[(288.5,290.5),(755.5,290.5),(755.5,473),(289,486)],[(4,106.39),(88,106.39),(88,69.4),(4,67)]),('bottom',[(298.5,802),(762.5,802),(762.5,997),(298,985)],[(88,106.39),(4,106.39),(4,67),(88,69.4)])):
    s=[ref(*p) for p in src]; print(nm,[tuple(round(v,1) for v in p) for p in s])
    d=[((x if nm=='top' else 92-x)*S+3*S,(127-y)*S) for x,y in dst]
    H,_=cv2.findHomography(np.array(s,float),np.array(d,float)); cv2.imwrite(f'{O}/reference_{nm}_rectified_cc-by-sa.png',cv2.warpPerspective(im,H,(98*S,68*S),flags=cv2.INTER_CUBIC))
