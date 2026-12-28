import json,csv,re,sys,collections
sys.path.insert(0,'/root/w/scripts'); from parts import *
P=sys.argv[1]; A=json.load(open('/root/w/attrs.json')); F=json.load(open('/root/w/fps.json')); B=json.load(open('/root/w/bodies.json')); N=json.load(open('/root/w/net12.json'))
SCH='https://drive.google.com/file/d/1O4mIkk_XXEOrJyXa48UEvno-jN1kXBYn/view'
D=lambda i:f'https://drive.google.com/file/d/{i}/view'
MAG='https://magazinmehatronika.com/?p=30995'
# value -> (manufacturer, part number, function, datasheet, confidence, note)
K={
'U1000':('Rockchip','RK3528A','Main SoC, quad Cortex-A53',D('1pqOkXjuDM3nVs9xEbXLct3KM5WO2uvTt'),'verified','Schematic, package marking on photos, and Linux board file agree'),
'U3000':('CXMT','CXDB4CBAM-MK','2 GB LPDDR4X memory, 32-bit','https://www.lcsc.com/product-detail/DDR-SDRAM_CXMT-CXDB4CBAM-MK-A_C20598565.html','probable','Part number read from one V1.1 board photo; the schematic only says LPDDR4_200P, so other boards may carry another brand'),
'U2000':('BIWIN','','8 GB eMMC storage, 153 balls','','probable','Brand read from photos; exact part number not legible'),
'U2200':('Texas Instruments','TPS630701RNMR','DC input to 5 V buck-boost','https://www.ti.com/lit/gpn/TPS63070','verified',''),
'U2201':('Silergy','SY8113B','DC input to 3.3 V step-down','https://datasheetspdf.com/pdf/948510/Silergy/SY8113B/1','verified',''),
'U2202':('','AMS1117-1.8','3.3 V to 1.8 V regulator','','probable','Many makers sell the AMS1117'),
'U2203':('','LK8563S','Real-time clock','','verified','The product page and the Linux board file name the compatible HYM8563; the schematic prints LK8563S'),
'U2300':('ETA Solutions','ETA3409','VDD_LOGIC step-down','https://www.lcsc.com/product-detail/DC-DC-Converters_etasolution-ETA3409S2F_C7465553.html','verified',''),
'U2301':('ETA Solutions','ETA3409','VDD_ARM step-down','https://www.lcsc.com/product-detail/DC-DC-Converters_etasolution-ETA3409S2F_C7465553.html','verified',''),
'U2302':('SG Micro','SGM2036S-ADJXN5G/TR','0.9 V regulator','https://sg-micro.com/rect/assets/2e97aaf3-79e5-4fe9-b9c0-251e2bfb9e9c/SGM2036-0.75.pdf','verified','Datasheet linked is for the SGM2036 family'),
'U2303':('','TMI3112H','VCC_DDR 1.1 V step-down','','verified','Maker not printed in the schematic'),
'U3002':('','TMI3112H','VCC0V6_DDR step-down','','verified','Maker not printed in the schematic'),
'U3003':('SG Micro','SGM2036S-1.8XN5G/TR','1.8 V memory regulator (option)','https://sg-micro.com/rect/assets/2e97aaf3-79e5-4fe9-b9c0-251e2bfb9e9c/SGM2036-0.75.pdf','verified','R3005 is marked DNP, R3013 feeds the rail instead'),
'U2100':('SG Micro','SGM2036-ADJYN5G/TR','microSD I/O voltage regulator','https://sg-micro.com/rect/assets/2e97aaf3-79e5-4fe9-b9c0-251e2bfb9e9c/SGM2036-0.75.pdf','verified',''),
'U2400':('Terminus','FE1.1s','USB 2.0 hub','https://www.ibselectronics.biz/datasheet/Misc/FE1.1s%20(B)%20Data%20Sheet%200.7.pdf','verified','Only pins 1, 7, 13 and 19 are numbered in the drawing; the rest follow the counter-clockwise order'),
'U2700':('Realtek','RTL8211F-CG','1 GbE PHY',D('12Iwt_8gCU9zQxj8mLVSpkTadCKAgm3Be'),'verified',''),
'U2800':('Realtek','RTL8125BG-CG','2.5 GbE controller, PCIe','https://www.lcsc.com/product-detail/C3013605.html','verified',''),
'U2801':('Silergy','SY8089AAAC','0.95 V step-down for the RTL8125','https://www.lcsc.com/product-detail/C78988.html','verified',''),
'U3005':('ITON','BW3752-50B1','Wi-Fi 6 and Bluetooth module',D('1jwm41a25qzgWsXsYkU_gZWZacd1IYWCa'),'probable','Schematic allows AP6275S or BW3752-50B1. A review board carries the BW3752-50B1. The Banana Pi page says RTL8852BS, which does not fit this schematic'),
'L2700':('CND-TEK (JXD)','QG2439S','1 GbE transformer','https://drive.google.com/drive/folders/1x2KOX1F4-DVyyV_9qfdH28PWIORcWH56','verified','Marking visible on photos'),
'L2800':('CND-TEK (JXD)','QG2439S','2.5 GbE transformer','https://drive.google.com/drive/folders/1x2KOX1F4-DVyyV_9qfdH28PWIORcWH56','verified','Marking visible on photos'),
'J2700':('Rui Chuan','RCHSP32-DW-GY-LB2','1 GbE RJ45 socket, sunk',DS,'verified',''),'J2800':('Rui Chuan','RCHSP32-DW-GY-LB2','2.5 GbE RJ45 socket, sunk',DS,'verified',''),
'J2900':('MUP','H20030-01','HDMI type A socket',DS,'probable','Schematic only says HDMI_TYPE_A. The MUP drawing in the maker folder matches the pads, and MUP is stamped on the shell in a photo'),
'J2500':('','TT2090329 type','USB 2.0 type A socket',DS,'probable','Drawing in the maker folder matches the holes'),'J2501':('','TT2090329 type','USB 2.0 type A socket',DS,'probable','Drawing in the maker folder matches the holes'),
'J2200':('','HYC107-USBC14-140','USB-C power input','','verified','Part name from the schematic. No drawing found; the USB-C drawing in the maker folder is a different 24-pin part'),
'J2502':('','HYC107-USBC14-140','USB-C data port (OTG)','','verified','Same as J2200'),
'J2100':('','TFP09-2-12B','microSD socket',DS,'verified','Body size taken from the MUP M6015-01 drawing, which has the same pads'),
'J2600':('MUP','R4154-01','Antenna socket Wi-Fi 0',DS,'probable','Schematic prints 818000500'),'J2601':('MUP','R4154-01','Antenna socket Wi-Fi 1',DS,'probable','Schematic prints 818000500'),'J2602':('MUP','R4154-01','Antenna socket Bluetooth',DS,'probable','Marked not fitted in the schematic, but fitted on the photographed board'),
'CON3100':('','PZ2.54-2x20-SMT','40-pin GPIO header',DS,'verified',''),
'CON3101':('','0801-03AB type','Headphone output, 3-pin 0.8 mm',DS,'probable',''),'CON3102':('','0801-03AB type','Fan, 3-pin 0.8 mm',DS,'probable',''),'CON2200':('','0801-02AB type','RTC battery, 2-pin 0.8 mm',DS,'probable',''),
'SW3100':('XUNPU','TS-1088-AR02016','Reset button',DS,'probable','Schematic prints TS_1088'),'SW3101':('XUNPU','TS-1088-AR02016','Maskrom button',DS,'probable','Schematic prints TS_1088'),
}
for r in('U2500','U2501','U2502'): K[r]=('SG Micro','SGM2576YN5G/TR',{'U2500':'USB port 1','U2501':'USB port 2','U2502':'USB-C'}[r]+' power switch','https://sg-micro.com/rect/assets/281ce0d1-eaf9-4b8e-97e0-dc17087ed2fe/SGM2576_SGM2576B.pdf','verified','Changed to this part in V1.2; older boards can differ')
FN={'R':'Resistor','C':'Capacitor','L':'Inductor','FB':'Ferrite bead','TVS':'ESD protection','D':'Diode','Q':'Transistor','Y':'Crystal','LED':'LED','H':'Mounting hole','T':'Test point'}
def pagefn(p): return {6:'SoC power',7:'SoC clock',8:'DDR',9:'eMMC and SD I/O',10:'USB and PCIe',11:'ADC and boot',12:'HDMI',13:'Audio and PHY',14:'SoC I/O',15:'LPDDR4X',16:'eMMC',17:'microSD',18:'Power input and RTC',19:'Core supplies',20:'USB hub',21:'USB ports',22:'Wireless',23:'1 GbE',24:'2.5 GbE',25:'HDMI',26:'GPIO, keys, LEDs, fan'}[p]
rows=[]; inv={}
key=lambda r:(re.match('[A-Z]+',r).group(0),int(re.search(r'\d+',r).group(0)))
for r in sorted(N['comp'],key=key):
    a=A[r]; pre=key(r)[0]; v=a['value'][0]; pl=F['place'][r]; b=B.get(pl['fp']); pg=min(q['page'] for q in N['comp'][r].values())
    dim=f"{b['L']} x {b['W']} x {b['H']} mm ({b['conf']}: {b['src']})" if b else {'H':'2.2 mm hole, 4.0 mm pad (maker footprint name)','T':'1.0 mm pad'}.get(pre,'')
    if b and r not in('U1000',): 
        L,W=sorted((b['L'],b['W']),reverse=True); dim=f"{L:g} x {W:g} x {b['H']:g} mm ({b['conf']}, {b['src']})"
    nf='no' if v in('NC','DNP') or r=='R3005' else 'yes'
    if r in K: m,pn,fn,ds,c,note=K[r]
    else:
        m='';ds='';note='';fn=f"{FN.get(pre,pre)}, {pagefn(pg)}"
        if pre in('R','C','L','FB'): pn=''; c='probable'; note='Value and package from the schematic; the maker and part number of this part are not published'
        elif pre in('H','T'): pn='';c='verified'
        else: pn=v; c='verified' if re.match(r'^(SGM|SY|ETA|TMI|ESD|MMBT|2SK|BAT|B58|TCS|S8050|XL|LK)',v) else 'probable'; note='Name printed in the schematic; maker not stated'
        if pre=='Y': pn='';note=f'Frequency from the schematic: {v}'; c='probable'
    val=v+''.join(f' {a[k][0]}' for k in('tol','volt','diel') if k in a and not(k=='tol' and r in('L1600','L2502')) ) if pre in('R','C','L','FB') else v
    if r=='R1608': val=val.replace('10%','5%')
    comp=f"{FN.get(pre,'')} {val}".strip() if pre in FN else v
    if nf=='no': note=('Not fitted according to the schematic. '+note).strip()
    rows.append([r,comp,m or 'not stated',pn or 'not stated',pl['fp'],dim,fn,ds,c,pl['side'],nf,f'{pl["x"]:.3f}',f'{pl["y"]:.3f}',pl['rot'],pg,note]); inv[r]=dict(mfr=m,pn=pn,fn=fn,ds=ds,conf=c)
json.dump(inv,open('/root/w/inv.json','w'))
with open(P+'/docs/component_inventory.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow('Reference,Component,Manufacturer,Part number,Package,Dimensions,Function,Datasheet URL,Confidence,Side,Fitted,X mm (maker frame),Y mm (maker frame),Rotation deg,Schematic page,Note'.split(',')); w.writerows(rows)
c=collections.Counter(r[8] for r in rows); print(len(rows),c,collections.Counter(r[10] for r in rows)); json.dump(dict(conf=c),open('/root/w/invstat.json','w'))
