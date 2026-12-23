import math,sys
FPS=30
def q(x):x=max(0,min(1,x));return x*x*x*(x*(6*x-15)+10)
def viaje(u):  # arranque y frenado suaves, crucero parejo
    u=max(0,min(1,u));a,b=.30,.42;m=1/(1-a/2-b/2)
    f=lambda s:s*s*s-s*s*s*s/2
    if u<a:return m*a*f(u/a)
    if u>1-b:return 1-m*b*f((1-u)/b)
    return m*(a/2+u-a)
def cam(t):
    k=viaje(t/4.3);D0,D1=27000,235
    d=math.exp(math.log(D0)*(1-k)+math.log(D1)*k)*(1-.022*t)*(1-.24*q((t-4.75)/1.7))
    g=max(0,(d-D1)/(D0-D1));tx,ty=2300*g,-2600*g
    p=math.radians(66)*q((t-1.2)/3.3);h=math.radians(33*q((t-.8)/3.7)+2.2*t)
    return tx,ty,d,p,h
def proy(t,x,y,z,W=1080,H=1920):  # punto real -> pixel
    tx,ty,d,p,h=cam(t);sh,ch,sp,cp=math.sin(h),math.cos(h),math.sin(p),math.cos(p)
    F=(sh*sp,ch*sp,-cp);U=(sh*cp,ch*cp,sp);R=(ch,-sh,0);v=(x-tx+F[0]*d,y-ty+F[1]*d,z+F[2]*d)
    dt=lambda a:sum(i*j for i,j in zip(a,v));k=H/(2*math.tan(math.radians(20)))/dt(F);return W/2+dt(R)*k,H*.4583-dt(U)*k
def G(t):
    d=cam(t)[2];x=(math.log(5200)-math.log(d))/(math.log(5200)-math.log(1500));return q(x)
def linea(i):
    t=i/FPS;a=cam(t-.18/FPS if i else 0);b=cam(t+.18/FPS)
    return f"{i} "+' '.join(f'{v:.6f}' for v in a+b)+f" {round(G(t),4)} 3200"
if __name__=='__main__':
    ids=eval(sys.argv[1]);open(sys.argv[2],'w').write('\n'.join(map(linea,ids))+'\n')
