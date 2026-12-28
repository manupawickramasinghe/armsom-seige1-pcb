import json,sys
G=json.load(open(sys.argv[1]))
for P in G:
    if P['page'] in (7,16,20,22):
        for t in P['text']:
            if t['c']==0xff0000 and .8<t['s']<.95: print(P['page'],t['t'],t['d'],t['o'],t['r'],t['f'],t['b'])
