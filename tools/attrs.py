import json,re,math,collections,sys
import numpy as np
from scipy.optimize import linear_sum_assignment as LSA
N=json.load(open('/root/w/net12.json'))
def glyph(t):
    L=(t['r'][2]-t['r'][0]) if t['d']==[1,0] else (t['r'][3]-t['r'][1]); x,y=t['o']
    return (x,y-.58,x+L,y) if t['d']==[1,0] else (x-.58,y-L,x,y)
def rd(a,b): return math.hypot(max(a[0]-b[2],b[0]-a[2],0),max(a[1]-b[3],b[1]-a[3],0))
A=collections.defaultdict(dict)
FP=re.compile(r'(R|C|L)(0201|0402|0603|0805|1206)(_BGA)?|SOT[_-]?\w+|QFN\w+|WQFN-24|BGA\d+\w+|IND_\d+|CRY\d_\w+|ESD0402|SON10\w+|SOD_323|TSSOP\w+|CM_IND_\d+|LED_\w+|ANT_RF4_\w+|TS_1088|HOLE_\w+_4R00|TP_1\.0|WF_0R8_\w+|SMT_40_2_54MM|HYC107-USBC14-140|RJ45_\w+|xfmr-\S+|hdmia19\w+|USB20A4\w+')
for P in N['pages']:
    pn=P['page']; G=[g for g in P['gates']]
    items=collections.defaultdict(list)
    for t in P['text']:
        if t.get('used') or t.get('att') or t['s']>.95 or t['s']<.8: continue
        s=t['t']; isref=re.match(r'^(TVS|CON|LED|FB|SW|[A-Z])\d{4}[A-Z]?$',s)
        if t['c']==0xff00: items['value' if s in('NC','DNP') else 'x'].append((t,s)); continue
        m=FP.search(s)
        if m and not(t['b'] and t['c'] in(0x80,0xa0) and not s in('HOLE_2R20',)): items['fp'].append((t,m.group(0)));
        if t['c'] in(0x80,0xa0) and t['b'] and not isref: 
            if s=='TP_1.0' : items['fp'].append((t,s))
            items['value'].append((t,s)); continue
        if t['c'] in (0,0x80,0xa0):
            m=re.search(r'\d+(\.\d+)?%',s); m and items['tol'].append((t,m.group(0)))
            m=re.search(r'(?<![\w.])\d+(\.\d+)?V(?![\w=<])',s); m and items['volt'].append((t,m.group(0)))
            m=re.search(r'X5R|C0G|X7R',s); m and items['diel'].append((t,m.group(0)))
    for kind,L in items.items():
        # one row per distinct component gate; skip the footprints that every part of a multi-gate chip repeats
        C=np.full((len(G),len(L)),50.)
        for i,g in enumerate(G):
            rt=glyph(g['rt']); bb=g['bb']; two=len(g['pins'])==2
            for j,(t,s) in enumerate(L):
                gl=glyph(t); d1=rd(gl,rt); d2=rd(gl,bb); same=(t['d']==g['rt']['d'])
                c=min(d1+.35*d2,.6*d1+d2)+(0 if same else 1.5)
                if d1>14 or d2>11: continue
                r=g['ref'][0]; k2=g['ref'][:2]
                if kind=='fp':
                    m=re.match(r'^(R|C|L)\d{4}',s)
                    if m and not (m.group(1)==r or (m.group(1)=='L' and k2 in('FB',))) or (not m and r in 'RC' and k2!='CO'): continue
                if kind=='tol' and r not in 'RFL': continue
                if kind in('volt','diel') and r!='C': continue
                if kind=='value':
                    if r=='C' and k2!='CO' and not re.match(r'^[\d.]+(pF|nF|uF)|^NC$|^DNP$|^0R$|^1nF/2KV',s): continue
                    if r=='R' and not re.match(r'^[\d.]+[RKM]?$|^NC$|^DNP$',s): continue
                    if r not in 'RC' and re.match(r'^[\d.]+(pF|nF|uF|R|K|M)$',s): continue
                C[i,j]=c
        a,b=LSA(C)
        for i,j in zip(a,b):
            if C[i,j]<50:
                g=G[i]; base=g['base']
                if kind not in A[base] or A[base][kind][1]>C[i,j]: A[base][kind]=(L[j][1],round(float(C[i,j]),2),pn)
                L[j][0].setdefault('u2',[]).append(kind)
    left=[t['t'] for t in P['text'] if t['c'] in (0x80,0xa0,0xff00) and t['b'] and not t.get('used') and not t.get('att') and not t.get('u2')]
    if left: print(pn,'left over',left)
MAN={'CON3100':('PZ2.54-2x20-SMT','SMT_40_2_54MM'),'J2100':('TFP09-2-12B',None),'J2200':('HYC107-USBC14-140','HYC107-USBC14-140'),'J2502':('HYC107-USBC14-140','HYC107-USBC14-140'),
'J2700':('RCHSP32-DW-GY-LB2','RJ45_RCHSP32_DW'),'J2800':('RCHSP32-DW-GY-LB2','RJ45_RCHSP32_DW'),'L2700':('QG2439S','xfmr-smd_30f-81anl'),'L2800':('QG2439S','xfmr-smd_30f-81anl'),
'Q2101':('S8050','SOT_323'),'Q2102':('S8050','SOT_323'),'U1000':('RK3528A','BGA401_13R50X13R30X1R25'),'U3000':('LPDDR4_200P','BGA200_15R0X10R0X0R9_2L'),'U2000':('EMMC_B153_2L','BGA153_13RX11R5X0R9_2L'),'U2200':('TPS630701RNMR',None),
'U3005':('AP6275S / BW3752-50B1',None),'U2800':('RTL8125BG-CG',None),'U2400':('FE1.1s_QFN','WQFN-24'),'U2700':('RTL8211F-CG','QFN40_5R00X5R00X0R90_T'),'U2202':('AMS1117-1.8','SOT-223'),'J2900':('HDMI_TYPE_A','hdmia19_hdmi_01a')}
for r,(v,f) in MAN.items():
    A[r]['value']=(v,0,A[r].get('value',(0,0,0))[2]); 
    if f: A[r]['fp']=(f,0,0)
    else: A[r].pop('fp',None)
for r,c in sorted(N['comp'].items()):
    a=A[r]; need=['value','fp'] if r[0]!='C' or r[:3]=='CON' else ['value','fp']
    miss=[k for k in need if k not in a]
    if miss: print('missing',r,miss,dict(a))
    far=[(k,v) for k,v in a.items() if v[1]>11]
    if far: print('far',r,far)
json.dump(A,open('/root/w/attrs.json','w'))

g=collections.defaultdict(list)
for r,a in A.items(): g[(re.match('[A-Z]+',r).group(0),a.get('value',['?'])[0],a.get('fp',['?'])[0],a.get('tol',[''])[0],a.get('volt',[''])[0],a.get('diel',[''])[0])].append(r)
if len(sys.argv)>1:
    for k,v in sorted(g.items()): print('|'.join(k),len(v),' '.join(sorted(v)))
