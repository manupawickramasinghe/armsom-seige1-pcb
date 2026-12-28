import json,re,math,uuid,collections,os,sys
OUT=sys.argv[1]; PRJ='banana_pi_m1s'
m=json.load(open('/root/w/net12.json')); A=json.load(open('/root/w/attrs.json')); FP=json.load(open('/root/w/fps.json')); G12={p['page']:p for p in json.load(open('/root/w/g12.json'))}
comp=m['comp']; NS=uuid.UUID('6f1c7a52-0000-4000-8000-5167653100ff'); U=lambda *a:str(uuid.uuid5(NS,'/'.join(map(str,a))))
K=2.54; R=lambda v:round(v*2)/2; mm=lambda v:('%.4f'%(v*K)).rstrip('0').rstrip('.') if abs(v)>1e-9 else '0'
esc=lambda s:str(s).replace('\\','\\\\').replace('"','\\"')
lesc=lambda s:s.replace('/','{slash}')
INV={} 
if os.path.exists('/root/w/inv.json'): INV=json.load(open('/root/w/inv.json'))
def ptype(ref,name,num,net,base):
    c=ref[0]; nm=(name or '')
    if c!='U': return 'passive'
    if net.startswith('unconnected') and re.match(r'^(NC|DNU|RFU|VSF)',nm): return 'no_connect'
    if re.search(r'VSS|^GND|^AGND|^PGND|^E_Pad|^FB2$|^VSEL$',nm) and net.endswith('GND'): return 'power_in'
    if ref=='U2202': return {'2':'power_out','3':'power_in','4':'passive','1':'power_in'}[num]
    if nm=='VDAC_IOUTN': return 'passive'
    if nm=='VD33': return 'power_out'
    if nm.startswith('ODT_CA'): return 'input'
    if ref=='U2200': return {'7':'power_out','8':'passive','2':'open_collector','12':'power_in','13':'power_in','14':'input','1':'input'}.get(num,'passive')
    if re.match(r'^(U2100|U2302|U3003|U250[012])$',ref): return {'OUT':'power_out','VOUT':'power_out','IN':'power_in','EN':'input','OCB':'open_collector','GND':'power_in'}.get(nm,'passive')
    if re.match(r'^(U2201|U230[013]|U2801|U3002)$',ref): return {'VIN':'power_in','EN':'input','GND':'power_in'}.get(nm,'passive')
    if ref=='U2203': return {'VDD':'power_in','VSS':'power_in','SCL':'input','SDA':'bidirectional','INT':'open_collector','CLKOUT':'output','OSCI':'input','OSCO':'output'}[nm]
    if ref=='U2700' and nm=='REG_OUT': return 'power_out'
    if re.search(r'VDD(?!i)|VCC|^VBAT|^VPL',nm) and '|' not in nm: return 'power_in'
    if re.search(r'XIN|XTAL_IN|CKXTAL1|OSC_XIN',nm): return 'input'
    if re.search(r'XOUT|XTAL_OUT|CKXTAL2',nm): return 'passive'
    if re.search(r'REXT|RSET|RZQ|^ZQ|VREF|ANT|CBUCK|VLX|ABUCK',nm): return 'passive'
    return 'bidirectional'
SHEETS=[('01_main_soc','Main SoC',[('01a_soc_power','SoC power and ground',6),('01b_soc_osc_pll_pmuio','SoC oscillator, PLL, PMUIO',7),('01c_soc_ddr_phy','SoC DDR PHY',8),('01d_soc_vccio1_vccio2','SoC VCCIO1 and VCCIO2',9),('01e_soc_usb_pcie','SoC USB and PCIe PHY',10),('01f_soc_saradc_otp','SoC SARADC and OTP',11),('01g_soc_hdmi_phy','SoC HDMI PHY',12),('01h_soc_acodec_fephy','SoC audio codec, VDAC, FEPHY',13),('01i_soc_vccio0_3_4','SoC VCCIO0, VCCIO3, VCCIO4',14)]),
('02_memory_storage','Memory and storage',[('02a_lpddr4x','LPDDR4X',15),('02b_emmc','eMMC',16),('02c_microsd','microSD',17)]),
('03_power','Power management',[('03a_dcin_5v_3v3_1v8_rtc','DC input, 5 V, 3.3 V, 1.8 V, RTC',18),('03b_core_ddr_supplies','Core and DDR supplies',19)]),
('04_ethernet','Ethernet',[('04a_gbe_rtl8211f','1 GbE RTL8211F',23),('04b_2g5_rtl8125bg','2.5 GbE RTL8125BG',24)]),
('05_usb','USB',[('05a_usb_hub','USB 2.0 hub',20),('05b_usb_connectors','USB connectors and power switches',21)]),
('06_hdmi','HDMI and display',25),('07_wireless','Wireless',22),('08_gpio','GPIO and expansion',(26,'gpio')),('09_debug','Debug and programming',(26,'debug')),('10_misc','Miscellaneous',(26,'misc'))]
def region(x,y): 
    if y<19 and x<66: return 'misc'
    if x<66 and y<54: return 'debug'
    if x<66 or y<54: return 'gpio'
    return 'misc' if x<112 else 'debug'
PG={P['page']:P for P in m['pages']}
# ------- symbols
LIB={}; GATE={}
def gate_graphics(P,g,ox,oy):
    out=[]; bb=g['bb']; cur=None
    def flush():
        nonlocal cur
        if cur: out.append(('poly',cur[0],cur[1],cur[2])); cur=None
    for k in g['cl']:
        for i in P['cl'][k]:
            q=P['prim'][i]; pts=q['p']; c=(sum(a[0] for a in pts)/len(pts),sum(a[1] for a in pts)/len(pts))
            if not(bb[0]-1<=c[0]<=bb[2]+1 and bb[1]-.7<=c[1]<=bb[3]+.7): continue
            if q['k']=='c':
                p0,p1,p2,p3=pts; pts=[[ (1-t)**3*p0[z]+3*(1-t)**2*t*p1[z]+3*(1-t)*t*t*p2[z]+t**3*p3[z] for z in(0,1)] for t in [j/6 for j in range(7)]]
            pts=[(round(a-ox,2),round(-(b-oy),2)) for a,b in pts]
            if cur and cur[0][-1]==pts[0] and cur[1]==q['fill']: cur[0].extend(pts[1:])
            else: flush(); cur=[list(pts),q['fill'],q['dash']]
    flush(); return out
for P in m['pages']:
    for gi,g in enumerate(P['gates']):
        base=g['base']; let=g['ref'][len(base):]; unit=(ord(let)-64) if let else 1
        pins=[]; 
        for p in g['pins']: pins.append(dict(o=(R(p['o'][0]),R(p['o'][1])),b=(R(p['b'][0]*2)/2 if abs(p['b'][0]*2%1)>.05 else p['b'][0],p['b'][1]),num=p['num'],name=p.get('name')))
        xs=[p['o'][0] for p in pins]; ys=[p['o'][1] for p in pins]
        ox,oy=round((min(xs)+max(xs))/2),round((min(ys)+max(ys))/2)
        g['org']=(ox,oy); g['unit']=unit; g['P']=pins
        gg=gate_graphics(P,g,ox,oy)
        GATE.setdefault(base,{})[unit]=(P['page'],g,gg)
def pinsig(base):
    s=[]
    for u,(pg,g,gg) in sorted(GATE[base].items()):
        ox,oy=g['org']
        s.append((u,tuple(sorted((p['num'],p['name'] or '~',p['o'][0]-ox,oy-p['o'][1],round(p['b'][0]-ox,1),round(oy-p['b'][1],1),ptype(base,p['name'],p['num'],comp[base][p['num']]['net'],base)) for p in g['P'])),len(gg)))
    return tuple(s)
SYM={}; bysig={}
for base in sorted(GATE):
    pre=re.match(r'[A-Z]+',base).group(0); val=re.sub(r'[^A-Za-z0-9_.+-]','_',A[base]['value'][0]); sig=pinsig(base)
    generic=pre in('R','C','L','FB','TVS','LED','D','Q','SW','Y','H','T')
    if pre=='CON' and base=='CON3100': pre='CON'
    key=(pre if generic else val,sig)
    if key not in bysig:
        nm=pre if generic else val; k=1; n2=nm
        while n2 in LIB: k+=1; n2=f'{nm}_{k}'
        bysig[key]=n2; LIB[n2]=(base,sig)
    SYM[base]=bysig[key]
def font(s=1.27,j=''): return f'(effects (font (size {s} {s})){(" (justify "+j+")") if j else ""})'
def symdef(nm,lib='sige1:'):
    base,sig=LIB[nm]; pre=re.match(r'[A-Z]+',base).group(0); hide=all(p[1]=='~' for u,ps,n in sig for p in ps)
    twopin=sum(len(ps) for u,ps,n in sig)<=2
    o=[f'(symbol "{lib}{nm}" (pin_numbers (hide {"yes" if twopin and pre in("R","C","L","FB","T","H") else "no"})) (pin_names (offset 0.508) (hide {"yes" if hide else "no"})) (exclude_from_sim no) (in_bom yes) (on_board yes)',
      f'(property "Reference" "{pre}" (at 0 2.54 0) {font()})',f'(property "Value" "{esc(nm)}" (at 0 -2.54 0) {font()})',f'(property "Footprint" "" (at 0 0 0) (hide yes) {font()})',f'(property "Datasheet" "" (at 0 0 0) (hide yes) {font()})',f'(property "Description" "" (at 0 0 0) (hide yes) {font()})']
    for u,ps,n in sig:
        pg,g,gg=GATE[base][u]; o.append(f'(symbol "{nm}_{u}_1"')
        for _,pts,fill,dash in gg:
            o.append('(polyline (pts '+' '.join(f'(xy {mm(a)} {mm(b)})' for a,b in pts)+f') (stroke (width 0) (type {"dash" if dash else "default"})) (fill (type {"outline" if fill else "none"})))')
        for num,name,x,y,bx,by,t in ps:
            dx,dy=bx-x,by-y; L=math.hypot(dx,dy)
            ang=0 if L<.05 else (0 if dx>abs(dy) else 180 if dx<-abs(dy) else 90 if dy>0 else 270)
            o.append(f'(pin {t} line (at {mm(x)} {mm(y)} {ang}) (length {mm(L)}) (name "{esc(name)}" {font()}) (number "{num}" {font()}))')
        o.append(')')
    o.append('(embedded_fonts no))'); return '\n'.join(o)
PWR=collections.OrderedDict()
def pwrdef(name,lib='sige1_pwr:'):
    g=name=='GND' or name.endswith('_GND'); nm=lesc(name)
    gr=('(polyline (pts (xy 0 0) (xy 0 -1.27) (xy 1.27 -1.27) (xy 0 -2.54) (xy -1.27 -1.27) (xy 0 -1.27)) (stroke (width 0) (type default)) (fill (type none)))' if g else '(polyline (pts (xy 0 0) (xy 0 1.27)) (stroke (width 0) (type default)) (fill (type none))) (circle (center 0 1.778) (radius 0.508) (stroke (width 0) (type default)) (fill (type none)))')
    return f'(symbol "{lib}{nm}" (power) (pin_numbers (hide yes)) (pin_names (offset 0) (hide yes)) (exclude_from_sim no) (in_bom yes) (on_board yes) (property "Reference" "#PWR" (at 0 0 0) (hide yes) {font()}) (property "Value" "{esc(name)}" (at 0 {-3.81 if g else 3.81} 0) {font()}) (property "Footprint" "" (at 0 0 0) (hide yes) {font()}) (property "Datasheet" "" (at 0 0 0) (hide yes) {font()}) (property "Description" "Power symbol: global net {esc(name)}" (at 0 0 0) (hide yes) {font()}) (symbol "{nm}_0_1" {gr}) (symbol "{nm}_1_1" (pin power_in line (at 0 0 {270 if g else 90}) (length 0) (name "{esc(name)}" {font()}) (number "1" {font()}))) (embedded_fonts no))'
FLAG=f'(symbol "sige1_pwr:PWR_FLAG" (power) (pin_numbers (hide yes)) (pin_names (offset 0) (hide yes)) (exclude_from_sim no) (in_bom yes) (on_board yes) (property "Reference" "#FLG" (at 0 0 0) (hide yes) {font()}) (property "Value" "PWR_FLAG" (at 0 3.81 0) {font()}) (property "Footprint" "" (at 0 0 0) (hide yes) {font()}) (property "Datasheet" "" (at 0 0 0) (hide yes) {font()}) (property "Description" "Marks a net that is fed through a passive part, so ERC knows it is powered" (at 0 0 0) (hide yes) {font()}) (symbol "PWR_FLAG_0_1" (polyline (pts (xy 0 0) (xy 0 1.27) (xy -1.016 1.905) (xy 0 2.54) (xy 1.016 1.905) (xy 0 1.27)) (stroke (width 0) (type default)) (fill (type none)))) (symbol "PWR_FLAG_1_1" (pin power_out line (at 0 0 90) (length 0) (name "pwr" {font()}) (number "1" {font()}))) (embedded_fonts no))'
# ------- which nets need a PWR_FLAG
types=collections.defaultdict(set); at={}
for b in comp:
    for num,q in comp[b].items():
        t=ptype(b,q['name'],num,q['net'],b); types[q['net']].add(t)
for l in m['labels']:
    if l[1]=='power': types[l[2]].add('power_in')
need=[n for n,t in types.items() if 'power_in' in t and 'power_out' not in t]
order=['L','FB','J','CON','D','Q','R','C','U']
FLAGPIN={}
for net in need:
    l=[(order.index(re.match('[A-Z]+',b).group(0)) if re.match('[A-Z]+',b).group(0) in order else 99,b,p) for b in comp for p in comp[b] if comp[b][p]['net']==net]
    # a supply made by an inductor or bead comes first, then connectors, then the rest
    FLAGPIN[net]=min(l)[1:]
rootu=U('root'); ncount=[0]
def onseg(p,a,b): 
    (x,y),(x1,y1),(x2,y2)=p,a,b
    return min(x1,x2)-1e-6<=x<=max(x1,x2)+1e-6 and min(y1,y2)-1e-6<=y<=max(y1,y2)+1e-6 and abs((x2-x1)*(y-y1)-(y2-y1)*(x-x1))<1e-6
unnamed_flag=[n for n in need if n.startswith('Net-(')]; named_flag=[n for n in need if not n.startswith('Net-(')]
pagecount={}
def body(pagespec,path,fname,title,paper):
    if isinstance(pagespec,tuple): page,reg=pagespec
    else: page,reg=pagespec,None
    P=PG[page]; ok=(lambda x,y:True) if reg is None else (lambda x,y:region(x,y)==reg)
    o=[]; libs=collections.OrderedDict(); pl=collections.OrderedDict()
    W=[]; seen=set()
    for a,b in P['W']:
        if not ok((a[0]+b[0])/2,(a[1]+b[1])/2): continue
        a=(R(a[0]),R(a[1])); b=(R(b[0]),R(b[1]))
        if a==b or (min(a,b),max(a,b)) in seen: continue
        seen.add((min(a,b),max(a,b))); W.append((a,b))
    gates=[g for g in P['gates'] if ok((g['bb'][0]+g['bb'][2])/2,(g['bb'][1]+g['bb'][3])/2)]
    pinpts=collections.Counter(p['o'] for g in gates for p in g['P'])
    for i,(a,b) in enumerate(W): o.append(f'(wire (pts (xy {mm(a[0])} {mm(a[1])}) (xy {mm(b[0])} {mm(b[1])})) (stroke (width 0) (type default)) (uuid "{U(fname,"w",i)}"))')
    # junctions: the maker's dots, plus T joins that KiCad needs as dots
    J={(R(x),R(y)) for x,y in P['J'] if ok(x,y)}
    ends=collections.Counter(e for w in W for e in w)
    cand=set(ends)|set(pinpts)
    for c in cand:
        mid=sum(1 for a,b in W if onseg(c,a,b) and c not in(a,b)); n=ends[c]+2*mid+pinpts[c]
        if n>=3: J.add(c)
    for c in sorted(J): o.append(f'(junction (at {mm(c[0])} {mm(c[1])}) (diameter 0) (color 0 0 0 0) (uuid "{U(fname,"j",c)}"))')
    par={}
    def fnd(a):
        par.setdefault(a,a)
        while par[a]!=a: a=par[a]
        return a
    for a,b in W: par[fnd(a)]=fnd(b)
    for c in list(par):
        for a,b in W:
            if c not in(a,b) and onseg(c,a,b) and (c in J): par[fnd(c)]=fnd(a)
    powpts={(R(p['at'][0]),R(p['at'][1])) for p in P['power']}
    offpts={(R(l[3][0]),R(l[3][1])) for l in m['labels'] if l[0]==page and l[1]=='off'}
    free=[e for e,n in ends.items() if n==1 and pinpts[e]==0 and e not in powpts and e not in offpts and not any(e not in w and onseg(e,*w) for w in W)]
    # port lists at the page edge: a wire stub that ends in nothing. Dropped, the names join elsewhere on the page
    pinroots={fnd(p['o']) for g in gates for p in g['P'] if p['o'] in par}|{fnd(x) for x in powpts if x in par}
    for g in gates:
        for p in g['P']:
            for a,b in W:
                if onseg(p['o'],a,b): pinroots.add(fnd(a))
    dead={fnd(e) for e in free}-pinroots
    W[:]=[w for w in W if fnd(w[0]) not in dead]; free=[e for e in free if fnd(e) not in dead]
    o[:]=[f'(wire (pts (xy {mm(a[0])} {mm(a[1])}) (xy {mm(b[0])} {mm(b[1])})) (stroke (width 0) (type default)) (uuid "{U(fname,"w",i)}"))' for i,(a,b) in enumerate(W)]+[q for q in o if q.startswith('(junction')]
    gdone=set()
    for l in m['labels']:
        if l[0]==page and l[1]=='off': gdone.add((l[2],fnd((R(l[3][0]),R(l[3][1])))))
    lab=[l for l in m['labels'] if l[0]==page and ok(*l[3])]
    pg_glob={l[2] for l in lab if l[1]=='off'}; used=set()
    def place_pwr(name,x,y,ang,key,sym=None):
        ncount[0]+=1; s=sym or lesc(name); lib='sige1_pwr:'
        pl[s]=name if not sym else None
        ref=('#FLG' if sym else '#PWR')+'%04d'%ncount[0]; g=name=='GND' or name.endswith('_GND')
        if not sym: PWR[name]=1
        v={0:(0,2.2 if g else -2.6),180:(0,-2.2 if g else 2.6),90:((2.6 if g else -2.6),0),270:((-2.6 if g else 2.6),0)}[ang]
        o.append(f'(symbol (lib_id "{lib}{s}") (at {mm(x)} {mm(y)} {ang}) (unit 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (uuid "{U(fname,"p",key)}") (property "Reference" "{ref}" (at {mm(x)} {mm(y)} 0) (hide yes) {font()}) (property "Value" "{esc(name)}" (at {mm(x+v[0])} {mm(y+v[1])} 0) {"(hide yes)" if g and name=="GND" else ""} {font()}) (property "Footprint" "" (at 0 0 0) (hide yes) {font()}) (property "Datasheet" "" (at 0 0 0) (hide yes) {font()}) (property "Description" "" (at 0 0 0) (hide yes) {font()}) (pin "1" (uuid "{U(fname,"pp",key)}")) (instances (project "{PRJ}" (path "{path}" (reference "{ref}") (unit 1)))))')
    def glabel(name,x,y,key):
        dirs=[]
        for a,b in W:
            for e,f in((a,b),(b,a)):
                if e==(x,y): dirs.append((f[0]-x,f[1]-y))
        for g in gates:
            for p in g['P']:
                if p['o']==(x,y): dirs.append((p['b'][0]-x,p['b'][1]-y))
        dx=sum(d[0] for d in dirs); dy=sum(d[1] for d in dirs)
        if abs(dx)>=abs(dy): ang,j=(180,'right') if dx>0 else (0,'left')
        else: ang,j=(90,'left') if dy>0 else (270,'right')
        o.append(f'(global_label "{esc(lesc(name))}" (shape bidirectional) (at {mm(x)} {mm(y)} {ang}) (fields_autoplaced yes) {font(1.27,j)} (uuid "{U(fname,"gl",key)}") (property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at 0 0 0) (hide yes) {font()}))')
    kinds={}
    for p in P['power']: kinds[(R(p['at'][0]),R(p['at'][1]))]=p
    for i,(_,k,name,pt,d) in enumerate(lab):
        x,y=R(pt[0]),R(pt[1])
        if (k,name,x,y) in used: continue
        used.add((k,name,x,y))
        if k=='power':
            q=kinds.get((x,y))
            if q is None and not name.endswith('_GND'):
                fr=[e for e in free if (x,y) in par and fnd(e)==fnd((x,y))]
                if fr: x,y=fr[0]; free.remove(fr[0])
                glabel(name,x,y,i); continue
            g=name=='GND' or name.endswith('_GND'); a=(d[0],d[1])
            h=abs(a[0])>abs(a[1])
            if g: ang=(90 if a[0]>0 else 270) if h else (0 if a[1]>0 else 180)
            else: ang=(270 if a[0]>0 else 90) if h else (0 if a[1]<0 else 180)
            place_pwr(name,x,y,ang,i)
        elif k=='off':
            if (x,y) in par and fnd((x,y)) in dead: continue
            glabel(name,x,y,i)
        else:
            on=any(onseg((x,y),a,b) for a,b in W)
            if not on:
                c=[p['o'] for g in gates for p in g['P'] if min(p['o'][0],p['b'][0])-.3<=pt[0]<=max(p['o'][0],p['b'][0])+.3 and min(p['o'][1],p['b'][1])-.3<=pt[1]<=max(p['o'][1],p['b'][1])+.3]
                c+=[e for a,b in W for e in(a,b) if abs(e[0]-x)+abs(e[1]-y)<=1]
                if not c: print('label off wire',page,name,pt); continue
                x,y=min(c,key=lambda e:abs(e[0]-x)+abs(e[1]-y))
            root=None
            for a,b in W:
                if onseg((x,y),a,b): root=fnd(a); break
            fr=[e for e in free if root is not None and fnd(e)==root]
            glob=name in pg_glob or len(NP[name])>1
            if (name,root) in gdone and not fr: continue
            if root is not None: gdone.add((name,root))
            if fr:
                e=min(fr,key=lambda e:abs(e[0]-x)+abs(e[1]-y)); free.remove(e); x,y=e
                if glob: glabel(name,x,y,i); continue
                w=next(w for w in W if e in w); o_=w[0] if w[1]==e else w[1]; ang=(0 if o_[0]<x else 180) if o_[1]==y else (90 if o_[1]>y else 270)
                j='left bottom' if ang in(0,90) else 'right bottom'
                o.append(f'(label "{esc(lesc(name))}" (at {mm(x)} {mm(y)} {(ang+180)%360}) (fields_autoplaced yes) {font(1.27,"left bottom" if (ang+180)%360 in(0,90) else "right bottom")} (uuid "{U(fname,"l",i)}"))'); continue
            ang=0 if d==[1,0] else 90
            if glob: o.append(f'(global_label "{esc(lesc(name))}" (shape bidirectional) (at {mm(x)} {mm(y)} {ang}) (fields_autoplaced yes) {font(1.27,"left")} (uuid "{U(fname,"gl",i)}") (property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at 0 0 0) (hide yes) {font()}))')
            else: o.append(f'(label "{esc(lesc(name))}" (at {mm(x)} {mm(y)} {ang}) (fields_autoplaced yes) {font(1.27,"left bottom")} (uuid "{U(fname,"l",i)}"))')
    txt=[t for t in P['text']]
    for g in gates:
        base=g['base']; ox,oy=g['org']; a=A[base]; val=a['value'][0]; nm=SYM[base]; libs[nm]=1; rt=g['rt']
        dnp='yes' if val in('NC','DNP') or base in DNP else 'no'
        cand=[t for t in txt if t['t']==val or (t['t'].replace(' ','')==val)]
        vt=min(cand,key=lambda t:abs(t['o'][0]-rt['o'][0])+abs(t['o'][1]-rt['o'][1])) if cand else None
        if vt and abs(vt['o'][0]-rt['o'][0])+abs(vt['o'][1]-rt['o'][1])>14 and len(g['pins'])<5: vt=None
        vp=(vt['o'][0],vt['o'][1]-.35,0 if vt['d']==[1,0] else 90) if vt else (rt['o'][0],rt['o'][1]+.7,0 if rt['d']==[1,0] else 90)
        rp=(rt['o'][0],rt['o'][1]-.35,0 if rt['d']==[1,0] else 90)
        sm=1.0 
        props=[('Footprint','sige1:'+FP['place'][base]['fp'] if base in FP['place'] else ''),('Datasheet',INV.get(base,{}).get('ds','')),('Description',INV.get(base,{}).get('fn',''))]
        for lbl,key in(('Tolerance','tol'),('Voltage','volt'),('Dielectric','diel')):
            if key in a and not(key=='tol' and base in('L1600','L2502')): props.append((lbl,'5%' if base=='R1608' and key=='tol' else a[key][0]))
        props+=[('Source',f'Maker schematic V1.2, page {page}'),('MPN',INV.get(base,{}).get('pn','')),('Manufacturer',INV.get(base,{}).get('mfr','')),('Confidence',INV.get(base,{}).get('conf',''))]
        s=[f'(symbol (lib_id "sige1:{nm}") (at {mm(ox)} {mm(oy)} 0) (unit {g["unit"]}) (exclude_from_sim no) (in_bom {"no" if base[0] in "HT" and base[:3]!="TVS" else "yes"}) (on_board yes) (dnp {dnp}) (uuid "{U("sym",base,g["unit"])}")',
           f'(property "Reference" "{base}" (at {mm(rp[0])} {mm(rp[1])} {rp[2]}) {font(sm,"left")})',f'(property "Value" "{esc(val)}" (at {mm(vp[0])} {mm(vp[1])} {vp[2]}) {font(sm,"left")})']
        for k,v in props: s.append(f'(property "{k}" "{esc(v)}" (at {mm(ox)} {mm(oy)} 0) (hide yes) {font()})')
        for p in g['P']: s.append(f'(pin "{p["num"]}" (uuid "{U("pin",base,p["num"])}"))')
        s.append(f'(instances (project "{PRJ}" (path "{path}" (reference "{base}") (unit {g["unit"]})))))'); o.append('\n'.join(s)); BASES[base]=1
        for p in g['P']:
            net=comp[base][p['num']]['net']
            if net.startswith('unconnected') and ptype(base,p['name'],p['num'],net,base)!='no_connect': o.append(f'(no_connect (at {mm(p["o"][0])} {mm(p["o"][1])}) (uuid "{U(fname,"nc",base,p["num"])}"))')
            if FLAGPIN.get(net)==(base,p['num']) and net not in FLAGGED: FLAGGED[net]=1; place_pwr('PWR_FLAG',p['o'][0],p['o'][1],0,'f'+net,'PWR_FLAG')
    if free: print('free ends',page,len(free),sorted(free)[:6])
    L=[symdef(n) for n in libs]+[pwrdef(v) if v else FLAG for v in pl.values()]
    return L,o
NP=collections.defaultdict(set)
for l in m['labels']: NP[l[2]].add((l[0],region(*l[3]) if l[0]==26 else ''))
LOCAL=collections.defaultdict(list); BASES={}; FLAGGED={}; DNP={'R3005'}
PWRNAMES={p['name'] for P in m['pages'] for p in P['power'] if p.get('name')}
PAPER={A3 if 0 else k:v for k,v in ()} if 0 else {}
def paper(pg):
    w=G12[pg]['w']; return 'A4' if w<130 else 'A3' if w<200 else 'A2'
def write(path,uid,paper_,title,comment,libs,items,sheetinst=''):
    t=f'(kicad_sch (version 20250114) (generator "eeschema") (generator_version "9.0") (uuid "{uid}") (paper "{paper_}")\n(title_block (title "{esc(title)}") (date "2026-12-28") (rev "recon-1.2") (company "Reconstruction of the Banana Pi M1S / ArmSoM Sige1") (comment 1 "{esc(comment)}") (comment 2 "Not made or approved by ArmSoM or Banana Pi"))\n(lib_symbols\n'+'\n'.join(libs)+'\n)\n'+'\n'.join(items)+'\n'+sheetinst+'\n(embedded_fonts no))\n'
    os.makedirs(os.path.dirname(path),exist_ok=True); open(path,'w').write(t)
def sheet(x,y,w,h,name,file,uid,parentpath,page):
    return f'(sheet (at {x} {y}) (size {w} {h}) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (fields_autoplaced yes) (stroke (width 0.1524) (type solid)) (fill (color 0 0 0 0.0000)) (uuid "{uid}") (property "Sheetname" "{esc(name)}" (at {x} {y-.7:.2f} 0) {font(1.5,"left bottom")}) (property "Sheetfile" "{file}" (at {x} {y+h+.6:.2f} 0) {font(1.2,"left top")}) (instances (project "{PRJ}" (path "{parentpath}" (page "{page}")))))'
items=[]; pn=2
for i,(fn,title,spec) in enumerate(SHEETS):
    uid=U('sheet',fn); X=25+(i%5)*52; Y=45+(i//5)*50; items.append(sheet(X,Y,44,26,title,f'schematic/{fn}.kicad_sch',uid,'/'+rootu,pn)); pn+=1
    if isinstance(spec,list):
        sub=[]
        for j,(sf,st,pg) in enumerate(spec):
            su=U('sheet',fn,sf); sub.append(sheet(25+(j%4)*62,45+(j//4)*48,52,26,st,f'{sf}.kicad_sch',su,f'/{rootu}/{uid}',pn)); pn+=1
            l,o=body(pg,f'/{rootu}/{uid}/{su}',sf,st,paper(pg)); write(f'{OUT}/schematic/{sf}.kicad_sch',U('file',sf),paper(pg),st,f'Redrawn from the maker schematic V1.2 (2024-07-27), page {pg}',l,o)
        write(f'{OUT}/schematic/{fn}.kicad_sch',U('file',fn),'A4',title,'Sub-sheets of this function',[],sub)
    else:
        pg=spec if isinstance(spec,int) else spec[0]
        l,o=body(spec,f'/{rootu}/{uid}',fn,title,paper(pg)); write(f'{OUT}/schematic/{fn}.kicad_sch',U('file',fn),paper(pg),title,f'Redrawn from the maker schematic V1.2 (2024-07-27), page {pg}',l,o)
notes=['Electrical source: the schematic PDF that ArmSoM and Banana Pi publish (V1.2, 2024-07-27), checked against V1.1.','Every connection comes from that drawing. Nothing was added except the power flags and no-connect marks that the rule check needs.','Global labels join the sheets by name, as the off-page arrows do in the original.']
for i,t in enumerate(notes): items.append(f'(text "{esc(t)}" (exclude_from_sim no) (at 25 {150+i*6} 0) {font(2,"left")} (uuid "{U("note",i)}"))')
write(f'{OUT}/{PRJ}.kicad_sch',rootu,'A3','Banana Pi M1S / ArmSoM Sige1 reconstruction','Top sheet',[],items,'(sheet_instances (path "/" (page "1")))')
os.makedirs(f'{OUT}/symbols',exist_ok=True)
open(f'{OUT}/symbols/sige1.kicad_sym','w').write('(kicad_symbol_lib (version 20241209) (generator "kicad_symbol_editor") (generator_version "9.0")\n'+'\n'.join(symdef(n,'') for n in LIB)+')\n')
open(f'{OUT}/symbols/sige1_pwr.kicad_sym','w').write('(kicad_symbol_lib (version 20241209) (generator "kicad_symbol_editor") (generator_version "9.0")\n'+'\n'.join(pwrdef(n,'') for n in PWR)+'\n'+FLAG.replace('sige1_pwr:PWR_FLAG','PWR_FLAG')+')\n')
open(f'{OUT}/sym-lib-table','w').write('(sym_lib_table (version 7)\n(lib (name "sige1") (type "KiCad") (uri "${KIPRJMOD}/symbols/sige1.kicad_sym") (options "") (descr "Symbols of the Sige1 reconstruction"))\n(lib (name "sige1_pwr") (type "KiCad") (uri "${KIPRJMOD}/symbols/sige1_pwr.kicad_sym") (options "") (descr "Power symbols"))\n)\n')
open(f'{OUT}/fp-lib-table','w').write('(fp_lib_table (version 7)\n(lib (name "sige1") (type "KiCad") (uri "${KIPRJMOD}/footprints/sige1.pretty") (options "") (descr "Footprints from the maker placement drawing"))\n)\n')
print('symbols',len(LIB),'components',len(BASES),'flags',len(FLAGGED),len(need)); amb={k:v for k,v in LOCAL.items() if len({f for f,_,_ in v})>1}; print('local on several sheets',amb)
