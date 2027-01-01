# La linea de tiempo de LA HISTORIA 10 y el que filma. python pelicula.py foto T1 T2 ... | filma DESDE HASTA CARPETA
import sys
sys.path.insert(0,'C:/PROYECTO/motor/v10')
from escenas import *
import os,time
import esc2

def esc(n):
    return esc2.CL[n]()

class Tarde:
    "arma la escena hasta que toca y la suelta despues"
    def __init__(s,f):
        s.f,s.o=f,None
    def da(s,t,dur):
        if s.o is None:
            s.o=s.f()
        return s.o.da(t,dur)

L=lambda f:Tarde(f)
si=lambda n:L(lambda:Signo(n))
E=[(0,'ojo',L(lambda:tm('ojo',rel=.03,zoom=(1.0,1.42)))),(6,'2026',d9(1.6,.80,sat=1.7,luz2=1.35)),(17,'capricornio',si('capricornio')),(24,'punto',d9(13.8,1.,sat=1.3,luz2=1.35)),(48,'galaxia',L(Galaxia)),
(60,'acuario',si('acuario')),(67,'solar',L(Solar)),
(120,'piscis',si('piscis')),(127,'tierra',L(TierraSola)),(136,'mar',L(lambda:tm('mar',rel=.03,zoom=(1.03,1.0)))),(153,'calle',L(lambda:tm('calle'))),(162,'palmera',L(lambda:tm('palmera'))),(171,'casas',L(lambda:tm('casas'))),
(180,'aries',si('aries')),(187,'manos',d9(56.2,.75)),(196,'huella',d9(66.3,.9)),(206,'fuego',d9(75.0,.85)),(215,'piramide',L(lambda:esc('piramide'))),(220,'barco',L(lambda:esc('barco'))),(225.5,'ciudad',L(lambda:esc('ciudad'))),(230.5,'cohete',L(lambda:esc('cohete'))),(235.5,'abrazo',L(lambda:esc('abrazo'))),
(240,'tauro',si('tauro')),(247,'flores',L(lambda:tm('flores'))),(253,'tenis',L(lambda:tm('tenis'))),(262,'puesto',L(lambda:tm('puesto'))),(271,'calandria',L(lambda:tm('calandria'))),(280,'seto',L(lambda:tm('seto'))),(290,'copa',L(lambda:tm('copa'))),
(300,'geminis',si('geminis')),(307,'perritos',L(lambda:tm('perritos'))),(318,'blanco',L(lambda:tm('blanco'))),(324,'sombra',L(lambda:tm('sombra'))),(330,'rojo',L(lambda:tm('rojo'))),(339,'saludo',d9(240.6,.98)),
(360,'cancer',si('cancer')),(367,'arbol',L(lambda:tm('arbol'))),(376,'palmas',L(lambda:tm('palmas'))),(385,'silla',L(lambda:tm('silla'))),(394,'lupe1',L(lambda:tm('lupe1'))),(402.5,'lupe2',L(lambda:tm('lupe2'))),(411,'lupe3',L(lambda:tm('lupe3'))),
(420,'leo',si('leo')),(427,'sol',L(lambda:tm('sol'))),(437,'tarde',L(lambda:tm('tarde'))),(449,'ojo2',L(lambda:tm('ojo',rel=.03,zoom=(1.0,1.25)))),(462,'universo',d9(271.5,.62,sat=1.12,luz2=1.35)),
(480,'virgo',si('virgo')),(487,'ovulo',L(lambda:esc('ovulo'))),(496,'celulas',L(lambda:esc('celulas'))),(512,'blasto',L(lambda:esc('blasto'))),(517.5,'embrion',L(lambda:esc('embrion'))),(523,'feto',L(lambda:esc('feto'))),(531,'nacido',L(lambda:esc('nacido'))),
(540,'libra',si('libra')),(547,'mano',d9(286.0,1.17)),
(600,'escorpion',si('escorpion')),(607,'rasgadura',d9(350.0,.95,sat=1.2,luz2=1.35)),
(660,'sagitario',si('sagitario')),(667,'calle2',L(lambda:tm('cables'))),(673,'mar2',L(lambda:tm('mar',t0=9.5,rel=.03,zoom=(1.0,1.04)))),(679.5,'tierra2',L(TierraSola)),(686,'rueda',L(Rueda)),(720,'2027',d9(415.8,1.,sat=1.2,luz2=1.12)),(784,'fin',None)]
E=[e for e in E if e[2]]
INI=[e[0] for e in E]+[784]
TR=3.0
TI_=next((k for k,e in enumerate(E) if e[1]=='tierra'),None)
LZ=Lienzo()
FO=fondo()
P9={e[1] for e in E if isinstance(e[2],Toma) and e[2].v.f==H9}
SG=set(S12)
yy,xx=torch.meshgrid(torch.linspace(1,-1,720,device=D),torch.linspace(-1.7778,1.7778,1280,device=D),indexing='ij')

def oro(t,nom,m):
    a=1. if nom not in P9 and nom not in('solar','ojo','ojo2') else 0.
    return a

ULT_=[-1]

def suelta(i):
    "al pasar de escena se sueltan las de atras: sin esto se llena la tarjeta (6 GB) y todo se congela"
    if i==ULT_[0]:
        return
    ULT_[0]=i
    for j in range(i-1):
        q=E[j][2]
        r=getattr(q,'o',None)
        v=getattr(r if r is not None else q,'v',None)
        if v is not None and getattr(v,'p',None):
            v.p.kill()
            v.p.wait()
            v.p=None
        if r is not None:
            q.o=None
    torch.cuda.empty_cache()

def cuadro(t):
    i=max(k for k in range(len(E)) if INI[k]-TR/2<=t) if t>=0 else 0
    m=(t-(INI[i]-TR/2))/TR if i else 1.
    s0,nb,B_=E[i]
    suelta(i)
    db=INI[i+1]-s0
    xb=B_.da(t-s0,db)
    if m<1:
        sa,na,A_=E[i-1]
        xa=A_.da(t-sa,INI[i]-sa)
        f=sua(m*1.55-R1*.55)
        w=torch.sin(f*math.pi)
        an=R3*6.283+t*.25
        x=xa[0]+(xb[0]-xa[0])*f+w*(.05+.20*R2)*an.cos()
        y=xa[1]+(xb[1]-xa[1])*f+w*(.05+.20*R2)*an.sin()
        c=xa[2]+(xb[2]-xa[2])*f[:,None]
        z=xa[3]+(xb[3]-xa[3])*f
        o=xa[4]+(xb[4]-xa[4])*f
    else:
        x,y,c,z,o=xb
        na=nb
    b,a,l=LZ.pinta(x,y,c.clamp(0,6),z,o)
    dx,dy=.10*math.sin(t*.021),.05*math.cos(t*.017)
    g=torch.stack([xx/1.7778*.86+dx,-(yy*.86+dy)],-1)[None]
    fo=Fn.grid_sample(FO[None],g,align_corners=False,padding_mode='border')[0]
    if m<1:
        # freno de luz: al juntarse los puntos nunca se hace una mancha blanca
        w=math.sin(math.pi*min(1,max(0,m)))**.5
        q=Fn.avg_pool2d(l[None],8)[0]
        q=LZ.borra(q.mean(0,keepdim=True),5.)
        q=Fn.interpolate(q[None],size=(720,1280),mode='bilinear',align_corners=False)[0]
        l=l/(1+w*1.9*(q-.20).clamp_min(0)/.46)
    # donde la escena de la 9 ya es puntos se usa su cuadro entero, para que no pierda filo
    dirb=sua((t-s0-1.5)/.8)*sua((INI[i+1]-TR/2-t)/.8+0.) if isinstance(B_,Toma) and nb in P9 else 0.
    im=fo*(1-a)+b*a
    if dirb>0:
        Z=B_.I
        im2=1-(1-Z)*(1-fo*(1-(Z.max(0,keepdim=True).values*6).clamp(0,1))) if B_.negro else Z
        im=im+(im2-im)*dirb
    l=l*(1-dirb*(1 if nb in P9 else 0))
    br=LZ.borra(Fn.avg_pool2d((im*a+l).clamp(0,3)[None],8)[0],3.2)
    br=Fn.interpolate(br[None],size=(720,1280),mode='bicubic',align_corners=False)[0].clamp_min(0)
    k0,k1=oro(t,na,m),oro(t,nb,m)
    av=k0+(k1-k0)*sua(m) if m<1 else k1
    if nb not in P9 or m<1:
        l=l+br*.16
    im=1-(1-im.clamp(0,1))*torch.exp(-1.15*l)
    kh=sua((t-1.)/3.6)
    if t<9:
        av=max(av,sua((t-.9)/1.3)*(1-sua((t-7)/2)))  # el gancho: un reflejo dorado cruza el ojo y cae en la pupila
    if av>.01:
        ox,oy=.62*math.sin(t*.137)+.22*math.sin(t*.061+1),.10+.30*math.sin(t*.113+2)+.10*math.sin(t*.27)
        te=E[TI_][2].o if TI_ is not None else None
        kk=(sua((t-128.0)/3)*sua((138.0-t)/3) if te is not None and hasattr(te,'oro') else 0.)
        ox,oy=(ox+(te.oro[0]-ox)*kk,oy+(te.oro[1]-oy)*kk) if kk>0 else (ox,oy)
        ox,oy=(-.62+.62*kh,.26*(1-kh)+.10*math.sin(kh*math.pi)) if t<9 else (ox,oy)
        r=((xx-ox)**2+(yy-oy)**2).sqrt()
        lat=1+.05*math.sin(t*2.1)
        h=(T([1.,.70,.26])[:,None,None]*(torch.exp(-(r/.040)**2)*.85+torch.exp(-r*11)*.30+torch.exp(-r*3.4)*.06)+T([1.,.95,.82])[:,None,None]*(1-(r-.010)/.010).clamp(0,1))*av*lat
        im=1-(1-im)*(1-h.clamp(0,1))
    lu=sua(t/2.5) if t<2.5 else 1.
    return im

def a8(im):
    return (im.clamp(0,1).permute(1,2,0)*255+torch.rand(720,1280,1,device=D)*.9).clamp(0,255).byte().cpu().numpy()

if __name__=='__main__':
    if sys.argv[1]=='foto':
        sal=sys.argv[2]
        R=[]
        for t in map(float,sys.argv[3:]):
            q=time.time()
            a=cuadro(t)
            torch.cuda.synchronize()
            a=a8(a)[:,:,::-1]
            q=time.time()-q
            a=np.ascontiguousarray(cv2.resize(a,(640,360),interpolation=3))
            cv2.putText(a,f'{t:g}',(8,24),0,.7,(0,255,255),2)
            R.append(a)
            print(t,round(q*1000),'ms',flush=True)
        while len(R)%3:
            R.append(R[0]*0)
        cv2.imwrite(sal,np.vstack([np.hstack(R[k:k+3]) for k in range(0,len(R),3)]),[1,90])
        t=float(sys.argv[3])
        cuadro(t)
        q=time.time()
        [cuadro(t+j/24) for j in range(24)]
        torch.cuda.synchronize()
        print('velocidad',round(24/(time.time()-q),1),'cuadros/s; memoria',round(torch.cuda.max_memory_allocated()/1e9,2))
    else:
        a,b,o=float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
        os.makedirs(o,exist_ok=True)
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','24','-i','-','-an','-c:v','h264_nvenc','-preset','p5','-tune','hq','-rc','constqp','-qp','15','-bf','0','-g','2000','-pix_fmt','yuv420p',o+'/parte.mp4'],stdin=subprocess.PIPE)
        n=0
        for i in range(round(a*24),round(b*24)):
            while os.path.exists('C:/PROYECTO/_EN-PAUSA.txt'):
                time.sleep(5)  # pausa de la persona que dirige
            p.stdin.write(a8(cuadro(i/24)).tobytes())
            n+=1
            if n%24==0:
                open(o+'/hechos.txt','w').write(str(n))
        p.stdin.close()
        p.wait()
        open(o+'/hechos.txt','w').write(str(n))
        print('listo',o,n)
