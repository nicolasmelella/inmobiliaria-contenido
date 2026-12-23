"""Agrega a scene.bin el edificio de Av. Luis María Campos 559, que no está en los datos de la Ciudad.
Lugar: el lote entre 23-075-019A y 23-075-023A. Medidas estimadas de una foto frontal: unos 31 m, planta baja doble y 8 pisos
vidriados. La profundidad (24 m) es supuesta. Los materiales se resuelven en render.cpp."""
import numpy as np,math
f=open('scene.bin','rb');nV,nT,nB,nR=np.fromfile(f,'i4',4);V=np.fromfile(f,'f4',nV*3).reshape(-1,3);vb=np.fromfile(f,'i4',nV);T=np.fromfile(f,'i4',nT*5).reshape(-1,5);B=np.fromfile(f,'f4',nB*3).reshape(-1,3);bc=np.fromfile(f,'f4',nB*6).reshape(-1,6);TR=np.fromfile(f,'f4',nR*5).reshape(-1,5)
A=np.array([-6.0,10.6]);u=np.array([.617,-.787]);u/=np.hypot(*u);n=np.array([-u[1],u[0]]);W,DP=17.6,24.
loc=lambda p:np.stack([(p-A)@u,(p-A)@n],-1)
# edificios bajos que hoy ocupan el lote
q=loc(B[:,:2]);r=loc(V[:,:2]);inside=(r[:,0]>.6)&(r[:,0]<W-.6)&(r[:,1]>-.5)&(r[:,1]<DP-.5)
frac=np.bincount(vb,inside,nB)/np.maximum(np.bincount(vb,minlength=nB),1);cen=(q[:,0]>0)&(q[:,0]<W)&(q[:,1]>0)&(q[:,1]<DP+4)
sac=np.where((cen|(frac>.4))&(B[:,2]<9)&(np.hypot(B[:,0],B[:,1])<60))[0];print('quita',sac,B[sac].round(1).tolist())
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
IZQ,TOR=17491,22847;V=V.copy();V[vb==IZQ,2]*=22/14;B[IZQ,2]=22;bc[IZQ]=[.40,.39,.37,.43,.40,.35];bc[TOR]=[.42,.38,.34,.58,.50,.40]
for k in range(1,16):
    z=2.8*k+.1;pieza(R(21.5,29.8,-1.35,.05),z,z+.2,[.55,.5,.43],[.55,.48,.39]);pieza(R(21.5,29.8,-1.35,-1.25),z+.2,z+1.05,[.5,.46,.4],[.50,.43,.35])
# un árbol no puede quedar adentro del edificio
t=loc(TR[:,:2]);k=~((t[:,0]>-1)&(t[:,0]<W+1)&(t[:,1]>-1)&(t[:,1]<DP+1));print('árboles sacados',int((~k).sum()));TR=TR[k]
V=np.vstack([V]+nv).astype('f4');T=np.vstack([T,nt]).astype('i4')
with open('scene559.bin','wb') as o:
    np.array([len(V),len(T),nB+len(nb),len(TR),nB],'i4').tofile(o)
    for a,d in((V,'f4'),(np.r_[vb,np.concatenate(nvb)],'i4'),(T,'i4'),(np.vstack([B,nb]),'f4'),(np.vstack([bc,nc]),'f4'),(TR,'f4')):np.ascontiguousarray(a).astype(d).tofile(o)
    np.array(mt,'i4').tofile(o)
