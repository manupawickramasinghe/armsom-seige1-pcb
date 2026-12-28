import json,sys
Q=json.load(open('/root/w/assoc.json')); 
for r in sys.argv[1:]:
    I=Q['info'][r]; P=[Q['pads'][I['side']][k] for k in I['pads']]
    print(r,I['side'],'text',round(I['tx'],2),round(I['ty'],2),'obb',[round(v,2) for v in I['obb'] or []]); print('   ',sorted((p['k'],round(p['x'],2),round(p['y'],2),round(p['w'],2),round(p['h'],2)) for p in P))
