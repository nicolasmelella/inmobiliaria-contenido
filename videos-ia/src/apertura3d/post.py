import sys,numpy as np
from PIL import Image
from dn import denoise
W,H=int(sys.argv[1]),int(sys.argv[2])
def rev(i,src,dst):
    a=np.fromfile(f'{src}/{i:04d}.raw','f4').reshape(H,W,9);c,al,n=[np.ascontiguousarray(a[...,k:k+3]) for k in(0,3,6)]
    x=np.maximum(denoise(c,al,n),0)*.62
    x=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14);x=np.clip(x,0,1)**(1/2.2)
    l=x.mean(2,keepdims=True);v=np.clip((x[...,1:2]-np.maximum(x[...,:1],x[...,2:]))*4,0,1)
    x=l+(x-l)*(1.10-.38*v)                                   # verdes menos chillones
    x=x+np.array([.022,.006,-.020],'f4')*np.clip(l*1.6-.5,0,1)+np.array([-.010,.002,.020],'f4')*np.clip(1-l*2.2,0,1)
    x=np.clip(x,0,1);x=x+.10*(x*x*(3-2*x)-x)*2.2            # contraste suave
    yy,xx=np.mgrid[-1:1:H*1j,-1:1:W*1j];x=np.clip(x*(1-.16*np.clip(xx**2*.6+yy**2*.6,0,1.2)[...,None]),0,1)
    Image.fromarray((x*255+.5).astype('uint8')).save(f'{dst}/{i:04d}.png',compress_level=1)
if __name__=='__main__':
    for i in eval(sys.argv[3]):rev(i,sys.argv[4],sys.argv[5])
