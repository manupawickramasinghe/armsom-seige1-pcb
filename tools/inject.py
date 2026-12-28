# stack-up and reference photographs, written into the board file text
import re,sys,base64,uuid
f,refs=sys.argv[1:3]; s=open(f).read()
L=[('F.SilkS','Top Silk Screen',{'color':'White'}),('F.Paste','Top Solder Paste',{}),('F.Mask','Top Solder Mask',{'color':'Black','thickness':.01}),('F.Cu','copper',{'thickness':.035}),('dielectric 1','prepreg',{'thickness':.0994,'material':'FR4 3313 (assumed)','epsilon_r':4.1,'loss_tangent':.02}),('In1.Cu','copper',{'thickness':.0175}),('dielectric 2','core',{'thickness':.13,'material':'FR4 (assumed)','epsilon_r':4.3,'loss_tangent':.02}),('In2.Cu','copper',{'thickness':.0175}),('dielectric 3','prepreg',{'thickness':.9812,'material':'FR4 with filler core (assumed)','epsilon_r':4.4,'loss_tangent':.02}),('In3.Cu','copper',{'thickness':.0175}),('dielectric 4','core',{'thickness':.13,'material':'FR4 (assumed)','epsilon_r':4.3,'loss_tangent':.02}),('In4.Cu','copper',{'thickness':.0175}),('dielectric 5','prepreg',{'thickness':.0994,'material':'FR4 3313 (assumed)','epsilon_r':4.1,'loss_tangent':.02}),('B.Cu','copper',{'thickness':.035}),('B.Mask','Bottom Solder Mask',{'color':'Black','thickness':.01}),('B.Paste','Bottom Solder Paste',{}),('B.SilkS','Bottom Silk Screen',{'color':'White'})]
def fmt(k,v): return f'({k} "{v}")' if isinstance(v,str) else f'({k} {v})'
st='(stackup '+' '.join(f'(layer "{n}" (type "{t}") '+' '.join(fmt(k,v) for k,v in sorted(d.items(),key=lambda t:['color','thickness','material','epsilon_r','loss_tangent'].index(t[0])))+')' for n,t,d in L)+' (copper_finish "ENIG") (dielectric_constraints no))'
i=s.index('(setup'); 
if '(stackup' in s:   # replace
    a=s.index('(stackup'); dep=0
    for j in range(a,len(s)):
        dep+=(s[j]=='(')-(s[j]==')')
        if dep==0: break
    s=s[:a]+st+s[j+1:]
else: s=s[:i+6]+'\n\t\t'+st+s[i+6:]
print('total thickness',round(sum(d.get('thickness',0) for _,_,d in L),4))
if '(image' not in s:
    im=''
    for nm,l in(('top','RefPhoto.Top'),('bottom','RefPhoto.Bottom')):
        d=base64.b64encode(open(f'{refs}/ref_{nm}.jpg','rb').read()).decode(); w='\n'.join(f'"{d[i:i+76]}"' for i in range(0,len(d),76))
        # picture: 98 x 68 mm, 3 mm left of the board edge and 3 mm above it
        im+=f'(image (at {40-3+49} {40-3+34}) (layer "{"User.1" if nm=="top" else "User.2"}") (scale {98/(1176/300*25.4):.5f}) (data {w}) (uuid "{uuid.uuid5(uuid.NAMESPACE_URL,nm)}"))\n'
    k=s.rindex(')'); s=s[:k]+im+')\n'
open(f,'w').write(s)
