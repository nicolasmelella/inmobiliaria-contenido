"""Une render, pin, textos y transición a la foto propia. comp.py W H dir_cuadros salida.mp4 [ids]"""
import os,sys,math,subprocess,numpy as np,skia
from cam import proy
from multiprocessing import Pool
from PIL import Image,ImageOps
W,H=1080,1920;w,h=int(sys.argv[1]),int(sys.argv[2]);SRC=sys.argv[3]
K=str(__import__('pathlib').Path(__file__).resolve().parents[2])+'/';M=K+'marcas/proyecto-dos/';FPS=30;DUR=7.0
T_PIN,T_TXT,T_REV=3.7,4.05,5.2;PY=880;FAC=os.environ.get('FACHADA');T_REV=5.15 if FAC else T_REV;AZUL,CEL,BL=0xFF27529E,0xFF3DAAD2,0xFFFFFFFF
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
        a=su((t-2.55)/.4)*(1-su((t-T_PIN+.05)/.35))
        if a>0:tx(c,'Las Cañitas',1130,F('SemiBold',84),a)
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
