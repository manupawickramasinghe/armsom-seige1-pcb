# corrections proven by board photographs (pin-1 triangles / + marks) and package standards
import json
n=json.load(open('/root/w/num.json')); Q=json.load(open('/root/w/assoc.json')); N=json.load(open('/root/w/net12.json'))
log=[]
for r,v in n.items():
    if r in('Q2101','Q2102','Q2100','D2200','Q3105','Q3101','Q3102','Q3104','Q3103','Q3100'):
        P=Q['pads'][v['side']]; L=[(int(i),P[int(i)]['x'],P[int(i)]['y']) for i in v['pads']]  # component-side view for both sides
        # lone pad = the one farthest from the midpoint of the closest pair
        best=min(((a,b) for a in L for b in L if a[0]<b[0]),key=lambda t:(t[0][1]-t[1][1])**2+(t[0][2]-t[1][2])**2)
        lone=[a for a in L if a not in best][0]; mx=(best[0][1]+best[1][1])/2; my=(best[0][2]+best[1][2])/2
        ux,uy=lone[1]-mx,lone[2]-my  # 'up'
        left=min(best,key=lambda a:(a[1]-mx)*uy-(a[2]-my)*ux) # left of up
        right=[a for a in best if a is not left][0]
        new={str(left[0]):'1',str(right[0]):'2',str(lone[0]):'3'}
        if new!=v['pads']: log.append((r,v['pads'],new)); v['pads']=new
    if r in('LED3100','LED3101'):
        ks=list(v['pads']); 
        P=Q['pads'][v['side']]; ks.sort(key=lambda i:P[int(i)]['x']) # viewed from below: left '-', right '+'
        new={ks[0]:'C',ks[1]:'A'}
        if new!=v['pads']: log.append((r,v['pads'],new)); v['pads']=new
for l in log: print(l)
json.dump(n,open('/root/w/num.json','w'))
for r in('J2200','J2502','J2100','J2900','J2700'):
    v=n[r];P=Q['pads'][v['side']]; s=1 if v['side']=='top' else -1
    print(r,[(p,N['comp'][r].get(p,{}).get('name'),round(P[int(i)]['x']+(0 if s>0 else 92),2),round(P[int(i)]['y'],2)) for i,p in sorted(v['pads'].items(),key=lambda t:P[int(t[0])]['x'])])
