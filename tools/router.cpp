// Negotiated-congestion grid router for the Sige1 reconstruction.
#include <bits/stdc++.h>
using namespace std; typedef uint32_t u32;
const double G=.05; int W,H; const int NL=4; // F, In2, In3, B
const double TW[2]={.1,.25}, VD[2]={.3,.45}; double C=.095, EDGE=.3;
struct Pad{string ref,num;int net,mask,th,ep;double cl;vector<pair<double,double>>p;double x0,y0,x1,y1,cx,cy;vector<u32>cells;};
vector<Pad>pads; vector<pair<double,double>>E; map<int,pair<char,string>>NN; int NC=0;
inline u32 id(int x,int y){return (u32)y*W+x;}
double segd(double px,double py,double ax,double ay,double bx,double by){double dx=bx-ax,dy=by-ay,l=dx*dx+dy*dy,t=l>0?((px-ax)*dx+(py-ay)*dy)/l:0;t=max(0.,min(1.,t));return hypot(px-ax-t*dx,py-ay-t*dy);}
bool inside(const vector<pair<double,double>>&p,double x,double y){bool c=false;for(size_t i=0,j=p.size()-1;i<p.size();j=i++)if((p[i].second>y)!=(p[j].second>y)&&x<(p[j].first-p[i].first)*(y-p[i].second)/(p[j].second-p[i].second)+p[i].first)c=!c;return c;}
double pd(const vector<pair<double,double>>&p,double x,double y){double d=1e9;for(size_t i=0,j=p.size()-1;i<p.size();j=i++)d=min(d,segd(x,y,p[j].first,p[j].second,p[i].first,p[i].second));return d;}
vector<int16_t> ST[2][NL], SV[2]; // static owner
vector<uint16_t> UT[2][NL], UV[2]; vector<float> HI[NL], HV;
struct Net{int id;char cls;vector<int>pins;int mate=0;double pri;
 vector<array<int,4>> segs; // layer,x,y, class ; path nodes separated
 struct Path{vector<array<int,3>>n;vector<char>c;}; vector<Path>paths; vector<array<int,3>>vias; // x,y,type
 vector<u32> mt[2][NL], mv[2]; bool ok=true; int bad=0; string bads;};
vector<Net> nets; vector<int> n2i;
struct Disc{vector<pair<int,int>>o;}; Disc mk(double r){Disc d;int k=(int)(r/G)+1;for(int y=-k;y<=k;y++)for(int x=-k;x<=k;x++)if(hypot(x,y)*G<r-1e-6)d.o.push_back({x,y});return d;}
Disc DTT[2][2],DTV[2][2],DVT[2][2],DVV[2][2];
void setst(vector<int16_t>&m,u32 c,int net){int16_t&v=m[c];if(v==0)v=net?net:-1;else if(v!=net)v=-1;}
vector<u32> mark; u32 mk_=0;
vector<float> gs; vector<uint8_t> par; vector<u32> ver; u32 cur=0; vector<u32> treeMark; vector<uint8_t> mate; // mate marks
double PRES=.5; int maxExp=0;
double LC[3][NL]={{1.0,1.05,1.9,1.0},{1.5,1.25,1.0,1.4},{1,1.3,1.3,1}}; double VCOST=14;
int ci(char c){return c=='S'?0:c=='P'?1:2;}
struct Q{float f;u32 s;bool operator<(const Q&o)const{return f>o.f;}};
void stamp(Net&n,int sg){for(int k=0;k<2;k++){for(int l=0;l<NL;l++)for(u32 c:n.mt[k][l])UT[k][l][c]+=sg;for(u32 c:n.mv[k])UV[k][c]+=sg;}}
void build(Net&n){for(int k=0;k<2;k++){for(int l=0;l<NL;l++)n.mt[k][l].clear();n.mv[k].clear();}
 auto add=[&](vector<u32>&v,const Disc&d,int x,int y){for(auto&o:d.o){int X=x+o.first,Y=y+o.second;if(X<0||Y<0||X>=W||Y>=H)continue;v.push_back(id(X,Y));}};
 for(auto&p:n.paths)for(size_t i=0;i<p.n.size();i++){int l=p.n[i][0],x=p.n[i][1],y=p.n[i][2],c=p.c[i];for(int k=0;k<2;k++){add(n.mt[k][l],DTT[c][k],x,y);add(n.mv[k],DTV[c][k],x,y);}}
 for(auto&v:n.vias)for(int k=0;k<2;k++){for(int l=0;l<NL;l++)add(n.mt[k][l],DVT[v[2]][k],v[0],v[1]);add(n.mv[k],DVV[v[2]][k],v[0],v[1]);}
 auto un=[](vector<u32>&v){sort(v.begin(),v.end());v.erase(unique(v.begin(),v.end()),v.end());};
 for(int k=0;k<2;k++){for(int l=0;l<NL;l++)un(n.mt[k][l]);un(n.mv[k]);}}
const int DX[8]={1,1,0,-1,-1,-1,0,1},DY[8]={0,1,1,1,0,-1,-1,-1};
vector<u32> isT; size_t AA;
struct Q2{float f;u32 s;int8_t fin;bool operator<(const Q2&o)const{return f>o.f;}};
bool routeNet(Net&n){
 n.paths.clear();n.vias.clear();n.ok=true;n.bad=0;n.bads="";const int me=n.id,cx=ci(n.cls);const size_t A=AA;const bool plane=n.cls=='G';
 vector<u32>mm;
 if(n.mate){Net&m=nets[n2i[n.mate]];for(auto&p:m.paths)for(auto&q:p.n)for(int d=0;d<8;d++)for(int r=(d&1)?3:4;r<=((d&1)?3:5);r++){int X=q[1]+DX[d]*r,Y=q[2]+DY[d]*r;if(X<0||Y<0||X>=W||Y>=H)continue;u32 s=q[0]*A+id(X,Y);if(!mate[s]){mate[s]=1;mm.push_back(s);}}}
 vector<u32> tree;const u32 tm=++mk_;
 auto addT=[&](u32 s){if(treeMark[s]!=tm){treeMark[s]=tm;tree.push_back(s);}};
 auto addPad=[&](int pi){Pad&p=pads[pi];for(int l=0;l<NL;l++)if(p.mask>>l&1)for(u32 c:p.cells)addT(l*A+c);};
 vector<int>&L=n.pins;vector<char>done(L.size(),0);size_t cnt=L.size();size_t gi=0;
 if(!plane){addPad(L[0]);done[0]=1;cnt--;}else for(size_t i=0;i<L.size();i++)if(pads[L[i]].th){done[i]=1;cnt--;}
 while(cnt){int t=-1;
  if(plane){while(done[gi])gi++;t=gi;}
  else{double bd=1e18;vector<pair<double,double>>tp;for(size_t i=0;i<tree.size();i+=max<size_t>(1,tree.size()/300)){u32 c=tree[i]%A;tp.push_back({c%W*G,c/W*G});}
   for(size_t i=0;i<L.size();i++)if(!done[i]){Pad&p=pads[L[i]];double d=1e18;for(auto&q:tp)d=min(d,hypot(q.first-p.cx,q.second-p.cy));if(d<bd){bd=d;t=i;}}}
  Pad&T=pads[L[t]];cur++;priority_queue<Q2>pq;const double tx0=T.x0/G,tx1=T.x1/G,ty0=T.y0/G,ty1=T.y1/G;const float hk=n.mate?.5f:1.f;const u32 tg=++mk_;
  auto h=[&](u32 c)->float{if(plane)return 0;double x=c%W,y=c/W;double dx=max(max(tx0-x,x-tx1),0.),dy=max(max(ty0-y,y-ty1),0.);return (float)(hk*(max(dx,dy)+.414*min(dx,dy)));};
  auto push=[&](u32 s,float g,uint8_t pr){if(ver[s]==cur&&gs[s]<=g+1e-4f)return;ver[s]=cur;gs[s]=g;par[s]=pr;pq.push({g+h(s%A),s,-1});};
  if(plane){for(int l=0;l<NL;l++)if(T.mask>>l&1)for(u32 c:T.cells)push(l*A+c,0,255);}
  else{for(u32 s:tree)push(s,0,255);for(int l=0;l<NL;l++)if(T.mask>>l&1)for(u32 c:T.cells)isT[l*A+c]=tg;}
  u32 end=UINT_MAX;int fin=-1;long ex=0;
  while(!pq.empty()){Q2 q=pq.top();pq.pop();u32 s=q.s;u32 c=s%A;int l=s/A;
   if(q.fin>=0){end=s;fin=q.fin;break;}
   float g=gs[s];if(q.f>g+h(c)+1e-2)continue;ex++;
   if(plane){if(treeMark[s]==tm&&par[s]!=255){end=s;break;}}else if(isT[s]==tg){end=s;break;}
   int x=c%W,y=c/W;const uint8_t ps=par[s];
   for(int d=0;d<8;d++){int X=x+DX[d],Y=y+DY[d];if(X<0||Y<0||X>=W||Y>=H)continue;u32 e=id(X,Y),z=l*A+e;double best=1e18;int bc=0;
     for(int k=(cx?1:0);k>=0;k--){int o=ST[k][l][e];if(o!=0&&o!=me)continue;double b=LC[cx][l]*(k==0&&cx?1.5:1);if(l==1&&(d==2||d==6))b*=1.12;if(l==2&&(d==0||d==4))b*=1.12;if(mate[z])b*=.5;b=b*(1+HI[l][e])+PRES*UT[k][l][e];if(b<best){best=b;bc=k;}}
     if(best>1e17)continue;double st=(d&1)?1.4142:1;double tp=0;if(ps<32&&(ps&7)!=d){int u=((ps&7)-d+8)%8;u=min(u,8-u);tp=u==1?.1:u==2?1:5;}
     push(z,g+best*st+tp,d|(bc<<3));}
   if(ps<32||ps==255){double best=1e18;int bv=0;for(int k=(cx?1:0);k>=0;k--){int o=SV[k][c];if(o!=0&&o!=me)continue;double b=VCOST*(cx?.7:1)*(k==0&&cx?1.3:1)*(1+HV[c])+PRES*4*UV[k][c];if(b<best){best=b;bv=k;}}
     if(best<1e17){if(plane)pq.push({(float)(g+best),s,(int8_t)bv});else for(int M=0;M<NL;M++)if(M!=l)push(M*A+c,g+best,240+l*2+bv);}}
  }
  maxExp=max<long>(maxExp,ex);
  if(end==UINT_MAX){n.ok=false;n.bad++;n.bads+=" "+T.ref+"."+T.num;done[t]=1;cnt--;if(!plane)addPad(L[t]);continue;}
  Net::Path P;u32 s=end;auto closeP=[&]{if(P.n.size()>1){P.c.back()=P.c[P.c.size()-2];n.paths.push_back(P);}P.n.clear();P.c.clear();};
  if(fin>=0){u32 c=s%A;n.vias.push_back({(int)(c%W),(int)(c/W),fin});for(int l=0;l<NL;l++)addT(l*A+c);}
  while(true){u32 c=s%A;int l=s/A;uint8_t p=par[s];addT(s);P.n.push_back({l,(int)(c%W),(int)(c/W)});
   if(p==255){P.c.push_back(0);closeP();break;}
   if(p>=240){P.c.push_back(0);closeP();n.vias.push_back({(int)(c%W),(int)(c/W),(p-240)&1});for(int q=0;q<NL;q++)addT(q*A+c);s=((p-240)>>1)*A+c;continue;}
   P.c.push_back((p>>3)&1);int d=p&7;s=l*A+id(c%W-DX[d],c/W-DY[d]);}
  addPad(L[t]);done[t]=1;cnt--;}
 for(u32 q:mm)mate[q]=0;return n.ok;}
string SF="/root/w/rt_state.txt",SO=SF;double HINC=.35,PCAP=60;
int main(int argc,char**argv){if(argc>4)SF=argv[4];if(argc>5)SO=argv[5];if(argc>6)HINC=atof(argv[6]);if(argc>7)PCAP=atof(argv[7]);if(argc>8)VCOST=atof(argv[8]);int iters=argc>1?atoi(argv[1]):20;double tl=argc>2?atof(argv[2]):50;auto t0=chrono::steady_clock::now();auto el=[&]{return chrono::duration<double>(chrono::steady_clock::now()-t0).count();};
 ifstream f("/root/w/rt_in.txt");string line;double mx=0,my=0;map<string,int>byname;
 while(getline(f,line)){istringstream s(line);char k;s>>k;if(k=='E'){int n;s>>n;for(int i=0;i<n;i++){double x,y;s>>x>>y;E.push_back({x,y});mx=max(mx,x);my=max(my,y);}}
  else if(k=='P'){Pad p;int n;s>>p.ref>>p.num>>p.net>>p.mask>>p.th>>p.ep>>p.cl>>n;p.x0=p.y0=1e9;p.x1=p.y1=-1e9;for(int i=0;i<n;i++){double x,y;s>>x>>y;p.p.push_back({x,y});p.x0=min(p.x0,x);p.x1=max(p.x1,x);p.y0=min(p.y0,y);p.y1=max(p.y1,y);}p.cx=(p.x0+p.x1)/2;p.cy=(p.y0+p.y1)/2;pads.push_back(p);}
  else if(k=='N'){int i;char c;string nm;s>>i>>c>>nm;NN[i]={c,nm};byname[nm]=i;}}
 W=(int)(mx/G)+2;H=(int)(my/G)+2;AA=(size_t)W*H;size_t A=AA;
 for(int k=0;k<2;k++){for(int l=0;l<NL;l++){ST[k][l].assign(A,0);UT[k][l].assign(A,0);}SV[k].assign(A,0);UV[k].assign(A,0);}for(int l=0;l<NL;l++)HI[l].assign(A,0);HV.assign(A,0);
 gs.assign(A*NL,0);par.assign(A*NL,0);ver.assign(A*NL,0);treeMark.assign(A*NL,0);mate.assign(A*NL,0);isT.assign(A*NL,0);
 for(int a=0;a<2;a++)for(int b=0;b<2;b++){DTT[a][b]=mk(TW[a]/2+TW[b]/2+C);DTV[a][b]=mk(TW[a]/2+VD[b]/2+C);DVT[a][b]=mk(VD[a]/2+TW[b]/2+C);DVV[a][b]=mk(VD[a]/2+VD[b]/2+C);}
 // edge
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){double X=x*G,Y=y*G;bool near=X<1.5||Y<11||X>mx-1.5||Y>my-1.5;double d=1e9;bool in=true;if(near){d=pd(E,X,Y);in=inside(E,X,Y);}u32 c=id(x,y);for(int k=0;k<2;k++){if(!in||d<EDGE+TW[k]/2)for(int l=0;l<NL;l++)ST[k][l][c]=-1;if(!in||d<EDGE+VD[k]/2)SV[k][c]=-1;}}
 for(auto&p:pads){double R=max(p.cl,C)+.25;int a=max(0,(int)((p.x0-R)/G)),b=min(W-1,(int)((p.x1+R)/G)+1),c=max(0,(int)((p.y0-R)/G)),d=min(H-1,(int)((p.y1+R)/G)+1);double cl=max(C,p.cl);
  bool viaOK=p.ep||p.th;
  for(int y=c;y<=d;y++)for(int x=a;x<=b;x++){double X=x*G,Y=y*G;bool in=inside(p.p,X,Y);double q=in?0:pd(p.p,X,Y);u32 i=id(x,y);if(in)p.cells.push_back(i);
   for(int k=0;k<2;k++){if(q<((k==0&&p.ref=="U2000")?.120:cl+TW[k]/2)-1e-9)for(int l=0;l<NL;l++)if(p.mask>>l&1)setst(ST[k][l],i,p.net);
    if(q<cl+VD[k]/2-1e-9)setst(SV[k],i,p.net);if(!viaOK&&q<VD[k]/2+.02)SV[k][i]=-1;}}
  if(p.th){ // no second hole on top of a plated hole
   for(u32 i:p.cells)for(int k=0;k<2;k++)SV[k][i]=-1;}
  if(p.cells.empty()){int x=lround(p.cx/G),y=lround(p.cy/G);p.cells.push_back(id(x,y));}}
 map<int,int>ix;for(size_t i=0;i<pads.size();i++){int n=pads[i].net;if(!n)continue;if(!ix.count(n)){ix[n]=nets.size();Net m;m.id=n;m.cls=NN[n].first;nets.push_back(m);}nets[ix[n]].pins.push_back(i);}
 n2i.assign(5000,-1);for(auto&q:ix)n2i[q.first]=q.second;
 ifstream mf("/root/w/pairs.txt");string a_,b_;int np=0;while(mf>>a_>>b_)if(byname.count(a_)&&byname.count(b_)){int i=byname[a_],j=byname[b_];nets[n2i[i]].mate=j;nets[n2i[j]].mate=i;np++;}
 for(auto&n:nets){double x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;for(int p:n.pins){x0=min(x0,pads[p].cx);x1=max(x1,pads[p].cx);y0=min(y0,pads[p].cy);y1=max(y1,pads[p].cy);}n.pri=(x1-x0)+(y1-y0);if(n.cls=='G')n.pri=-1;else if(n.cls=='P')n.pri+=200;if(n.mate)n.pri=min(n.pri,1.*hypot(x1-x0,y1-y0));}
 vector<int>ord;const bool ONLY=getenv("ONLYDDR"),FRZ=getenv("FREEZE");const char*FP=getenv("FREEZE");string fpat=FP&&string(FP).size()>1?FP:"LPDDR4_";auto isD=[&](Net&n){return NN[n.id].second.find(fpat)!=string::npos;};for(size_t i=0;i<nets.size();i++)if((nets[i].pins.size()>1||nets[i].cls=='G')&&(!ONLY||nets[i].cls!='S'||isD(nets[i])))ord.push_back(i);
 auto key=[&](int i){Net&n=nets[i];double p=n.pri;if(ONLY&&isD(n))p=-50+p*.01;if(n.mate)p=max(p,nets[n2i[n.mate]].pri);return make_tuple(p,n.mate?min(n.id,n.mate):n.id,n.id);};
 sort(ord.begin(),ord.end(),[&](int a,int b){return key(a)<key(b);});
 printf("grid %dx%d nets %zu pairs %d setup %.1fs\n",W,H,ord.size(),np,el());fflush(stdout);
 auto load=[&](){ifstream s(SF);if(!s)return false;string k;Net*n=0;while(s>>k){if(k=="n"){int i;s>>i;n=&nets[n2i[i]];n->paths.clear();n->vias.clear();}else if(k=="p"){int m;s>>m;Net::Path P;for(int i=0;i<m;i++){int a,b,c,d;s>>a>>b>>c>>d;P.n.push_back({a,b,c});P.c.push_back(d);}n->paths.push_back(P);}else if(k=="v"){int a,b,c;s>>a>>b>>c;n->vias.push_back({a,b,c});}else if(k=="b"){s>>n->bad;n->ok=n->bad==0;}else if(k=="PRES")s>>PRES;
   else if(k=="H"){int l;size_t i;float v;s>>l>>i>>v;(l<NL?HI[l]:HV)[i]=v;}}return true;};
 bool warm=argc>3&&string(argv[3])=="warm"&&load();if(getenv("PRES0"))PRES=atof(getenv("PRES0"));if(warm)for(auto&n:nets){build(n);stamp(n,1);}
 auto conf=[&](Net&n){int c=0;for(auto&p:n.paths)for(size_t i=0;i<p.n.size();i++)if(UT[(int)p.c[i]][p.n[i][0]][id(p.n[i][1],p.n[i][2])]>1)c++;for(auto&v:n.vias)if(UV[v[2]][id(v[0],v[1])]>1)c+=3;return c;};
 auto save=[&]{ ofstream o(SO+".tmp");for(auto&n:nets){o<<"n "<<n.id<<"\n";for(auto&p:n.paths){o<<"p "<<p.n.size();for(size_t i=0;i<p.n.size();i++)o<<" "<<p.n[i][0]<<" "<<p.n[i][1]<<" "<<p.n[i][2]<<" "<<(int)p.c[i];o<<"\n";}for(auto&v:n.vias)o<<"v "<<v[0]<<" "<<v[1]<<" "<<v[2]<<"\n";if(n.bad)o<<"b "<<n.bad<<"\n";}
 o<<"PRES "<<PRES<<"\n";for(int l=0;l<=NL;l++){auto&V=l<NL?HI[l]:HV;for(size_t i=0;i<A;i++)if(V[i]>0)o<<"H "<<l<<" "<<i<<" "<<V[i]<<"\n";}o.close();rename((SO+".tmp").c_str(),SO.c_str());};
 // ---- refine and length-tune a finished, conflict-free layout ----
 if(argc>9&&string(argv[9])=="refine"){for(auto&h:HI)fill(h.begin(),h.end(),0);fill(HV.begin(),HV.end(),0);PRES=2000;
  auto nl=[&](Net&n){double s=0;for(auto&p:n.paths)for(size_t i=1;i<p.n.size();i++)s+=hypot(p.n[i][1]-p.n[i-1][1],p.n[i][2]-p.n[i-1][2])*G;return s;};
  auto ddr=[&](Net&n){return NN[n.id].second.rfind("LPDDR4_",0)==0;};
  vector<int>o2;for(int i:ord)if(ddr(nets[i]))o2.push_back(i);for(int i:ord)if(!ddr(nets[i])&&nets[i].mate)o2.push_back(i);for(int i:ord)if(!ddr(nets[i])&&!nets[i].mate&&nets[i].cls=='S')o2.push_back(i);
  for(int ps=0;ps<atoi(argv[10])&&el()<tl;ps++){double a=0,b=0;int v0=0,v1=0,rej=0;for(int i:o2){if(el()>tl)break;Net&n=nets[i];Net old=n;double l0=nl(n);stamp(n,-1);routeNet(n);build(n);stamp(n,1);double l1=nl(n);double c0=l0/G+old.vias.size()*VCOST,c1=l1/G+n.vias.size()*VCOST;if(!n.ok||conf(n)||c1>c0+4){stamp(n,-1);n=old;stamp(n,1);rej++;l1=l0;}a+=l0;b+=l1;v0+=old.vias.size();v1+=n.vias.size();}
   printf("refine %d len %.1f -> %.1f vias %d -> %d rejected %d t %.1f\n",ps,a,b,v0,v1,rej,el());fflush(stdout);}
  // groups: file lines "tolerance_mm net net net ..." ; every net is brought up to the longest one (or to the value after '=')
  auto tune=[&](Net&n,double T,double tol){int guard=0;while(guard++<200){double need=(T-nl(n))/G;if(need<max(1.0,tol/G))break;
     // best bump over all straight runs
     double bestAdd=0;int bp=-1,bi=0,bw=0,bh=0,bs=0;stamp(n,-1);
     for(size_t pi=0;pi<n.paths.size();pi++){auto&P=n.paths[pi];int m=P.n.size();
      set<array<int,3>> own;for(auto&p2:n.paths)for(auto&q2:p2.n)own.insert(q2);
      for(int a0=1;a0+6<m-1;a0++){int dx=P.n[a0+1][1]-P.n[a0][1],dy=P.n[a0+1][2]-P.n[a0][2];bool dg=dx&&dy;int run=0;while(a0+run+1<m&&P.n[a0+run+1][1]-P.n[a0+run][1]==dx&&P.n[a0+run+1][2]-P.n[a0+run][2]==dy)run++;
       int w=dg?5:6;if(run<w)continue;double sc=dg?1.41421:1;
       for(int sd=-1;sd<=1;sd+=2){int bx=-dy*sd,by=dx*sd;int l=P.n[a0][0];
        auto fr=[&](int u,int v){int x=P.n[a0][1]+dx*u+bx*v,y=P.n[a0][2]+dy*u+by*v;if(x<1||y<1||x>=W-1||y>=H-1)return false;u32 e=id(x,y);int o=ST[0][l][e];if(o!=0)return false;if(UT[0][l][e])return false;return true;};
        auto ok2=[&](int u,int v){if(!fr(u,v))return false;if(dg){int x=P.n[a0][1]+dx*u+bx*v,y=P.n[a0][2]+dy*u+by*v;for(int d=0;d<8;d+=2){u32 e=id(x+DX[d],y+DY[d]);int o=ST[0][l][e];if((o!=0&&o!=n.id)||UT[0][l][e])return false;}}
          if(v>=2){int x=P.n[a0][1]+dx*u+bx*v,y=P.n[a0][2]+dy*u+by*v;for(int Y=-4;Y<=4;Y++)for(int X=-4;X<=4;X++)if(X*X+Y*Y<=16){auto it=own.find({l,x+X,y+Y});if(it!=own.end()){double uu=((x+X-P.n[a0][1])*dx+(y+Y-P.n[a0][2])*dy)/double(dx*dx+dy*dy),vv=((x+X-P.n[a0][1])*bx+(y+Y-P.n[a0][2])*by)/double(dx*dx+dy*dy);if(!(fabs(vv)<.01&&uu>=-1&&uu<=w+1))return false;}}}return true;};
        int h=0;while(h<60){int v=h+1;bool g1=ok2(1,v)&&ok2(w-1,v);for(int u=2;u<=w-2&&g1;u++)g1=ok2(u,v);if(!g1)break;h++;double add=(2*h-2+4*1.41421-4)*sc-(0);if(h>=2){if(add>need+ .5)break;if(add>bestAdd){bestAdd=add;bp=pi;bi=a0;bw=w;bh=h;bs=sd;}}}
       }}}
     if(bp<0){stamp(n,1);break;}
     auto&P=n.paths[bp];int dx=P.n[bi+1][1]-P.n[bi][1],dy=P.n[bi+1][2]-P.n[bi][2],bx=-dy*bs,by=dx*bs,l=P.n[bi][0],x0=P.n[bi][1],y0=P.n[bi][2];
     vector<pair<int,int>>vt={{0,0},{1,1},{1,bh-1},{2,bh},{bw-2,bh},{bw-1,bh-1},{bw-1,1},{bw,0}};vector<array<int,3>>nn;
     for(size_t k=0;k+1<vt.size();k++){int xa=x0+dx*vt[k].first+bx*vt[k].second,ya=y0+dy*vt[k].first+by*vt[k].second,xb=x0+dx*vt[k+1].first+bx*vt[k+1].second,yb=y0+dy*vt[k+1].first+by*vt[k+1].second;int st=max(abs(xb-xa),abs(yb-ya));for(int q2=0;q2<st;q2++)nn.push_back({l,xa+(xb-xa)*q2/st,ya+(yb-ya)*q2/st});}
     P.n.erase(P.n.begin()+bi,P.n.begin()+bi+bw);P.c.erase(P.c.begin()+bi,P.c.begin()+bi+bw);P.n.insert(P.n.begin()+bi,nn.begin(),nn.end());P.c.insert(P.c.begin()+bi,nn.size(),0);
     build(n);stamp(n,1);}};
  const bool TF=getenv("TUNEFREE");if(TF)for(int i:ord)if(!ddr(nets[i]))stamp(nets[i],-1);ifstream gf(getenv("GRP")?getenv("GRP"):"/root/w/groups.txt");string gl;while(getline(gf,gl)){istringstream s(gl);string nm,q;double tol,cap;s>>nm>>tol>>cap;vector<int>g;while(s>>q)if(byname.count(q))g.push_back(n2i[byname[q]]);double T=0;for(int i:g)T=max(T,nl(nets[i]));T=min(T,cap);
   for(int i:g)tune(nets[i],T,tol);
   if(getenv("RND")&&(nm.rfind("pair",0)!=0||tol<.09)){double te=el()+tl/10;static mt19937 rg(getenv("SEED")?atoi(getenv("SEED")):1);
    while(el()<te){int w=-1;double wd=tol;vector<int>f;for(int i:g)if(fabs(T-nl(nets[i]))>max(tol,.3))f.push_back(i);if(f.empty())break;Net&n=nets[f[rg()%f.size()]];Net old=n;double l0=nl(n);
     // random detours: noisy cost map, 1 mm tiles
     vector<float>nz((W/20+1)*(H/20+1)*NL);for(auto&v:nz)v=(rg()%100)/100.f*(rg()%6);int x0=W,x1=0,y0=H,y1=0;for(int p:n.pins){x0=min(x0,(int)(pads[p].cx/G));x1=max(x1,(int)(pads[p].cx/G));y0=min(y0,(int)(pads[p].cy/G));y1=max(y1,(int)(pads[p].cy/G));}x0=max(0,x0-120);x1=min(W-1,x1+120);y0=max(0,y0-120);y1=min(H-1,y1+120);
     auto noise=[&](bool on){for(int l=0;l<NL;l++)for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++)HI[l][id(x,y)]=on?nz[(l*(H/20+1)+y/20)*(W/20+1)+x/20]:0;};
     noise(true);stamp(n,-1);routeNet(n);build(n);stamp(n,1);noise(false);double l1=nl(n);bool good=n.ok&&conf(n)==0;if(good){tune(n,T,tol);l1=nl(n);good=conf(n)==0&&fabs(l1-T)<fabs(l0-T)-.05;}
     if(!good){stamp(n,-1);n=old;stamp(n,1);}}}
   double lo=1e9,hi=0;int cf=0;for(int i:g){lo=min(lo,nl(nets[i]));hi=max(hi,nl(nets[i]));cf+=conf(nets[i]);}printf("%-14s target %.2f lengths %.2f..%.2f conflicts %d\n",nm.c_str(),T,lo,hi,cf);}
  if(TF)for(int i:ord)if(!ddr(nets[i]))stamp(nets[i],1);int cn=0;for(int i:ord)if(conf(nets[i]))cn++;printf("conflict nets %d\n",cn);save();return 0;}
 bool first=!warm;
 for(int it=0;it<iters&&el()<tl;it++){int rr=0;maxExp=0;bool stop=false;
  for(int i:ord){Net&n=nets[i];if(!first&&n.ok&&conf(n)==0&&!(n.paths.empty()&&n.vias.empty()&&n.pins.size()>1)){continue;}if(FRZ&&isD(n))continue;
   if(el()>tl*1.6){stop=true;break;}
   stamp(n,-1);routeNet(n);build(n);stamp(n,1);rr++;}
  int cn=0,cells=0,bad=0;double len=0;int nv=0;for(int i:ord){Net&n=nets[i];int c=conf(n);if(c){cn++;cells+=c;for(auto&p:n.paths)for(size_t j=0;j<p.n.size();j++){u32 e=id(p.n[j][1],p.n[j][2]);if(UT[(int)p.c[j]][p.n[j][0]][e]>1)HI[p.n[j][0]][e]+=HINC;}for(auto&v:n.vias){u32 e=id(v[0],v[1]);if(UV[v[2]][e]>1)HV[e]+=HINC;}}bad+=n.bad;nv+=n.vias.size();for(auto&p:n.paths)len+=p.n.size()*G;}
  printf("it %d rerouted %d conflict nets %d cells %d unreachable %d vias %d len %.0f pres %.2f t %.1f maxexp %d\n",it,rr,cn,cells,bad,nv,len,PRES,el(),maxExp);fflush(stdout);
  first=false;PRES=min(PRES*1.35,PCAP);if(it%3==2)save();if(cn==0&&bad==0)break;if(stop)break;}
 save();
 ofstream r(SO+".bad");for(int i:ord){Net&n=nets[i];int c=conf(n);if(c||n.bad)r<<NN[n.id].second<<" conflict "<<c<<" unreachable "<<n.bad<<" pins "<<n.pins.size()<<n.bads<<"\n";}
 printf("saved %.1fs\n",el());}
