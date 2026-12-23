"""Separa la foto 164728 en exterior (lo que se ve por los vidrios) e interior, para mover cada capa a distinta velocidad.
Sin IA: solo máscaras a mano y corrección de luz. Salen ext.png e int.png (con transparencia), recorte 9:16."""
import sys,numpy as np,cv2
f=cv2.imread(sys.argv[1]);k=.6;f=cv2.resize(f,None,fx=k,fy=k,interpolation=cv2.INTER_AREA);h,w=f.shape[:2];s=w/900
P=[[(-5,324),(337,349),(337,608),(-5,634)],[(369,353),(640,377),(615,590),(369,612)],[(661,378),(833,387),(818,581),(651,590)],
   [(16,664),(340,650),(342,878),(41,940)],[(370,650),(613,627),(607,752),(592,712),(574,697),(520,695),(482,703),(470,716),(470,797),(428,806),(436,853),(371,868)],
   [(644,624),(810,606),(805,733),(640,760)]]
m=np.zeros((h,w),'u1')
for p in P:cv2.fillPoly(m,[np.int32(np.array(p)*s*16)],255,cv2.LINE_AA,4)
# interior más claro y cálido, exterior con más vida
def curva(x,sub,gam,sat,cal):
    x=(x/255.)**gam;x=np.clip(x*sub,0,1);x=x*x*(3-2*x)*.35+x*.65;l=x.mean(2,keepdims=True);return np.clip(l+(x-l)*sat+np.array([-cal,0,cal]),0,1)*255
i=curva(f.astype('f4'),1.10,.74,1.10,.012);e=curva(f.astype('f4'),1.12,.90,1.16,.010)
# el exterior se completa apenas por detrás de los marcos
r=(cv2.dilate(m,np.ones((3,3),'u1'),iterations=int(20*s/2))>0)&(m<250);b=cv2.resize(np.uint8(e),None,fx=.5,fy=.5);rr=cv2.resize(np.uint8(cv2.dilate(np.uint8(r)*255,np.ones((5,5)))),(b.shape[1],b.shape[0]))
t=cv2.resize(cv2.inpaint(b,rr,7,cv2.INPAINT_TELEA),(w,h));a=(m/255.)[...,None];e=e*a+t*(1-a)
x0=int(202*k);q=int(h*9/16);cv2.imwrite('ext.png',np.uint8(e[:,x0:x0+q]));cv2.imwrite('int.png',np.dstack([np.uint8(i),255-m])[:,x0:x0+q])
print(q,h)
