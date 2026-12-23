"""Versión INTERNA de la escena: la cuadra completa, con capturas de Street View como referencia visual (Google no permite
usarlas para esto, así que no se publica). Escribe escena_final.bin. La versión publicable es 4_edificio559.py (scene559.bin,
se renderiza con ESCENA=scene559.bin)."""
import numpy as np,math
f=open('scene.bin','rb');nV,nT,nB,nR=np.fromfile(f,'i4',4);V=np.fromfile(f,'f4',nV*3).reshape(-1,3);vb=np.fromfile(f,'i4',nV);T=np.fromfile(f,'i4',nT*5).reshape(-1,5);B=np.fromfile(f,'f4',nB*3).reshape(-1,3);bc=np.fromfile(f,'f4',nB*6).reshape(-1,6);TR=np.fromfile(f,'f4',nR*5).reshape(-1,5)
A=np.array([-6.0,10.6]);u=np.array([.617,-.787]);u/=np.hypot(*u);n=np.array([-u[1],u[0]]);W,DP=17.6,24.
loc=lambda p:np.stack([(p-A)@u,(p-A)@n],-1)
# edificios bajos que hoy ocupan el lote
q=loc(B[:,:2]);r=loc(V[:,:2]);inside=(r[:,0]>.6)&(r[:,0]<W-.6)&(r[:,1]>-.5)&(r[:,1]<DP-.5)
frac=np.bincount(vb,inside,nB)/np.maximum(np.bincount(vb,minlength=nB),1);cen=(q[:,0]>0)&(q[:,0]<W)&(q[:,1]>0)&(q[:,1]<DP+4)
nb0=nB;esq=(q[:,0]>-36)&(q[:,0]<-18.2)&(q[:,1]>0)&(q[:,1]<18)&(B[:,2]<12);sac=np.where((cen|(frac>.4))&(B[:,2]<9)&(np.hypot(B[:,0],B[:,1])<60)|esq)[0];print('quita',sac,B[sac].round(1).tolist())
T=T[~np.isin(T[:,3],sac)]
nv,nt,nb,nc,nvb,mt=[],[],[],[],[],[]
def pieza(poli,z0,z1,techo,pared,mat=0):
    mt.append(mat)
    i=nV+sum(len(x) for x in nv);b=nB+len(nb);k=len(poli);P=np.array([A+u*a+n*c for a,c in poli])
    nv.append(np.vstack([np.c_[P,np.full(k,z0)],np.c_[P,np.full(k,z1)]]));nvb.append(np.full(2*k,b))
    for j in range(k):
        l=(j+1)%k;nt.extend([[i+j,i+l,i+k+l,b,0],[i+j,i+k+l,i+k+j,b,0]])
    for j in range(1,k-1):nt.extend([[i+k,i+k+j,i+k+j+1,b,1],[i,i+j+1,i+j,b,0]])
    c=A+u*W/2+n*DP/2;nb.append([c[0],c[1],z1]);nc.append(techo+pared)
R=lambda a0,a1,c0,c1:[(a0,c0),(a1,c0),(a1,c1),(a0,c1)]
g=[.36,.36,.36];gc=[.44,.44,.43]
pieza(R(.45,W-.45,0,DP),6.8,31,gc,[.07,.16,.33],1)        # 0: cuerpo vidriado
pieza(R(0,.45,-.1,DP),0,31.4,g,g);pieza(R(W-.45,W,-.1,DP),0,31.4,g,g)   # 1,2: medianeras
pieza(R(.45,W-.45,3.2,DP),0,6.8,g,[.035,.05,.055],2)       # 3: planta baja vidriada
pieza(R(.45,W-.45,2.4,3.2),3.3,4.9,g,[.33,.33,.35])      # 4: banda gris del entrepiso
pieza(R(1.6,W-1.6,1.2,5),31,32.8,g,[.40,.42,.44])        # 5: baranda y equipos del techo
for k in range(4):                                       # 6-9: columnas metálicas
    cx=2.4+k*(W-4.8)/3;pieza([(cx+.42*math.cos(t),.9+.42*math.sin(t)) for t in np.linspace(0,2*math.pi,17)[:-1]],0,6.8,g,[.50,.47,.43],3)
# vecinos, según la misma foto: el de la izquierda es más alto que en los datos (unos 22 m) y la torre tiene balcones
IZQ,TOR=17491,22847;V=V.copy();V[vb==IZQ,2]*=22/14;B[IZQ,2]=22;bc[IZQ]=[.33,.33,.32,.37,.35,.32];bc[TOR]=[.42,.38,.34,.58,.50,.40]
rng=np.random.default_rng(559)
ver,osc,cl=[.05,.20,.13],[.20,.19,.175],[.60,.54,.45]
for k in range(1,16):                                    # torre: balcones con baranda oscura y algunos toldos verdes
    z=2.8*k+.1;ex=.05 if k>1 else 1.9                    # el primer balcón es más ancho y da la vuelta
    pieza(R(21.4-ex,29.9+ex,-1.35,.05),z,z+.22,cl,cl);pieza(R(21.45-ex,29.85+ex,-1.33,-1.28),z+.22,z+1.05,osc,ver if rng.random()<.2 and k>1 else osc)
    if rng.random()<.35 and k>1:a=21.6+rng.random()*4;pieza(R(a,a+3.6,-1.2,0),z+2.35,z+2.45,ver,ver)
pieza(R(20.9,30.1,-.12,.1),0,2.9,cl,[.13,.06,.055])       # basamento bordó
for a in(22,24.6,27.2):pieza(R(a,a+2.1,-.16,-.1),.1,2.5,g,[.03,.03,.035],2)
# vecino izquierdo: pilares, cornisas, farmacia y puerta
par,pil=[.37,.35,.32],[.43,.415,.385]
for k in range(6):pieza(R(-17.6+k*3.43,-17.1+k*3.43,-.50,.1),0,21.6,pil,pil)
for z,a in((4.6,.62),(8.9,.36),(13.1,.62),(17.3,.36),(21.5,.72)):pieza(R(-17.7,.05,-a,.1),z,z+.42,pil,[.40,.39,.36])
pieza(R(-17.6,0,-.2,.35),21.9,22.9,[.30,.31,.24],[.38,.38,.32])      # parapeto con musgo
for f in range(4):                                                       # ventanales con cortinas de enrollar
    for k in range(5):
        a=-17.0+k*3.43;z=5.6+4.2*f;b=a+2.75;h=2.55;pieza(R(a,b,-.24,.12),z,z+h,g,[.045,.055,.07],2)
        ab=rng.choice([.25,.45,.7,1.]) if f else rng.choice([.8,1.])
        pieza(R(a+.05,b-.05,-.28,.1),z+h*(1-ab),z+h,g,[.30,.33,.25] if f==0 else [.42,.43,.44],7)
        for x in(a,a+.92,a+1.83,b-.05):pieza(R(x,x+.06,-.31,.1),z,z+h,g,[.55,.55,.54])
        pieza(R(a-.08,b+.08,-.42,.1),z-.14,z,pil,pil)
pieza(R(-12.6,-9.6,-.28,.1),1.0,3.1,g,[.33,.33,.34],7)
pieza(R(-8.6,-.2,-.60,.1),3.1,4.3,g,[.30,.52,.10]);pieza(R(-8.6,-.2,-.30,.1),.3,3.0,g,[.05,.12,.07],2);pieza(R(-16.8,-13.8,-.3,.1),0,3.2,g,[.02,.13,.16])
# esquina del 599: torre nueva que falta en los datos (12 balcones claros y un cuerpo vidriado oscuro)
hum,bl=[.075,.08,.09],[.66,.66,.64]
pieza([(-18,0),(-18,18),(-26.5,18),(-26.5,0)],0,33.4,gc,hum,4);pieza([(-18,1.8),(-18,18),(-26,18),(-26,1.8)],33.4,39.4,gc,hum,4);pieza(R(-24.5,-20,7,13),39.4,42,gc,[.5,.5,.49]);pieza(R(-18.12,-17.98,-.05,18),0,33.4,gc,[.62,.62,.60]);pieza([(-26.5,.4),(-26.5,18),(-34,15.5),(-30.6,3.8)],0,32.6,gc,hum,4)
for k in range(12):
    z=3.7+2.9*k;pieza(R(-27.2,-18,-1.9,(.1 if k<10 else 1.9)),z,z+.55,bl,bl);pieza(R(-27.15,-18.05,-1.86,-1.80),z+.55,z+1.5,hum,[.16,.19,.22],5)
    for a in(-24.2,-21.1):pieza(R(a,a+.08,-1.8,0),z+.55,z+2.9,g,[.40,.46,.46])
# edificio blanco de la derecha
BLA=[b for b in range(nb0) if 54<q[b,0]<76 and -1<q[b,1]<14 and B[b,2]>10];bc[BLA]=[.60,.60,.58,.74,.74,.72]
for k in range(1,12):pieza(R(60.5,72.5,-1.3,.6),2.9*k,2.9*k+.2,bl,bl);pieza(R(60.5,72.5,-1.3,-1.22),2.9*k+.2,2.9*k+1.0,bl,[.45,.46,.47])
pieza(R(30.4,43,-.1,.1),0,2.4,g,[.03,.03,.035]);pieza(R(43,51,-.15,.1),0,6,[.6,.6,.58],[.60,.60,.58]);pieza(R(43.6,50.4,-.25,.1),.3,3.0,g,[.04,.05,.06],2);pieza(R(44,50.6,-.3,.1),4.9,6.1,g,[.05,.20,.50])
# regimiento: muro bajo, reja y pilares, con el portón frente a la oficina
cre,ros=[.66,.60,.49],[.62,.36,.27]
def reja(a,b,c):
    pieza(R(a,b,c-.2,c+.2),0,.95,cre,cre);pieza(R(a,b,c-.23,c+.23),0,.3,ros,ros);neg=[.03,.03,.03]
    for z in(1.15,2.5):pieza(R(a,b,c-.03,c+.03),z,z+.07,neg,neg)
    for x in np.arange(a+.2,b,.32):pieza(R(x-.022,x+.022,c-.022,c+.022),.95,2.75,neg,neg)
    for x in np.arange(a,b+.1,(b-a)/max(1,round((b-a)/7))):pieza(R(x-.3,x+.3,c-.3,c+.3),0,3,ros,cre)
reja(-34,0,-22.4);reja(24,78,-22.4);reja(2,9.5,-29);reja(14.5,23,-29)
for x in(0,2,9.7,14.3,23.2,24):pieza(R(x-.5,x+.5,(-22.9 if x in(0,24) else -29.5),(-21.9 if x in(0,24) else -28.5)),0,3.9,ros,cre)
# autos: estacionados y algunos circulando
def auto(s,c,col,sent=1,alto=0):
    l,w=2.05+.15*alto,.86;x=lambda t:s+sent*t
    pieza([(x(-l),c-w),(x(l-.1),c-w),(x(l),c-w+.25),(x(l),c+w-.25),(x(l-.1),c+w),(x(-l),c+w)],.28,.86+.12*alto,col,col,6)
    pieza(R(min(x(-l+.25),x(.75)),max(x(-l+.25),x(.75)),c-w+.1,c+w-.1),.86,1.32+.35*alto,[.04,.05,.06],[.03,.04,.05],2)
    pieza(R(min(x(-l+.55),x(.35)),max(x(-l+.55),x(.35)),c-w+.17,c+w-.17),1.32+.35*alto,1.42+.4*alto,col,col,6)
    for t in(-1.3,1.3):pieza(R(x(t)-.31,x(t)+.31,c-w-.02,c+w+.02),0,.6,[.02]*3,[.02]*3)
CO=[[.72,.72,.72],[.72,.72,.72],[.30,.31,.33],[.03,.03,.035],[.45,.46,.48],[.12,.13,.15],[.30,.04,.04],[.06,.10,.20]]
for c,sent in((-4.1,1),(-17.0,-1)):
    x=-33.
    while x<76:
        if not(c==-4.1 and(-1<x<17 or 51<x<58)) and not(c==-17. and 0<x<25) and rng.random()<.80:auto(x,c+rng.normal(0,.08),CO[rng.integers(8)],sent,int(rng.random()<.2))
        x+=5.3+rng.random()*.9
for x,c,k in((-14,-6.9,4),(33,-9.4,1),(56,-6.9,3),(-28,-14.4,2),(12,-13.2,5),(47,-14.4,0)):auto(x,c,CO[k],1 if c>-11 else -1)
# troncos y árboles de vereda en su lugar (el censo los ubica pegados a la fachada)
tl=loc(TR[:,:2]);m=(np.abs(tl[:,0]-20)<60)&(tl[:,1]>-2.5)&(tl[:,1]<.5);TR=TR.copy();TR[m,:2]-=n*2.0
calle=(np.abs(tl[:,0]-20)<120)&(tl[:,1]<-3.2)&(tl[:,1]>-18);TR=TR[~calle];tl=loc(TR[:,:2])
ed=np.zeros(len(TR),bool)
for a0,a1,c0,c1 in((-35,-17,-2.2,20),(9.5,14.5,-31,-23),(9,21,-40,-35)):ed|=(tl[:,0]>a0)&(tl[:,0]<a1)&(tl[:,1]>c0)&(tl[:,1]<c1)&~((tl[:,1]<-2.4)&(tl[:,1]>-3.4))
TR=TR[~ed];tl=loc(TR[:,:2])
for k in np.where(np.hypot(TR[:,0],TR[:,1])<130)[0]:
    h=TR[k,2]*.45;ra=.10+TR[k,2]*.012;x,y=tl[k];pieza([(x+ra*math.cos(t),y+ra*math.sin(t)) for t in np.linspace(0,2*math.pi,7)[:-1]],0,h,[.12,.09,.07],[.12,.09,.07])
# un árbol no puede quedar adentro del edificio
t=loc(TR[:,:2]);k=~((t[:,0]>-1)&(t[:,0]<W+1)&(t[:,1]>-1)&(t[:,1]<DP+1));print('piezas',len(mt),'árboles sacados',int((~k).sum()));TR=TR[k]
V=np.vstack([V]+nv).astype('f4');T=np.vstack([T,nt]).astype('i4')
with open(__import__('os').environ.get('SALIDA','escena_final.bin'),'wb') as o:
    np.array([len(V),len(T),nB+len(nb),len(TR),nB],'i4').tofile(o)
    for a,d in((V,'f4'),(np.r_[vb,np.concatenate(nvb)],'i4'),(T,'i4'),(np.vstack([B,nb]),'f4'),(np.vstack([bc,nc]),'f4'),(TR,'f4')):np.ascontiguousarray(a).astype(d).tofile(o)
    np.array(mt,'i4').tofile(o)
