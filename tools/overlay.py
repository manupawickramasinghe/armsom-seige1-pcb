import json,cv2,numpy as np
F=json.load(open('/root/w/val_fc.json'))['parts']; P='/mnt/project-files/banana-pi-m1s-reconstruction/'
L=[]
big=[r for r in F]; 
for i,a in enumerate(big):
    A=F[a]
    for b in big[i+1:]:
        B=F[b]
        if A['side']!=B['side']: continue
        ox=min(A['bb'][2],B['bb'][2])-max(A['bb'][0],B['bb'][0]); oy=min(A['bb'][3],B['bb'][3])-max(A['bb'][1],B['bb'][1]); oz=min(A['zmax'],B['zmax'])-max(A['zmin'],B['zmin'])
        if ox>.03 and oy>.03 and oz>.03: L.append((round(min(ox,oy),2),a,b))
print('3D bounding boxes that touch:',sorted(L,reverse=True)[:30])
for s in('top','bottom'):
    im=cv2.imread(P+f'reference_images/reference_{s}_rectified_cc-by-sa.png'); 
    im=cv2.resize(im,None,fx=1.5,fy=1.5); k=18
    for r,p in F.items():
        if p['side']!=s: continue
        x0,y0,x1,y1=p['bb']
        if s=='bottom': x0,x1=92-x1,92-x0
        a=(int((x0+3)*k),int((65-y1)*k)); b=(int((x1+3)*k),int((65-y0)*k)); c=(60,220,60) if r[0] not in 'JC' or r.startswith('C') and not r.startswith('CON') else (0,200,255)
        cv2.rectangle(im,a,b,c,2)
    cv2.imwrite(f'/root/w/ov_{s}.png',im)
