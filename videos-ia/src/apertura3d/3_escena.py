import pickle,numpy as np,math,csv,mapbox_earcut as ec,skia
from PIL import Image
C=math.cos(math.radians(34.571410));R=6378137;X0=R*math.radians(-58.434522);Y0=R*math.log(math.tan(math.pi/4+math.radians(-34.571410)/2))
rng=np.random.default_rng(7)
sat=np.asarray(Image.open('sat.png')).astype('f4');N=sat.shape[0]
from PIL import ImageFilter
sb=np.asarray(Image.open('sat.png').filter(ImageFilter.GaussianBlur(1))).astype('f4')
def smp(a,x,y): # metros reales
    i=np.clip((N/2-y/C/10).astype(int),0,N-1);j=np.clip((N/2+x/C/10).astype(int),0,N-1);return a[i,j]
ed=pickle.load(open('ed.pkl','rb'))
smpk=[];V=[];T=[];col=[];cen=[];n=0;occ=Image.new('L',(6000,6000));from PIL import ImageDraw;od=ImageDraw.Draw(occ)
for rec,rings in ed:
    rs=[]
    for q in rings:
        q=q*C
        if len(q)>1 and np.allclose(q[0],q[-1]):q=q[:-1]
        if len(q)>=3:rs.append(q)
    if not rs:continue
    c=rs[0].mean(0);h=float(rec['altura'] or 0)
    if np.hypot(*c)>2900 or h<=0:continue
    od.polygon([(x+3000,3000-y) for x,y in rs[0]],fill=255)
    P=np.concatenate(rs).astype('f4');ends=np.cumsum([len(q) for q in rs]).astype('u4')
    try:t=ec.triangulate_float32(P,ends).reshape(-1,3)
    except Exception:continue
    m=len(P);z=np.full((m,1),h,'f4')
    V.append(np.hstack([P,z*0]));V.append(np.hstack([P,z]))
    w=[];s=0
    for e in ends:
        i=np.arange(s,e);j=np.roll(i,-1);w+= [np.c_[i,j,j+m],np.c_[i,j+m,i+m]];s=e
    tr=np.concatenate([t+m]+w)+n;T.append(tr);b=len(col);col.append(np.r_[c,h]);smpk.append(rec['smp']);cen.append(np.full(2*m,b));T[-1]=np.c_[tr,np.full(len(tr),b),np.r_[np.ones(len(t)),np.zeros(len(tr)-len(t))]]
    n+=2*m
V=np.concatenate(V).astype('f4');T=np.concatenate(T).astype('i4');B=np.array(col,'f4');vb=np.concatenate(cen).astype('i4')
s=smp(sb,B[:,0],B[:,1])/255;l=s.mean(1,keepdims=True);s=l+(s-l)*.55
k=rng.random((len(B),1));roof=np.clip(s*.55+.27+(k-.5)*.14,.16,.85)
pal=np.array([[.86,.82,.75],[.80,.77,.72],[.88,.86,.82],[.74,.69,.62],[.70,.60,.52],[.82,.79,.76]]);wall=pal[rng.integers(0,6,len(B))]*(.88+.16*rng.random((len(B),1)))
_,first,iv=np.unique(np.array(smpk),return_index=True,return_inverse=True);wall=wall[first][iv.ravel()]  # misma parcela, mismo color
bc=np.c_[roof**2.2,wall**2.2].astype('f4')
print('tri',len(T),'edif',len(B))
# árboles
occ=np.asarray(occ);tr=[]
for t in csv.DictReader(open('arb.csv',encoding='utf8',errors='replace')):
    try:x=(R*math.radians(float(t['long']))-X0)*C;y=(R*math.log(math.tan(math.pi/4+math.radians(float(t['lat']))/2))-Y0)*C
    except ValueError:continue
    if x*x+y*y>2900**2:continue
    try:h=float(t['altura_arbol'])
    except ValueError:h=7
    h=min(max(h,3.5),22);tr.append((x,y,h,min(max(h*.33,1.6),6.5),1 if 'Jacaranda' in t['nombre_cientifico'] else 0))
print('arboles censo',len(tr))
tk=set((int(a[0]//9),int(a[1]//9)) for a in tr)
g=np.arange(-2895,2895,8.)
X,Y=np.meshgrid(g,g);X=X.ravel()+rng.uniform(-3.5,3.5,X.size);Y=Y.ravel()+rng.uniform(-3.5,3.5,Y.size)
p=smp(sat,X,Y);lum=p.mean(1);ok=(p[:,1]>p[:,0]*1.08)&(p[:,1]>p[:,2]*1.1)&(lum<78)&(X*X+Y*Y<2900**2)&(occ[(3000-Y).astype(int),(X+3000).astype(int)]==0)&(rng.random(X.size)<.8)
for x,y in zip(X[ok],Y[ok]):
    if (int(x//9),int(y//9)) in tk:continue
    h=rng.uniform(7,14);tr.append((x,y,h,h*rng.uniform(.3,.42),0))
tr=np.array(tr,'f4');print('arboles total',len(tr))
# suelo pintado con OSM
M=pickle.load(open(__import__('pathlib').Path(__file__).resolve().parents[2]/'output/p2-mudanza/apertura/mapa.pkl','rb'))
def ground(half,res,fn):
    S=int(2*half/res);su=skia.Surface(S,S);c=su.getCanvas();c.clear(0xFFA8A394);c.translate(S/2,S/2);c.scale(C/res,C/res)
    A=lambda col,**k:skia.Paint(AntiAlias=True,Color=col,**k)
    def pol(Ps):
        p=skia.Path();p.setFillType(skia.PathFillType.kEvenOdd)
        for e,hs in Ps:
            for r in [e]+hs:p.addPoly([skia.Point(*q) for q in r],True)
        return p
    for _,P in M['green']:c.drawPath(pol(P),A(0xFF6E8448))
    wd={0:26,1:23,2:19,3:15,4:10.5,5:7,6:2.6}
    for ps in(0,1):
        for i in(6,5,4,3,2,1,0):
            pa=skia.Path()
            for k,_,q in M['roads']:
                if k==i and abs(q[0][0])<half*2 and abs(q[0][1])<half*2:pa.addPoly([skia.Point(*z) for z in q],False)
            pt=A((0xFFC9C5BD if ps==0 else 0xFF5B5C60) if i<5 else 0xFFBDB6A8,Style=skia.Paint.kStroke_Style,StrokeWidth=wd[i]+(6 if ps==0 and i<5 else 0),StrokeCap=skia.Paint.kRound_Cap,StrokeJoin=skia.Paint.kRound_Join);c.drawPath(pa,pt)
    for _,P in M['water']:c.drawPath(pol(P),A(0xFF56707A))
    c.resetMatrix();a=su.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[:,:,:3].astype('f4')
    nz=sum(np.asarray(Image.fromarray((rng.random((S//d,S//d))*255).astype('uint8')).resize((S,S),3)).astype('f4')/255-.5 for d in(2,12,60))
    a*=(1+.13*nz)[:,:,None]
    sg=np.asarray(Image.fromarray(np.uint8(sb)).crop((int(N/2-half/C/10),int(N/2-half/C/10),int(N/2+half/C/10),int(N/2+half/C/10))).resize((S,S),3)).astype('f4')
    lum=sg.mean(2,keepdims=True);gr=np.clip((sg[:,:,1:2]-np.maximum(sg[:,:,:1],sg[:,:,2:3]*1.0))/9,0,1)*np.clip((160-lum)/50,0,1)
    vereda=np.abs(a.max(2,keepdims=True)-a.min(2,keepdims=True)); asf=(a.mean(2,keepdims=True)<112)&(vereda<14)
    cesped=np.array([98,118,62],'f4')*(1+.3*nz[:,:,None]);a=np.where(asf,a,a*(1-gr)+cesped*gr)
    a=a*(.80+.20*sg/115);Image.fromarray(np.clip(a,0,255).astype('uint8')).save(fn+'.png');np.clip(a,0,255).astype('uint8').tofile(fn+'.bin');print(fn,S)
ground(1000,.4,'g1');ground(3000,1.5,'g2')
sat.astype('uint8').tofile('sat.bin')
with open('scene.bin','wb') as f:
    np.array([len(V),len(T),len(B),len(tr)],'i4').tofile(f);V.tofile(f);vb.tofile(f);T.tofile(f);B.tofile(f);bc.tofile(f);tr.tofile(f)
