# Motor de LA HISTORIA 10: puntos directo en la tarjeta. Cada escena da puntos (lugar, color, tamano, opaco); entre una y otra los mismos puntos vuelan.
import sys
sys.path.insert(0,"C:/PROYECTO/motor/diez")
from nubes import *
from nubes import _h
import cv2,json,subprocess,torch.nn.functional as Fn
B='C:/PROYECTO/motor/'
FPS=24
TOT=809
sua=lambda x:(lambda q:q*q*q*(q*(q*6-15)+10))(x.clamp(0,1) if torch.is_tensor(x) else min(1,max(0,x)))

def K(t,*p):
    i=0
    while i<len(p)-2 and t>p[i+1][0]:
        i+=1
    a,b=p[i],p[i+1]
    u=sua((t-a[0])/(b[0]-a[0]))
    return a[1]+(b[1]-a[1])*u

class Lienzo:
    "junta puntos: niveles por tamano; opacos se promedian, los de luz se suman"
    def __init__(s,W=1280,H=720):
        s.W,s.H=W,H
        s.e=H/720
        s.niv=[(2,.95),(1,1.5),(2.001,3.2),(4.001,7.),(8.001,15.)]
    def nucleo(s,sg,c):
        r=max(1,int(3*sg+.5))
        x=torch.arange(-r,r+1,device=D).float()
        k=torch.exp(-x*x/(2*sg*sg))
        k=k/k.sum()
        return k,r
    def borra(s,A,sg):
        k,r=s.nucleo(sg,0)
        c=A.shape[0]
        A=A[None]
        A=Fn.conv2d(Fn.pad(A,(r,r,0,0),mode='replicate'),k.view(1,1,1,-1).expand(c,1,1,-1),groups=c)
        A=Fn.conv2d(Fn.pad(A,(0,0,r,r),mode='replicate'),k.view(1,1,-1,1).expand(c,1,-1,1),groups=c)
        return A[0]
    def pinta(s,x,y,c,z,o):
        "x,y en pantalla (-1.78..1.78, -1..1); c color [N,3]; z tamano en px a 720; o opaco 0..1. Regresa base, tapa, luz"
        W,H=s.W,s.H
        base=torch.zeros(3,H,W,device=D)
        tapa=torch.zeros(1,H,W,device=D)
        luz=torch.zeros(3,H,W,device=D)
        lim=[0,1.25,2.3,5.,11.,1e9]
        X=(x*H/2+W/2)
        Y=(H/2-y*H/2)
        ok=(X>-20)&(X<W+20)&(Y>-20)&(Y<H+20)&(z>.02)
        for j,(f,sg0) in enumerate(s.niv):
            m=ok&(z>=lim[j])&(z<lim[j+1])
            if not bool(m.any()):
                continue
            es=2. if j==0 else 1. if j==1 else 1/round(f)
            w,h=int(W*es),int(H*es)
            sg=(.80 if j==0 else sg0)*s.e*es
            px,py=X[m]*es-.5,Y[m]*es-.5
            x0,y0=px.floor(),py.floor()
            fx,fy=px-x0,py-y0
            zz=z[m]
            oo=o[m]
            A=torch.zeros(h*w,7,device=D)
            q=torch.cat([c[m]*oo[:,None],oo[:,None],c[m]*(1-oo)[:,None]],1)*((zz/(.80 if j==0 else sg0)).clamp(.15,3)**2)[:,None]
            for dx in(0,1):
                for dy in(0,1):
                    u,v=x0+dx,y0+dy
                    g=(u>=0)&(u<w)&(v>=0)&(v<h)
                    k=(fx if dx else 1-fx)*(fy if dy else 1-fy)
                    A.index_add_(0,(v*w+u)[g].long(),q[g]*k[g][:,None])
            A=s.borra(A.T.reshape(7,h,w),max(sg,.5))*(2*math.pi*max(sg,.5)**2)
            if es!=1:
                A=Fn.interpolate(A[None],size=(H,W),mode='area' if es>1 else 'bicubic',**({} if es>1 else dict(align_corners=False)))[0].clamp_min(0)
            base+=A[:3]
            tapa+=A[3:4]
            luz+=A[4:]
        return base/tapa.clamp_min(1e-4),(tapa*1.25).clamp(0,1),luz

def fondo(W=1920,H=1080):
    "cielo profundo de colores, una vez; luego solo se desliza"
    f=B+'v10/fondo.pt'
    import os
    if os.path.exists(f):
        return torch.load(f).to(D)
    y,x=torch.meshgrid(torch.linspace(1.2,-1.2,H,device=D),torch.linspace(-2.13,2.13,W,device=D),indexing='ij')
    p=torch.stack([x,y,x*0],-1).reshape(-1,3)
    n=lambda a,b,o:en_lotes(lambda q:fbm(q*a+b,o),p).reshape(H,W)
    w=n(.7,3,5)
    v=n(.55,11,4)
    u=n(1.6,23,5)
    A=torch.zeros(3,H,W,device=D)+T([.026,.040,.110])[:,None,None]
    A+=(((w-.36)*2.4).clamp(0,1)**1.5*(.4+v))[None]*T([.34,.10,.52])[:,None,None]*.85
    A+=(((v-.42)*2.3).clamp(0,1)**1.4*(.5+u*.8))[None]*T([.03,.26,.42])[:,None,None]*.70
    A+=(((u-.52)*2.6).clamp(0,1)**2)[None]*T([.55,.22,.20])[:,None,None]*.20
    r=np.random.default_rng(70)
    S=np.zeros((H,W,3),np.float32)
    for _ in range(4200):
        b=r.random()**6*1.2+.10
        cv2.circle(S,(int(r.random()*W*16),int(r.random()*H*16)),int((.5+.9*b)*16),(float(b*.88),float(b*.95),float(b)),-1,cv2.LINE_AA,4)
    A+=T(S).permute(2,0,1)*.8
    torch.save(A.cpu(),f)
    return A

HWA=['-hwaccel','d3d11va','-hwaccel_device','1']  # la tarjeta integrada abre los videos

class Video:
    "lee un mp4 en orden o a saltos, a la tarjeta"
    def __init__(s,f,t0=0,W=1280,H=720):
        s.f,s.t0,s.p,s.i,s.W,s.H=f,t0,None,-1,W,H
    def abre(s,i):
        if s.p:
            s.p.kill()
        s.p=subprocess.Popen(['ffmpeg','-v','error',*HWA,'-ss',f'{s.t0+i/FPS:.4f}','-i',s.f,'-an','-vf',f'fps={FPS},scale={s.W}:{s.H}','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,bufsize=s.W*s.H*6)
        s.i=i-1
    def lee(s,t):
        i=max(0,int(round(t*FPS)))
        if i==s.i:
            return s.c
        if s.p is None or i<s.i or i>s.i+60:
            s.abre(i)
        while s.i<i:
            b=s.p.stdout.read(s.W*s.H*3)
            if len(b)<s.W*s.H*3:
                break
            s.i+=1
            d=b
        try:
            s.c=torch.frombuffer(bytearray(d),dtype=torch.uint8).to(D).reshape(s.H,s.W,3).permute(2,0,1).float()/255
        except UnboundLocalError:
            pass
        s.i=i
        return s.c

N=620000
k_=torch.arange(N,device=D).double()+.5
UV=torch.stack([(k_*.7548776662466927)%1,(k_*.5698402909980532)%1],1).float()
R1,R2,R3,R4=[uni(N) for _ in range(4)]
XB,YB=(UV[:,0]*2-1)*1.7778,1-UV[:,1]*2

class Toma:
    "imagen real hecha puntos, con relieve"
    def __init__(s,f,t0=0,vel=1.,luz=1.,rel=.05,directo=True,zoom=(1.0,1.05),negro=False):
        s.v=Video(f,t0)
        s.vel,s.luz,s.rel,s.directo,s.zoom,s.negro=vel,luz,rel,directo,zoom,negro
    def da(s,t,dur):
        I=(s.v.lee(max(t,0)*s.vel)*s.luz)
        s.I=I
        g=(UV*2-1).view(1,1,-1,2)
        c=Fn.grid_sample(I[None],g,align_corners=False,padding_mode='border')[0,:,0].T
        L=Fn.interpolate(I.mean(0)[None,None],size=(45,80),mode='area')
        l=Fn.grid_sample(L,g,align_corners=False,padding_mode='border')[0,0,0]-.45
        z=1.
        u=min(1,max(0,t/max(dur,1e-3)))
        zz=s.zoom[0]+(s.zoom[1]-s.zoom[0])*u
        s.zz=zz
        x=XB*zz+l*s.rel*math.sin(t*.21)
        y=YB*zz+l*s.rel*.6*math.cos(t*.17)
        o=(c.max(1).values*9-.12).clamp(0,1) if s.negro else torch.ones(N,device=D)
        return x,y,c,torch.full((N,),1.0*zz,device=D),o

def nube(n):
    a=np.fromfile(B+f'web/nube/{n}.bin',np.uint8)
    return a
