import ctypes as C,glob,numpy as np,os
import oidn;d=os.path.dirname(oidn.__file__)
L=None
for p in sorted(glob.glob(d+'/**/libtbb.so*',recursive=True)):
    try:C.CDLL(p,C.RTLD_GLOBAL)
    except OSError:pass
for p in sorted(glob.glob(d+'/**/libOpenImageDenoise.so*',recursive=True)):
    try:L=C.CDLL(p,C.RTLD_GLOBAL);break
    except OSError as e:print(e)
P=C.c_void_p;S=C.c_size_t
L.oidnNewDevice.restype=P;L.oidnNewDevice.argtypes=[C.c_int];L.oidnCommitDevice.argtypes=[P]
L.oidnNewFilter.restype=P;L.oidnNewFilter.argtypes=[P,C.c_char_p]
L.oidnSetSharedFilterImage.argtypes=[P,C.c_char_p,P,C.c_int,S,S,S,S,S]
hd=getattr(L,'oidnSetFilterBool',None) or L.oidnSetFilter1b;hd.argtypes=[P,C.c_char_p,C.c_bool]
for f in('oidnCommitFilter','oidnExecuteFilter','oidnReleaseFilter'):getattr(L,f).argtypes=[P]
L.oidnGetDeviceError.argtypes=[P,C.POINTER(C.c_char_p)]
dev=L.oidnNewDevice(0);L.oidnCommitDevice(dev)
def denoise(c,al,n):
    h,w=c.shape[:2];o=np.zeros_like(c);f=L.oidnNewFilter(dev,b'RT');al=np.ascontiguousarray(np.clip(al,0,1))
    for k,x in((b'color',c),(b'albedo',al),(b'normal',n),(b'output',o)):L.oidnSetSharedFilterImage(f,k,x.ctypes.data,3,w,h,0,0,0)
    hd(f,b'hdr',True);L.oidnCommitFilter(f);L.oidnExecuteFilter(f);m=C.c_char_p();e=L.oidnGetDeviceError(dev,C.byref(m));L.oidnReleaseFilter(f)
    if e:raise RuntimeError(m.value)
    return o
