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
    k=viaje(t/4.3);D0,D1=27000,345
    d=math.exp(math.log(D0)*(1-k)+math.log(D1)*k)*(1-.022*t)
    g=max(0,(d-D1)/(D0-D1));tx,ty=2300*g,-2600*g
    p=math.radians(61)*q((t-1.2)/3.3);h=math.radians(24*q((t-.8)/3.7)+2.2*t)
    return tx,ty,d,p,h
def G(t):
    d=cam(t)[2];x=(math.log(9000)-math.log(d))/(math.log(9000)-math.log(1300));return q(x)
def linea(i):
    t=i/FPS;a=cam(t-.18/FPS if i else 0);b=cam(t+.18/FPS)
    return f"{i} "+' '.join(f'{v:.6f}' for v in a+b)+f" {round(G(t),4)} 3200"
if __name__=='__main__':
    ids=eval(sys.argv[1]);open(sys.argv[2],'w').write('\n'.join(map(linea,ids))+'\n')
