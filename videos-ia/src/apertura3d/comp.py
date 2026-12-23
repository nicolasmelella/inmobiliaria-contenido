"""Une render, pin, textos y transición a la foto propia. comp.py W H dir_cuadros salida.mp4 [ids]"""
import os,sys,math,subprocess,numpy as np,skia
from cam import proy
TIT=str(__import__('pathlib').Path(__file__).resolve().parent/'fuentes/BarlowCondensed-700.ttf')
from multiprocessing import Pool
from PIL import Image,ImageOps
W,H=1080,1920;w,h=int(sys.argv[1]),int(sys.argv[2]);SRC=sys.argv[3]
K=str(__import__('pathlib').Path(__file__).resolve().parents[2])+'/';M=K+'marcas/proyecto-dos/';FPS=30;DUR=7.0
T_PIN,T_TXT,T_REV=4.75,4.55,5.65;PY=880;FAC=os.environ.get('FACHADA');T_REV=5.15 if FAC else T_REV;AZUL,CEL,BL=0xFF27529E,0xFF3DAAD2,0xFFFFFFFF
cl=lambda x:max(0.,min(1.,x))
def su(x):x=cl(x);return x*x*x*(x*(6*x-15)+10)
sale=lambda x:1-(1-cl(x))**4
argb=lambda c,a:(int(255*cl(a))<<24)|(c&0xFFFFFF)
def F(p,s):f=skia.Font(skia.Typeface.MakeFromFile(M+f'fonts/Poppins-{p}.ttf'),s);f.setSubpixel(True);return f
def img(im):return skia.Image.fromarray(np.asarray(im.convert('RGBA')).copy())
def init():
    global FOTO,LOGO,FACH,EXT,INT
    EXT,INT=img(Image.open('ext.png')),img(Image.open('int.png'))
    FACH=img(Image.open(FAC)) if FAC else None
    im=ImageOps.exif_transpose(Image.open(K+'output/p2-mudanza/fotos/164728.jpg'));q=int(im.height*9/16);x=int((im.width-q)*.27);FOTO=img(im.crop((x,0,x+q,im.height)).resize((1296,2304),Image.LANCZOS))
    l=Image.open(M+'logo_simbolo.png').convert('RGBA');LOGO=img(l.crop(l.getbbox()))
def tx(c,s,y,f,a,esp=0,col=BL,som=True):
    an=[f.measureText(k)+esp for k in s];x0=W/2-(sum(an)-esp)/2
    for paso in((1,0) if som else(0,)):
        x=x0;p=skia.Paint(AntiAlias=True,Color=argb(0xFF0A1A38,a*.55) if paso else argb(col,a))
        if paso:p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,9))
        if esp:
            for k,q in zip(s,an):c.drawString(k,x,y+2*paso,f,p);x+=q
        else:c.drawString(s,x,y+2*paso,f,p)
def caja(t,s0,s1,c0,c1,z0,z1):  # contorno en pantalla de un volumen de la cuadra
    P=sorted(proy(t,-6+.617*a+.787*b,10.6-.787*a+.617*b,z) for a in(s0,s1) for b in(c0,c1) for z in(z0,z1));C=[]
    for Q in(P,P[::-1]):
        m=[]
        for q in Q:
            while len(m)>1 and (m[-1][0]-m[-2][0])*(q[1]-m[-2][1])-(m[-1][1]-m[-2][1])*(q[0]-m[-2][0])<=0:m.pop()
            m.append(q)
        C+=m[:-1]
    p=skia.Path();p.addPoly([skia.Point(*q) for q in C],True);return p
def silueta559(t):  # parte visible del 559: tapa las letras que tiene detrás
    o=skia.Op(caja(t,0,17.6,-.1,24,0,31.4),caja(t,1.6,16,1.2,5,31,32.8),skia.kUnion_PathOp)
    return skia.Op(o,caja(t,21.4,29.9,-1.3,24,0,46),skia.kDifference_PathOp)
def titulo(c,t,m='LAS CAÑITAS',T0=2.0,T1=4.5):
    # barrio en grande, dentro de la escena: cae letra por letra detrás del edificio y se va antes del pin
    if not T0<t<T1+.35:return
    f=skia.Font(skia.Typeface.MakeFromFile(TIT),300);f.setSubpixel(True);f.setSize(300*(985-3*len(m))/f.measureText(m));an=[f.measureText(k)+3 for k in m]
    x=W/2-(sum(an)-3)/2;sil=silueta559(t);base=sil.getBounds().top()+34;fin=1-su((t-T1)/.32);v=su((t-T0)/.6)*fin
    c.saveLayer(None,None)
    for y0,y1,a0,a1 in((base-560,base-60,0,.34*v),(base-60,base+420,.34*v,0)):c.drawRect(skia.Rect(0,y0,W,y1),LIN(y0,y1,a0,a1,0xFF0A1A38))
    for k,(l,a) in enumerate(zip(m,an)):
        q=(t-T0-.035*k)/.45
        if q>0 and l!=' ':
            e=sale(q);y=base-150*(1-e);al=cl(q*2.6)*fin;b=16*(1-e)
            for col,o,dy,r in((0xFF0A1A38,.42,5,13),(BL,1,0,0)):
                p=skia.Paint(AntiAlias=True,Color=argb(col,al*o));r=max(r,b)
                if r>.4:p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,r))
                c.drawString(l,x,y+dy,f,p)
        x+=a
    c.drawPath(sil,skia.Paint(AntiAlias=True,BlendMode=skia.BlendMode.kClear));c.restore()
LIN=lambda y0,y1,a0,a1,col:skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(0,y0),skia.Point(0,y1)],[argb(col,a0),argb(col,a1)]))
SM=skia.SamplingOptions(skia.CubicResampler.Mitchell())
def ventana(u):
    # recorte sobre la captura (ancho 923): evita los botones de la app y a la persona que pasa
    b=1526-106*su(u/.55);w=362+(682-362)*su((u-.2)/.8);return 465-w/2,b-w*16/9,465+w/2,b
def cuadro(i):
    t=i/FPS;s=skia.Surface(W,H);c=s.getCanvas();q=(t-T_REV)/.95;c.clear(0xFF000000)
    PX,PY=proy(t,3.9,7.3,33.5);GX,GY=proy(t,-1,1.6,0)
    A=lambda col,**k:skia.Paint(AntiAlias=True,Color=col,**k)
    if q<.85:
        im=Image.open(f'{SRC}/{i:04d}.png').convert('RGBA');im=im if im.size==(W,H) else im.resize((W,H),Image.LANCZOS)
        c.drawImage(img(im),0,0)
        a=1-su((t-1.25)/.6);b=a*.42
        if a>0:c.drawRect(skia.Rect(0,0,W,900),LIN(250,900,b,0,0xFF0A1A38));tx(c,'BUENOS AIRES',480,F('SemiBold',70),a,16)
        titulo(c,t)
        v=su((t-T_TXT+.3)/.7);c.drawRect(skia.Rect(0,980,W,H),LIN(980,1300,0,.62*v,0xFF14305F))
        k=cl((t-T_PIN)/.5)
        if k>0:
            y=PY-(1-(1-(1-k)**3))*520+(math.sin(cl((t-T_PIN-.5)/.4)*math.pi)*-10 if k==1 else 0);al=cl(k*3)
            for d in(0,.75):
                u=(t-T_PIN-.45-d)/1.4
                if 0<u<1:rr=26+210*sale(u);c.drawOval(skia.Rect(GX-rr,GY-rr*.42,GX+rr,GY+rr*.42),A(argb(BL,.9*(1-u)),Style=skia.Paint.kStroke_Style,StrokeWidth=5))
            c.drawOval(skia.Rect(PX-30*k,PY-7,PX+30*k,PY+9),A(argb(0xFF000000,.5*k),MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,9)))
            R=88;cy=y-R*1.72;p=skia.Path();an=math.degrees(math.acos(R/(y-cy)));p.arcTo(skia.Rect(PX-R,cy-R,PX+R,cy+R),90+an,360-2*an,True);p.lineTo(PX,y);p.close()
            c.drawPath(p,A(argb(0xFF06122A,.45*al),MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,16)))
            c.drawPath(p,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([skia.Point(PX-R,cy-R),skia.Point(PX+R,y)],[argb(CEL,al),argb(AZUL,al)],[0,.62])))
            c.drawPath(p,A(argb(BL,al),Style=skia.Paint.kStroke_Style,StrokeWidth=5))
            z=88;ww=z*LOGO.width()/LOGO.height();c.drawImageRect(LOGO,skia.Rect(PX-ww/2,cy-z/2,PX+ww/2,cy+z/2),SM,skia.Paint(AntiAlias=True,Alphaf=al))
        for j,(m,f,y,e) in enumerate((('Av. Luis María Campos 559',F('SemiBold',70),1290,0),('LAS CAÑITAS  ·  BUENOS AIRES',F('Medium',31),1364,5))):
            u=sale((t-T_TXT-.15*j)/.7)
            if t>T_TXT+.15*j:tx(c,m,y+28*(1-u),f,u,e)
        c.drawRect(skia.Rect(0,1200,W,H),LIN(1200,H,0,.34*(1-v),0xFF0A1A38))
        tx(c,'© OpenStreetMap · Contiene datos Copernicus Sentinel 2025 modificados',1532,F('Regular',22),.92)
        tx(c,'Edificios y arbolado: Gobierno de la Ciudad de Buenos Aires, CC BY 2.5 AR',1564,F('Regular',22),.92)
    if q>0:
        o=skia.Path();o.addCircle(PX+(W/2-PX)*su(q),(PY-151)+(960-PY+151)*su(q),1650*su(q)**1.15);c.save();c.clipPath(o,skia.ClipOp.kIntersect,True)
        
        if FAC:  # de la puerta con el número hacia arriba, hasta ver la fachada
            x0,y0,x1,y1=ventana(cl((t-T_REV-.55)/(DUR-T_REV-.55)));e=FACH.width()/923
            c.drawImageRect(FACH,skia.Rect(x0*e,y0*e,x1*e,y1*e),skia.Rect(0,0,W,H),SM)
            c.drawRect(skia.Rect(0,1500,W,H),LIN(1500,H,0,.55,0xFF0A1A38));tx(c,'USO INTERNO  ·  Imagen: Google Street View, oct. 2025, © 2026 Google',1745,F('Regular',24),su((t-T_REV-.5)/.4))
        else:
            
            # la cámara avanza hacia el ventanal: el marco se acerca más rápido que el paisaje
            m=(t-T_REV)/(DUR-T_REV);v=1-(1-cl(m))**1.45
            for im,z,dx in((EXT,1.045+.105*v,0),(INT,1.02+.155*v,0)):
                a,b=W*z,H*z;cx,cy=.47,.42;x0=(W-a)*cx;c.drawImageRect(im,skia.Rect(x0,(H-b)*cy,x0+a,(H-b)*cy+b),SM)
            g=su((t-T_REV-.25)/.5);c.drawRect(skia.Rect(0,1180,W,H),LIN(1180,1500,0,.50*g,0xFF14305F))
            tx(c,'Av. Luis María Campos 559',1500,F('SemiBold',70),g);tx(c,'LAS CAÑITAS  ·  BUENOS AIRES',1574,F('Medium',31),g,5)
        c.restore()
        if q<1:c.drawPath(o,A(argb(BL,1-q*.6),Style=skia.Paint.kStroke_Style,StrokeWidth=10))
    # grano fino, para unir el 3D con la foto
    return grano(s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[:,:,:3],i)
def grano(x,i):
    n=np.random.default_rng(i).normal(0,2.1,(H,W,1)).astype('f4');return np.clip(x+n+.5,0,255).astype('uint8').tobytes()
if __name__=='__main__':
    ids=eval(sys.argv[5]) if len(sys.argv)>5 else range(round(DUR*FPS))
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-crf','14','-preset','slow','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',sys.argv[4]],stdin=subprocess.PIPE)
    with Pool(4,init) as P:
        for b in P.imap(cuadro,ids,2):p.stdin.write(b)
    p.stdin.close();p.wait()
