"""Body sizes per footprint. L is along the footprint x axis unless noted. h = height above the board.
src: where the size comes from. conf: verified (maker or part drawing), probable (package name or standard), unknown."""
MF='maker footprint name'; ST='standard package size (nominal)'
BODY={
'C0201':(.6,.3,.3,ST,'probable'),'C0402':(1.0,.5,.5,ST,'probable'),'C0402_BGA':(1.0,.5,.5,ST,'probable'),'C0603':(1.6,.8,.8,ST,'probable'),'C0805':(2.0,1.25,1.25,ST,'probable'),'C1206':(3.2,1.6,1.6,ST,'probable'),
'R0201':(.6,.3,.23,ST,'probable'),'R0402':(1.0,.5,.35,ST,'probable'),'R0603':(1.6,.8,.45,ST,'probable'),'R0805':(2.0,1.25,.5,ST,'probable'),'L0603':(1.6,.8,.8,ST,'probable'),
'SOT_323':(1.25,2.0,.95,ST,'probable'),'SOT_23':(1.3,2.9,1.1,ST,'probable'),'SOT_23_5':(1.6,2.9,1.15,ST,'probable'),'SOT_23_6':(1.6,2.9,1.15,ST,'probable'),'SOT-223':(3.5,6.5,1.6,ST,'probable'),
'SOD_323':(1.7,1.25,.95,ST,'probable'),'ESD0402':(1.0,.6,.5,ST,'probable'),'SON10_2R50X1R00X0R50':(1.0,2.5,.5,MF,'verified'),'TSSOP8_3R10X3R10X1R10':(3.1,3.1,1.1,MF,'verified'),
'IND_404012':(4.0,4.0,1.2,MF,'verified'),'IND_252012':(2.5,2.0,1.2,MF,'verified'),'IND_252010':(2.5,2.0,1.0,MF,'verified'),'IND_201610':(2.0,1.6,1.0,MF,'verified'),'CM_IND_131006':(1.0,1.3,.6,MF,'probable'),
'CRY4_3R20X2R50X0R80':(3.2,2.5,.8,MF,'verified'),'CRY2_3R20x1R50x0R90':(3.2,1.5,.9,MF,'verified'),'LED_1D7X1D2X0D6':(1.7,1.2,.6,MF,'probable'),
'BGA401_13R50X13R30X1R25':(13.5,13.3,1.25,MF+' and RK3528 datasheet','verified'),'BGA153_13RX11R5X0R9_2L':(13.0,11.5,.9,MF,'verified'),'BGA200_15R0X10R0X0R9_2L':(15.0,10.0,.9,MF,'verified'),
'VQFN15_RNM_2R50X3R00':(2.5,3.0,1.0,'TPS63070 package family (RNM)','probable'),'WQFN-24':(4.0,4.0,.75,'pad pattern, 4 x 4 mm body','probable'),'QFN40_5R00X5R00X0R90_T':(5.0,5.0,.9,MF+' and RTL8211F datasheet','verified'),
'QFN48_6R00X6R00X0R85':(6.0,6.0,.85,'pad pattern, RTL8125BG QFN-48','probable'),'MODULE_LGA50_15R0X13R0':(15.0,13.0,2.4,'BW3752-50B1 datasheet','verified'),
'xfmr-smd_30f-81anl':(7.1,15.1,4.5,'QG2439S datasheet','verified'),'TS_1088':(2.9,4.0,2.0,'TS-1088-AR020 datasheet','verified'),'ANT_RF4_2D0X2D0X0D6':(2.0,2.0,.6,MF+' and R4154-01 drawing','verified'),
'TP_1.0':None,'HOLE_2R20_4R00':None}
# connectors: rectangle on the board (x0,y0,x1,y1) for the first reference, in the maker drawing frame
CONN={
'USB20A4_USB_AF_01_001':('J2500',(2.15,111.84,15.25,125.89),7.0,'TT2090329 drawing','verified'),
'hdmia19_hdmi_01a':('J2900',(37.66,113.89,52.66,126.04),6.2,'MUP H20030-01 drawing','verified'),
'RJ45_RCHSP32_DW':('J2700',(55.91,110.89,72.11,126.09),6.9,'RCH-SP-32 drawing (11.1 mm tall, 4.2 mm below the board top)','verified'),
'HYC107-USBC14-140':('J2200',(8.03,61.0,16.97,68.3),3.2,'photo measurement and common 16-pin receptacle size','probable'),
'TFP09_MicroSD_PushPush':('J2100',(-39.215,62.66,-25.215,77.86),1.85,'MUP M6015-01 drawing, same pad pattern','probable'),
'SMT_40_2_54MM':('CON3100',(32.6,64.26,83.4,69.34),8.6,'PZ2.54-2x20 drawing','verified'),
'WF_0R8_3PLB':('CON3101',(1.3,85.0,3.3,89.6),2.85,'0801-03AB drawing','verified'),'WF_0R8_3PLB_v2':('CON3102',(1.3,78.9,3.3,83.5),2.85,'0801-03AB drawing','verified'),
'WF_0R8_2PLB':('CON2200',(1.2,73.6,3.2,77.4),2.85,'0801-02AB drawing','verified')}
DS='https://drive.google.com/drive/folders/1x2KOX1F4-DVyyV_9qfdH28PWIORcWH56'  # maker file folder
