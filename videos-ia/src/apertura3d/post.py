import sys,numpy as np
from PIL import Image
from dn import denoise
W,H=int(sys.argv[1]),int(sys.argv[2])
def rev(i,src,dst):
    a=np.fromfile(f'{src}/{i:04d}.raw','f4').reshape(H,W,9);c,al,n=[np.ascontiguousarray(a[...,k:k+3]) for k in(0,3,6)]
    x=np.maximum(denoise(c,al,n),0)*.62
    x=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14);x=np.clip(x,0,1)**(1/2.2)
    l=x.mean(2,keepdims=True);x=np.clip(l+(x-l)*1.08,0,1)
    Image.fromarray((x*255+.5).astype('uint8')).save(f'{dst}/{i:04d}.png',compress_level=1)
if __name__=='__main__':
    for i in eval(sys.argv[3]):rev(i,sys.argv[4],sys.argv[5])
