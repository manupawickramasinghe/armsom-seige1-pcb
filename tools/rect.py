import cv2,json,numpy as np
S=16 # px/mm
Q=json.load(open('/root/w/assoc.json')); n=json.load(open('/root/w/num.json'))
print(cv2.imread('/root/w/photo/top.jpg').shape)
top=[((277,274),(4,106.4)),((1153,270),(88,106.4)),((1153,657),(88,69.4)),((274,684),(4,67)),((440.5,260),(19.76,107.72)),((1125,317),(85.34,101.9)),((261,641.5),(2.67,71.02))]
bot=[((269.5,274),(88,106.4)),((1174.5,271),(4,106.4)),((1174.5,698),(4,67)),((270,674.5),(88,69.4)),((1004,257.5),(19.76,107.72)),((268,324),(88.14,101.73)),((1188,654),(2.67,71.02))]
for nm,L,sd in(('top',top,1),('bot',bot,-1)):
    im=cv2.imread(f'/root/w/photo/{nm}.jpg')
    dst=[((x if sd>0 else 92-x)*S+2*S,(126-y)*S) for _,(x,y) in L]
    H,_=cv2.findHomography(np.array([a for a,_ in L],float),np.array(dst,float),0)
    e=cv2.perspectiveTransform(np.array([[a for a,_ in L]],float),H)[0]-np.array(dst); print(nm,np.round(np.hypot(*e.T)/S,2))
    out=cv2.warpPerspective(im,H,(96*S,66*S),flags=cv2.INTER_CUBIC); cv2.imwrite(f'/root/w/photo/{nm}_r.png',out)
    P=Q['pads'][{'top':'top','bot':'bottom'}[nm]]
    ov=out.copy()
    for r,v in n.items():
        if v['side'][:3]!=nm: continue
        items=v['pads'].items()
        for i,p in items:
            q=P[int(i)]; x=q['x'] if sd>0 else 92+q['x']; c=(int(x*S+2*S),int((126-q['y'])*S))
            first=p in('1','A1','C') 
            if len(items)<=2 and r[0] in 'RCL' and not r.startswith('LED'): continue
            cv2.circle(ov,c,3 if first else 1,(0,0,255) if first else (0,255,0),-1)
    cv2.imwrite(f'/root/w/photo/{nm}_ov.png',ov)
