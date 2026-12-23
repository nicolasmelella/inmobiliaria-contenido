// Trazador de rayos de la apertura. Uso: render camaras.txt W H spp salida_dir
#include <embree4/rtcore.h>
#include <vector>
#include <cstdio>
#include <cmath>
#include <thread>
#include <atomic>
#include <algorithm>
#include <string>
#include <cstring>
using namespace std;
struct V3{float x,y,z;};
static V3 operator+(V3 a,V3 b){return{a.x+b.x,a.y+b.y,a.z+b.z};} static V3 operator-(V3 a,V3 b){return{a.x-b.x,a.y-b.y,a.z-b.z};}
static V3 operator*(V3 a,float s){return{a.x*s,a.y*s,a.z*s};} static V3 operator*(V3 a,V3 b){return{a.x*b.x,a.y*b.y,a.z*b.z};}
static float dot(V3 a,V3 b){return a.x*b.x+a.y*b.y+a.z*b.z;} static V3 cross(V3 a,V3 b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
static V3 norm(V3 a){return a*(1/sqrtf(dot(a,a)+1e-20f));} static V3 mix(V3 a,V3 b,float t){return a*(1-t)+b*t;}
static float cl(float x){return x<0?0:x>1?1:x;} static float sm(float a,float b,float x){x=cl((x-a)/(b-a));return x*x*(3-2*x);}
struct Rng{uint32_t s;float f(){s^=s<<13;s^=s>>17;s^=s<<5;return(s>>8)*(1.f/16777216.f);}};
static uint32_t h32(uint32_t x){x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;x^=x>>16;return x?x:1;}
struct Tex{vector<uint8_t>d;int n;float half;}; static float LUT[256];
static void load(Tex&t,const char*f,int n,float half){t.n=n;t.half=half;t.d.resize((size_t)n*n*3);FILE*p=fopen(f,"rb");if(!p||fread(t.d.data(),1,t.d.size(),p)!=t.d.size())exit(2);fclose(p);}
static V3 px(const Tex&t,int i,int j){i=min(max(i,0),t.n-1);j=min(max(j,0),t.n-1);const uint8_t*p=&t.d[((size_t)i*t.n+j)*3];return{LUT[p[0]],LUT[p[1]],LUT[p[2]]};}
static V3 smp(const Tex&t,float x,float y){float u=(x+t.half)/(2*t.half)*t.n-.5f,v=(t.half-y)/(2*t.half)*t.n-.5f;int j=floorf(u),i=floorf(v);float a=u-j,b=v-i;return mix(mix(px(t,i,j),px(t,i,j+1),a),mix(px(t,i+1,j),px(t,i+1,j+1),a),b);}
static float vn(float x,float y){int i=floorf(x),j=floorf(y);float a=x-i,b=y-j;a=a*a*(3-2*a);b=b*b*(3-2*b);auto h=[](int i,int j){return(h32(i*73856093u^j*19349663u)&65535)/65535.f;};return(h(i,j)*(1-a)+h(i+1,j)*a)*(1-b)+(h(i,j+1)*(1-a)+h(i+1,j+1)*a)*b;}
static float fbm(float x,float y){float s=0,a=.5;for(int i=0;i<6;i++){s+=a*vn(x,y);x=x*2.03f+17.1f;y=y*2.03f-9.7f;a*=.5f;}return s;}
int NV,NT,NB,NR,B0;vector<float>V,B,BC,TR;vector<int>vb,T,MT;Tex sat,g1,g2;float C=cosf(34.571410f*M_PI/180);
RTCScene S;V3 SUN,SUNC{3.5f,2.75f,1.95f};
static V3 sky(V3 d){float t=cl(d.z);V3 c=mix({.95f,.93f,.92f},{.30f,.48f,.86f},powf(t,.5f));float s=max(0.f,dot(d,SUN));return c+V3{1.f,.7f,.4f}*(.35f*powf(s,8));}
static bool bc_blanco(int b);struct Hit{bool ok;float t;V3 p,n,a;bool sat,hoja;float esp;V3 tin;};
static bool bc_blanco(int b){return BC[b*6+3]>.735f&&BC[b*6+3]<.745f&&BC[b*6+4]>.735f;}
static float G; static float crece(float r){return sm(0,1,(G*1.7f-r/2900*.7f));}
static Hit trace(V3 o,V3 d){Hit h;RTCRayHit r;r.ray={o.x,o.y,o.z,.02f,d.x,d.y,d.z,0,1e9f,0xffffffffu,0,0};r.hit.geomID=RTC_INVALID_GEOMETRY_ID;r.hit.instID[0]=RTC_INVALID_GEOMETRY_ID;rtcIntersect1(S,&r);h.sat=false;h.hoja=false;h.esp=0;
 float tg=d.z<-1e-6f?-o.z/d.z:1e9f; if(tg<.02f)tg=1e9f;
 if(r.hit.geomID!=RTC_INVALID_GEOMETRY_ID&&r.ray.tfar<tg){h.ok=true;h.t=r.ray.tfar;h.p=o+d*h.t;V3 n=norm({r.hit.Ng_x,r.hit.Ng_y,r.hit.Ng_z});
  if(r.hit.instID[0]!=RTC_INVALID_GEOMETRY_ID){int i=r.hit.instID[0]-1;const float*t=&TR[i*5];h.hoja=true;uint32_t q=h32(i+99);float k=(q&255)/255.f,k2=((q>>8)&255)/255.f;h.a=t[4]>.5f?V3{.30f,.20f,.52f}*(.8f+.4f*k):mix({.085f,.145f,.035f},{.19f,.235f,.065f},k)*(.8f+.5f*k2);float w=vn(h.p.x*2.3f+h.p.z,h.p.y*2.3f+h.p.z*1.3f);h.a=h.a*(.7f+.6f*w);}
  else{int k=r.hit.primID;int b=T[k*5+3];bool rf=T[k*5+4];const float*c=&BC[b*6+(rf?0:3)];h.a={c[0],c[1],c[2]};
   if(rf){float w=vn(h.p.x*.5f+b,h.p.y*.5f);h.a=h.a*(.82f+.36f*w);} else {float w=fbm(h.p.x*.15f+h.p.y*.15f,h.p.z*.1f);h.a=h.a*(.86f+.28f*w);float hb=B[b*3+2];float zf=fmodf(h.p.z,2.8f);float pi=hb/2.8f;if(hb>5&&fabsf(pi-roundf(pi))<.02f&&h.p.z>1.5f){float e=max(.10f,h.t*.0006f);float l=sm(.24f+e,.24f-e,zf);h.a=h.a*(1-.30f*l*cl(1-h.t/1800));}}}
  if(dot(n,d)>0)n=n*-1;h.n=n;
  if(r.hit.instID[0]==RTC_INVALID_GEOMETRY_ID){int k=r.hit.primID,b=T[k*5+3]-B0;if(b>=0&&MT[b]==6){h.esp=.28f;h.tin={1,1,1};}if(b>=0&&!T[k*5+4]&&MT[b]>0&&MT[b]!=6){int mm=MT[b];const float*c=&BC[(b+B0)*6];h.a={c[3],c[4],c[5]};float px=max(.03f,h.t*.00035f);
   float g=max(.05f,G),z=h.p.z/g,s=((h.p.x+6.0f)*.617f+(h.p.y-10.6f)*-.787f),fr=dot(n,V3{-.787f,-.617f,0});
   auto lin=[&](float x,float per,float w){float m=fabsf(x-per*roundf(x/per));return cl((w+px-m)/(2*px))*min(1.f,w/px+.25f);};
   if(mm==1&&fr>.9f){float al=(31-6.8f)/8,zz=z-6.8f;int ip=floorf(s/1.285f),iz=floorf(zz/al);float v=(h32(ip*131+iz*977+7)&255)/255.f;
     h.a=h.a*(.8f+.4f*v);h.esp=.62f;h.tin={.72f,.88f,1.06f};
     float m=max(lin(s-.45f,16.7f/13,.045f),lin(zz-al*.32f,al,.035f)),t=lin(zz,al,.10f);h.a=mix(h.a,{.06f,.08f,.11f},m);h.a=mix(h.a,{.50f,.53f,.56f},t);h.esp*=1-max(m*.8f,t);}
   else if(mm==2){h.esp=.45f;h.tin={.9f,.95f,.95f};float m=lin(s,2.4f,.04f);h.a=mix(h.a,{.25f,.25f,.26f},m);}
   else if(mm==7){float zf=z/.11f-floorf(z/.11f);h.a=h.a*(1-.30f*cl(1.2f-h.t/160)*(zf<.3f));}else if(mm==5){h.esp=.45f;h.tin={.8f,.9f,1.f};}else if(mm==4){float zz=z-3.7f,al=2.9f,zf=zz-al*floorf(zz/al),st=h.p.x*-n.y+h.p.y*n.x+500;if(fabsf(fr)>.3f||n.x<-.3f){h.esp=.5f;h.tin={.75f,.86f,1.f};float m=max(lin(st,1.55f,.05f),cl((.55f-zf)/px+.5f));h.a=mix({.05f,.065f,.08f},{.055f,.055f,.06f},m);h.esp*=1-m;}else h.a={.55f,.55f,.54f};}else if(mm==3){h.esp=.35f;h.tin={1,.96f,.9f};}}}
  if(r.hit.instID[0]==RTC_INVALID_GEOMETRY_ID){int k=r.hit.primID,b=T[k*5+3];float hb=B[b*3+2];if(b<B0&&b!=17491&&!T[k*5+4]&&hb>4&&fabsf(n.z)<.2f){
   // ventanas: los dos vecinos siguen la foto; en el resto son genéricas (no hay datos de fachadas)
   float g=max(.05f,G),z=h.p.z/g,fr=dot(n,V3{-.787f,-.617f,0});V3 tg2{-n.y,n.x,0};float s=h.p.x*tg2.x+h.p.y*tg2.y+500;uint32_t q=h32(b*31+17),qf=h32(b*91+(int)roundf(atan2f(n.y,n.x)*4)+40);
   float pas=2.5f+(q&7)*.16f,al=2.8f,aw=.42f+((q>>4)&7)*.05f,z0=1.0f,z1=2.25f,dens=1;bool med=(qf&255)<70;
   if(b==17491){al=4.4f;pas=3.6f;aw=.84f;z0=1.5f;z1=3.6f;med=fr<.9f;s=(h.p.x+6)*.617f+(h.p.y-10.6f)*-.787f+17.3f+400*3.45f;pas=3.45f;}
   if(bc_blanco(b)&&fr<.5f){pas=7.5f;aw=.10f;z0=1.3f;z1=1.9f;med=false;}
   if(b==22847){if(fr>.9f){pas=2.75f;aw=.72f;z0=.25f;z1=2.3f;med=false;s=(h.p.x+6)*.617f+(h.p.y-10.6f)*-.787f-21.5f+275;}else{pas=6.4f;aw=.12f;z0=1.2f;z1=1.9f;med=false;}}
   if(!med){float px=max(.03f,h.t*.00045f);int ip=floorf(s/pas),iz=floorf(z/al);float x=fabsf(s-(ip+.5f)*pas),zz=z-iz*al;uint32_t w=h32(ip*7919+iz*104729+b);
    float m=cl((aw*pas*.5f-x)/px+.5f)*cl((zz-z0)/px+.5f)*cl((z1-zz)/px+.5f);if(px>1)m=mix({m,0,0},{aw*(z1-z0)/al,0,0},cl(px-1)).x;if(z>hb-.9f||(iz==0&&b!=22847&&b!=17491))m*=.35f;
    bool per=(w&255)<95;V3 vi=per?V3{.50f,.48f,.44f}:V3{.045f,.055f,.07f}*(1+((w>>8)&3)*.5f);h.a=mix(h.a,vi,m);if(!per){h.esp=.42f*m;h.tin={.85f,.95f,1.05f};}
    float um=cl((aw*pas*.5f+.12f-x)/px+.5f)*cl((zz-(z0-.14f))/px+.5f)*cl((z0-zz)/px+.5f);h.a=h.a*(1+.25f*um);}}}
  return h;}
 if(tg>=1e9f){h.ok=false;h.t=1e9;return h;}
 h.ok=true;h.t=tg;h.p=o+d*tg;h.p.z=0;h.n={0,0,1};V3 s=smp(sat,h.p.x,h.p.y)*.60f;
 float R=sqrtf(h.p.x*h.p.x+h.p.y*h.p.y),k=crece(R)*(1-sm(2650,2900,R));
 if(k>0){V3 g=R<960?smp(g1,h.p.x,h.p.y):smp(g2,h.p.x,h.p.y);s=mix(s,g*1.0f,k);}
 if(k>.3f&&R<150){ // señalización de la avenida
  float a=(h.p.x+6)*.617f+(h.p.y-10.6f)*-.787f,c=(h.p.x+6)*.787f+(h.p.y-10.6f)*.617f,px=max(.03f,h.t*.0004f);
  if(a>-34&&a<77&&c<-3.f&&c>-18.2f){auto ln=[&](float x,float w){return cl((w*.5f+px*.5f-fabsf(x))/px)*min(1.f,w/px);};s=V3{.075f,.075f,.08f}*(.85f+.3f*vn(h.p.x*.7f,h.p.y*.7f));
   s=mix(s,{.75f,.42f,.05f},max(ln(c+10.45f,.16f),ln(c+10.85f,.16f)));float da=a/6-floorf(a/6);if(da<.42f)s=mix(s,{.7f,.7f,.7f},max(ln(c+7.9f,.14f),ln(c+13.6f,.14f)));}
  else if(a>-34&&a<77&&((c>-3.f&&c<.3f)||(c<-18.2f&&c>-22.4f))){float q1=fabsf(a-roundf(a)),q2=fabsf(c-roundf(c));s=V3{.33f,.31f,.28f}*(.9f+.2f*vn(floorf(a)*3.1f,floorf(c)*5.7f))*(1-.25f*cl((.03f+px-min(q1,q2))/(2*px)));if(c>-3.f?c<-2.75f:c>-18.45f)s={.42f,.41f,.38f};}
 }
 h.a=s;h.sat=true;return h;}
static bool occ(V3 o,V3 d){RTCRay r={o.x,o.y,o.z,.03f,d.x,d.y,d.z,0,1e9f,0xffffffffu,0,0};rtcOccluded1(S,&r);return r.tfar<0;}
static V3 cosd(V3 n,Rng&g){float u=g.f(),v=6.2831853f*g.f(),r=sqrtf(u);V3 a=fabsf(n.x)>.5f?V3{0,1,0}:V3{1,0,0};V3 t=norm(cross(n,a)),b=cross(n,t);return norm(t*(r*cosf(v))+b*(r*sinf(v))+n*sqrtf(1-u));}
static V3 sol(const Hit&h,Rng&g){V3 l=norm(SUN+V3{g.f()-.5f,g.f()-.5f,g.f()-.5f}*.035f);float c=dot(h.n,l),sg=1;if(h.hoja&&c<0){c=-c*.55f;sg=-1;}if(c<=0)return{0,0,0};if(occ(h.p+h.n*(.05f*sg),l))return{0,0,0};return SUNC*c;}
int main(int c,char**v){int W=atoi(v[2]),H=atoi(v[3]),spp=atoi(v[4]);string dir=v[5];for(int i=0;i<256;i++)LUT[i]=powf(i/255.f,2.2f);
 FILE*f=fopen(getenv("ESCENA")?getenv("ESCENA"):"escena_final.bin","rb");int q[5];if(fread(q,4,5,f)!=5)return 1;NV=q[0];NT=q[1];NB=q[2];NR=q[3];B0=q[4];V.resize(NV*3);vb.resize(NV);T.resize(NT*5);B.resize(NB*3);BC.resize(NB*6);TR.resize(NR*5);
 size_t z=0;z+=fread(V.data(),4,V.size(),f);z+=fread(vb.data(),4,NV,f);z+=fread(T.data(),4,T.size(),f);z+=fread(B.data(),4,B.size(),f);z+=fread(BC.data(),4,BC.size(),f);z+=fread(TR.data(),4,TR.size(),f);MT.resize(NB-B0);z+=fread(MT.data(),4,MT.size(),f);fclose(f);
 load(sat,"sat.bin",3600,18000*C);load(g1,"g1.bin",5000,1000);load(g2,"g2.bin",4000,3000);
 float az=286*M_PI/180,el=33*M_PI/180;SUN={sinf(az)*cosf(el),cosf(az)*cosf(el),sinf(el)};
 RTCDevice D=rtcNewDevice("threads=4");S=rtcNewScene(D);rtcSetSceneBuildQuality(S,RTC_BUILD_QUALITY_MEDIUM);
 // copas: icosaedro subdividido y deformado, 4 variantes
 RTCScene TS[4];for(int k=0;k<4;k++){int n=20,m=28;vector<V3>P;vector<int>I;for(int i=0;i<=n;i++)for(int j=0;j<=m;j++){float th=M_PI*i/n,ph=2*M_PI*(j%m)/m;V3 d{sinf(th)*cosf(ph),sinf(th)*sinf(ph),cosf(th)};float r=.50f+.75f*fbm(d.x*2.2f+k*11+5+d.z*1.7f,d.y*2.2f+k*7+5-d.z*1.3f)-.12f*vn(d.x*9+k+20,d.y*9+d.z*7+20);P.push_back({d.x*r,d.y*r,d.z*r*.9f});}
  for(int i=0;i<n;i++)for(int j=0;j<m;j++){int a=i*(m+1)+j,b=a+1,e=a+m+1,g=e+1;I.insert(I.end(),{a,e,b,b,e,g});}
  // follaje: hojas (triángulos chicos) repartidas alrededor de la copa
  {Rng g{h32(k*977+3)};for(int l=0;l<34000;l++){float th=acosf(1-2*g.f())/M_PI*n,ph=g.f()*m;int i=min((int)th,n-1),j=min((int)ph,m-1);float u=th-i,w=ph-j;V3 q=mix(mix(P[i*(m+1)+j],P[i*(m+1)+j+1],w),mix(P[(i+1)*(m+1)+j],P[(i+1)*(m+1)+j+1],w),u);float e=1.02f+.30f*g.f()*g.f();q=q*e;V3 a=cosd({0,0,1},g),b=norm(cross(a,V3{g.f()-.5f,g.f()-.5f,g.f()-.5f}));float z=.014f+.022f*g.f();int i0=P.size();P.push_back(q+a*z);P.push_back(q-a*z*.6f+b*z);P.push_back(q-a*z*.6f-b*z);I.insert(I.end(),{i0,i0+1,i0+2});}}
  TS[k]=rtcNewScene(D);auto ge=rtcNewGeometry(D,RTC_GEOMETRY_TYPE_TRIANGLE);float*vp=(float*)rtcSetNewGeometryBuffer(ge,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,12,P.size());memcpy(vp,P.data(),P.size()*12);unsigned*ip=(unsigned*)rtcSetNewGeometryBuffer(ge,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,12,I.size()/3);for(size_t i=0;i<I.size();i++)ip[i]=I[i];rtcCommitGeometry(ge);rtcAttachGeometry(TS[k],ge);rtcCommitScene(TS[k]);}
 auto ge=rtcNewGeometry(D,RTC_GEOMETRY_TYPE_TRIANGLE);float*vp=(float*)rtcSetNewGeometryBuffer(ge,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,12,NV);unsigned*ip=(unsigned*)rtcSetNewGeometryBuffer(ge,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,12,NT);for(int i=0;i<NT;i++)for(int j=0;j<3;j++)ip[i*3+j]=T[i*5+j];
 vector<float>gb(NB);auto pose=[&](){for(int b=0;b<NB;b++)gb[b]=crece(hypotf(B[b*3],B[b*3+1]));for(int i=0;i<NV;i++){float g=gb[vb[i]];vp[i*3]=V[i*3];vp[i*3+1]=V[i*3+1];vp[i*3+2]=g>.004f?V[i*3+2]*g:-1;}};
 G=1;pose();rtcCommitGeometry(ge);rtcAttachGeometryByID(S,ge,0);
 vector<RTCGeometry>ig(NR);auto xf=[&](int i){const float*t=&TR[i*5];float g=max(.001f,crece(hypotf(t[0],t[1])));uint32_t q=h32(i+5);float a=(q&1023)*.00614f,r=t[3]*g,ch=t[2]*.36f*g;float M[12]={cosf(a)*r,sinf(a)*r,0,-sinf(a)*r,cosf(a)*r,0,0,0,ch,t[0],t[1],t[2]*.63f*g};rtcSetGeometryTransform(ig[i],0,RTC_FORMAT_FLOAT3X4_COLUMN_MAJOR,M);rtcCommitGeometry(ig[i]);};
 for(int i=0;i<NR;i++){ig[i]=rtcNewGeometry(D,RTC_GEOMETRY_TYPE_INSTANCE);rtcSetGeometryInstancedScene(ig[i],TS[i&3]);rtcSetGeometryTimeStepCount(ig[i],1);xf(i);rtcAttachGeometryByID(S,ig[i],i+1);}
 float last=-1;FILE*cf=fopen(v[1],"r");int id;float a[2][5],y0,cz;
 // por cuadro: id, 2x(tx ty dist cabeceo rumbo) al abrir y cerrar obturador, G, altura de nubes
 while(fscanf(cf,"%d",&id)==1){for(auto&r:a)for(float&x:r)if(fscanf(cf,"%f",&x)!=1)return 1;if(fscanf(cf,"%f %f",&G,&cz)!=2)return 1;
  if(G!=last){if(last>=0||G!=1){pose();rtcUpdateGeometryBuffer(ge,RTC_BUFFER_TYPE_VERTEX,0);rtcCommitGeometry(ge);for(int i=0;i<NR;i++)xf(i);}rtcCommitScene(S);last=G;}
  vector<float>o((size_t)W*H*9);atomic<int>row{0};float tf=2*tanf(20*M_PI/180);
  auto job=[&](){int y;while((y=row++)<H)for(int x=0;x<W;x++){Rng g{h32(y*W+x+id*7919u)};g.f();V3 L{0,0,0},A{0,0,0},N{0,0,0};
   for(int s=0;s<spp;s++){float t=(s+g.f())/spp;float p[5];for(int k=0;k<5;k++)p[k]=a[0][k]+(a[1][k]-a[0][k])*t;float hd=p[4],pi=p[3];V3 dh{sinf(hd),cosf(hd),0},F=dh*sinf(pi)+V3{0,0,-cosf(pi)},U=dh*cosf(pi)+V3{0,0,sinf(pi)},R=cross(F,U),O=V3{p[0],p[1],0}-F*p[2];
    float u=(x+g.f()-W*.5f)/H*tf,w=(H*.4583f-(y+g.f()))/H*tf;V3 d=norm(F+R*u+U*w);Hit h=trace(O,d);V3 col,al{.6f,.7f,.8f},n{0,0,0};
    if(!h.ok)col=sky(d);else{al=h.a;n=h.n;V3 E=sol(h,g);V3 b=cosd(h.n,g);Hit k=trace(h.p+h.n*.05f,b);if(!k.ok)E=E+sky(b);else E=E+k.a*(sol(k,g)+V3{.28f,.33f,.42f});col=h.a*E;if(h.esp>0){V3 rd=norm(d-h.n*(2*dot(d,h.n))+V3{g.f()-.5f,g.f()-.5f,g.f()-.5f}*.02f);Hit k2=trace(h.p+h.n*.05f,rd);V3 rc=k2.ok?k2.a*(sol(k2,g)+V3{.45f,.52f,.65f}):sky(rd);float fs=h.esp*(.75f+.25f*powf(1-fabsf(dot(d,h.n)),3));col=col*(1-fs*.5f)+rc*h.tin*fs;}}
    // bruma
    float Lh=min(h.t,60000.f),z1=max(0.f,O.z+d.z*Lh),hs=1400;float od=fabsf(d.z)<1e-3f?expf(-O.z/hs)*Lh:hs*fabsf(expf(-z1/hs)-expf(-O.z/hs))/fabsf(d.z);float tr=expf(-1.5e-4f*od);col=col*tr+V3{.80f,.86f,.95f}*(.95f*(1-tr));
    // nubes: tres capas y blanco al atravesarlas
    if(cz>0&&d.z<0){static const float CZ[3]={2300,3300,5600},E1[3]={.00095f,.00060f,.00036f},U0[3]={.55f,.56f,.60f};for(int k=0;k<3;k++)if(O.z>CZ[k]){float tc=(O.z-CZ[k])/-d.z;if(tc<h.t){V3 q=O+d*tc;float a=q.x*E1[k]+31+k*13,b=q.y*E1[k]+12-k*7;float dn=fbm(a+.35f*fbm(a*2,b*2),b),lu=cl(.5f+3.2f*(dn-fbm(a-.10f,b+.03f)));dn=sm(U0[k],U0[k]+.26f,dn)*.88f*sm(0,500,O.z-CZ[k]);V3 cn=mix({1.15f,1.22f,1.36f},{2.15f,2.02f,1.85f},lu);col=mix(col,cn,dn);al=mix(al,{.9f,.9f,.9f},dn);}}
     float ez=(O.z-2750)/820,bl=.97f*expf(-ez*ez*ez*ez);bl*=.65f+.7f*fbm(u*2.2f+O.z*.0011f,w*2.2f+O.z*.0017f);bl=cl(bl);col=mix(col,{1.75f,1.75f,1.78f},bl);al=mix(al,{.9f,.9f,.9f},bl);}
    float mx=max(col.x,max(col.y,col.z));if(mx>12)col=col*(12/mx);L=L+col;A=A+al;N=N+n;}
   float*e=&o[((size_t)y*W+x)*9];float i=1.f/spp;e[0]=L.x*i;e[1]=L.y*i;e[2]=L.z*i;e[3]=A.x*i;e[4]=A.y*i;e[5]=A.z*i;e[6]=N.x*i;e[7]=N.y*i;e[8]=N.z*i;}};
  vector<thread>th;for(int i=0;i<4;i++)th.emplace_back(job);for(auto&t:th)t.join();
  char nm[300];snprintf(nm,300,"%s/%04d.raw",dir.c_str(),id);string tmp=string(nm)+".t";FILE*p=fopen(tmp.c_str(),"wb");fwrite(o.data(),4,o.size(),p);fclose(p);rename(tmp.c_str(),nm);printf("%d\n",id);fflush(stdout);}
}
