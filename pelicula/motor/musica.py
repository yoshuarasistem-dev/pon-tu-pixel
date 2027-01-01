# Musica de LA HISTORIA 10. Una sola melodia; cada mes la canta con otros instrumentos. Sin voces, sin archivos: todo por cuentas. python musica.py MES(0-13) | junta
import sys
sys.path.insert(0,'C:/PROYECTO/motor')
import numpy as np,os,json
from scipy.signal import lfilter,butter,sosfilt,fftconvolve
import anio_wav as AW
from anio_wav import Mesa,s5,hz
F=44100
O='C:/PROYECTO/motor/v10/musica/'
os.makedirs(O,exist_ok=True)
MO=dict(mayor=[0,2,4,5,7,9,11],lidio=[0,2,4,6,7,9,11],mixo=[0,2,4,5,7,9,10],dorico=[0,2,3,5,7,9,10],menor=[0,2,3,5,7,8,10])
g=lambda ton,modo,d:ton+12*((d-1)//7)+MO[modo][(d-1)%7]
TEMA=[[(3,1),(5,1),(8,2)],[(10,1.5),(9,.5),(8,2)],[(8,1),(9,.5),(8,.5),(6,2)],[(5,1),(6,.5),(7,.5),(9,2)],[(10,1),(12,1),(10,2)],[(9,1),(10,.5),(9,.5),(8,2)],[(6,1),(8,1),(9,1),(8,1)],[(7,.5),(5,.5),(7,1),(8,2)]]
AC=[1,6,4,5,1,3,4,5]  # grado de cada compas del tema
TEMB=[[(8,1.5),(7,.5),(6,2)],[(6,1),(8,1),(10,2)],[(12,1),(10,1),(8,1),(10,1)],[(9,3),(5,1)]]
ACB=[6,4,1,5]

class Orq(Mesa):
    def __init__(s,d,sem):
        super().__init__(d)
        s.o=s.o.astype(np.float32)
        s.w=s.w.astype(np.float32)
        s.r=np.random.default_rng(sem)
        s.C={}
    def h(s,a=.012):
        return float(s.r.normal(0,a))
    def piano(s,t,m,v,p=.5,d=5.,sala=.40):
        k=(round(m),round(d,1))
        if k not in s.C:
            f=hz(m)
            x=np.arange(int(d*F))/F
            y=0
            for q in range(1,15):
                fq=q*f*np.sqrt(1+.00035*q*q)
                if fq>9500:
                    break
                a=(1/q**1.18)*(1-.55*np.cos(q*np.pi/7.3)**2*.6)
                de=(.42+.20*q)*(f/262)**.55
                for det in(-.00035,.0004):
                    y=y+a*.5*np.sin(2*np.pi*fq*(1+det)*x+q)*(.72*np.exp(-x*de*1.9)+.28*np.exp(-x*de*.45))
            rn=np.random.default_rng(int(m)).standard_normal(int(.05*F))
            go=lfilter([.12],[1,-.88],rn)*np.exp(-np.arange(len(rn))/F/.009)*.16
            y[:len(go)]+=go
            s.C[k]=(y*(1-np.exp(-x/.0028))*np.clip((d-x)*1.6,0,1)).astype(np.float32)
        y=s.C[k]
        br=np.clip(v*9,.25,1)
        y=y if br>.95 else lfilter([br],[1,-(1-br)],y)
        s.pon(v*y,max(0,t+s.h()),p,sala)
    def cuerdita(s,t,m,v,p=.5,d=3.4,bri=.5,sala=.42):
        "arpa o guitarra: una cuerda pulsada de verdad (Karplus)"
        k=('k',round(m),bri)
        if k not in s.C:
            f=hz(m)
            L=F/f-.5
            n=int(L)
            fr=L-n
            e=np.random.default_rng(int(m)*7).uniform(-1,1,n)
            e=lfilter([1-bri*.75],[1,-bri*.75],e)
            x=np.zeros(int(d*F))
            x[:n]=e
            ga=.9982-.0010*max(0,(m-60)/24)
            a=np.zeros(n+3)
            a[0]=1
            a[n]=-ga*.5*(1-fr)
            a[n+1]=-ga*.5
            a[n+2]=-ga*.5*fr
            y=lfilter([1],a,x)
            y-=lfilter([.004],[1,-.996],y)
            y/=np.abs(y[:F//3]).max()+1e-6
            z=np.arange(len(y))/F
            s.C[k]=(y*np.clip((d-z)*2,0,1)*(1-np.exp(-z/.002))).astype(np.float32)
        s.pon(v*s.C[k],max(0,t+s.h(.008)),p,sala)
    def flauta(s,t,m,v,d,p=.5,vib=5.,aire=.10,sala=.55):
        x=np.arange(int(d*F))/F
        f=hz(m)*(1+.0045*np.sin(2*np.pi*vib*x+1)*np.clip((x-.35)/.6,0,1))*(1-.012*np.exp(-x/.05))
        h=2*np.pi*np.cumsum(f)/F
        e=s5(x/.14)*s5((d-x)/.30)*(1+.08*np.sin(2*np.pi*vib*x)*np.clip(x-.4,0,1))
        y=np.sin(h)+.26*np.sin(2*h+.4)+.10*np.sin(3*h)+.03*np.sin(4*h)
        n=s.r.standard_normal(len(x))
        b=butter(2,[max(200,hz(m)*.9),min(9000,hz(m)*3.2)],'band',fs=F,output='sos')
        s.pon(v*e*(y+aire*sosfilt(b,n)),max(0,t+s.h()),p,sala)
    def caja(s,t,m,v,p=.5):
        k=('c',round(m))
        if k not in s.C:
            x=np.arange(int(2.8*F))/F
            f=hz(m)
            s.C[k]=(sum(a*np.sin(2*np.pi*f*r*x)*np.exp(-x*q) for a,r,q in((1,1,1.8),(.45,3.98,4.),(.16,8.9,9.),(.10,2.01,2.4)))*(1-np.exp(-x/.0015))*np.clip((2.8-x)*2,0,1)).astype(np.float32)
        s.pon(v*s.C[k],max(0,t+s.h(.006)),p,.5)
    def bajo(s,t,m,v,d):
        x=np.arange(int(d*F))/F
        f=hz(m)
        h=2*np.pi*f*x
        s.pon(v*(np.sin(h)+.28*np.sin(2*h)+.08*np.sin(3*h))*s5(x/.05)*s5((d-x)/.5)*np.exp(-x*.22),t,.5,.12)
    def seco(s,t,v,p=.5,f=900,d=.16):
        x=np.arange(int(d*F))/F
        n=s.r.standard_normal(len(x))
        b=butter(2,[f*.7,f*1.5],'band',fs=F,output='sos')
        s.pon(v*sosfilt(b,n)*np.exp(-x/.028)*(1-np.exp(-x/.001)),max(0,t+s.h(.006)),p,.35)
    def sacu(s,t,v,p=.7):
        x=np.arange(int(.12*F))/F
        n=s.r.standard_normal(len(x))
        n=n-lfilter([.25],[1,-.75],n)
        s.pon(v*n*np.exp(-((x-.03)/.025)**2),max(0,t+s.h(.006)),p,.25)
    def acorde(s,t,ton,modo,gr,v,d,br=4,at=1.3,oct_=0,n=4,de=1.9):
        L=[g(ton,modo,gr)-12]+[g(ton,modo,gr+k) for k in(0,2,4,7,8)[:n]]
        for i,m in enumerate(L):
            m=m+12*oct_
            while m>ton+19:
                m-=12
            s.cuerda(t,m,v*(1.2 if i==0 else 1.),d,.18+.64*((i*.38)%1),at,de,br)
    def signo(s,ton,modo,v=1.):
        "la constelacion: una escala de arpa que se prende y campanas que se quedan"
        for k,d in enumerate([1,3,5,8,10,12,15,17,19,22]):
            s.cuerdita(.35+k*.16,g(ton,modo,d)-12,.10*v*(.5+.05*k),.15+.07*k,3.2,.35)
        for k,(t,d) in enumerate(((2.2,12),(3.1,15),(3.9,17),(5.1,16),(6.0,15))):
            s.campana(t,g(ton,modo,d)-(12 if ton>58 else 0),.036*v,.25+.12*k,3.4)
        s.acorde(.0,ton,modo,1,.024*v,4.6,3,1.6)
        s.acorde(3.8,ton,modo,4,.024*v,4.6,3,1.4)

def melodia(T0,TE,ton,modo,fn):
    for b,c in enumerate(TE):
        t=0
        for d,l in c:
            fn(T0+b*4+t,g(ton,modo,d),l,b,t)
            t+=l

# mes: tono, modo, fuerza
MES=[(62,'mayor',.80),(57,'lidio',.85),(53,'mayor',.95),(62,'dorico',.95),(55,'mayor',1.),(60,'mayor',.92),(64,'menor',.92),(58,'mayor',1.),(53,'mayor',.85),(62,'mayor',1.02),(59,'menor',.95),(62,'mayor',1.10)]

def mes(k):
    ton,mo,vv=MES[k]
    m=Orq(60,100+k)
    T0=8.
    V=vv
    if k>0:
        m.signo(ton,mo,V)
    ba=lambda b,gr,v=.10,d=3.8:m.bajo(b,g(ton-24 if ton>=58 else ton-12,mo,gr),v*V,d)
    comp=[(T0+4*b,gr) for b,gr in enumerate(AC)]+[(T0+32+4*b,gr) for b,gr in enumerate(ACB)]+[(56.,4)]
    def cuerdas(v,br=4,n=4,a=0,oct_=0):
        for i,(t,gr) in enumerate(comp[a:]):
            m.acorde(t-.3,ton,mo,gr,v*V*(1+.25*np.sin(i/len(comp)*np.pi)),4.9,br,1.1,oct_,n)
    def arp(fn,pas,pat,v,a=0,z=99,oc=0):
        for i,(t,gr) in enumerate(comp[a:z]):
            for j in range(int(round(4/pas))):
                q=pat[j%len(pat)]
                fn(t+j*pas,g(ton,mo,gr+q)+12*oc,v*V*(.78+.34*(j%4==0)+.10*m.h(1.)),.5+.30*np.sin(j*1.3+i))
    if k==0:
        # enero: del silencio, una nota; el punto, la linea, los colores
        for i,(t,d) in enumerate(((1.0,8),(4.6,12),(6.2,15),(9.,10),(10.4,8))):
            m.campana(t,g(ton,mo,d),.060,.3+.1*i)
        for t in range(1,24):
            m.latido(t,.10+.07*s5(t/10))
        m.acorde(5.2,ton,mo,1,.026,7,3,2.4)
        m.acorde(11.4,ton,mo,4,.026,7,3,2.)
        m.signo_=0
        for q,d in enumerate([1,3,5,8,10,12,15,17]):
            m.cuerdita(17.+q*.16,g(ton,mo,d)-12,.075,.2+.08*q,3.2,.35)
        melodia(24,TEMA,ton,mo,lambda t,n,l,b,u:(m.piano(t,n,.115*V,.46,4.5),m.campana(t,n+12,.016*V,.6,3.) if u==0 else 0))
        for b,gr in enumerate(AC):
            t=24+4*b
            [m.piano(t+j*1.,g(ton,mo,gr+q)-12,.055*V,.38,4.) for j,q in enumerate((0,4,7,4))]
            (m.acorde(t-.3,ton,mo,gr,.012+.0035*b,4.9,3+b*.3,1.2),ba(t,gr,.05+.006*b)) if b>1 else 0
        for j in range(24):
            m.campana(48+j*.5,g(ton,mo,[1,5,8,10,12,15,12,10][j%8])+12,.020*s5(j/8),(j*.37)%1,2.6)
        m.aire(47,13,.012,400,1400,.2,.8)
        for i,gr in enumerate((1,4,5)):
            m.acorde(47.6+4*i,ton,mo,gr,.034,5.4,5,1.4)
            ba(48+4*i,gr,.10)
    elif k==1:
        # febrero: planetas; arpegios que orbitan
        cuerdas(.026,4,5)
        arp(lambda t,n,v,p:m.cuerdita(t,n,v,p,3.2,.40),.5,[0,2,4,7,9,7,4,2],.062)
        [ba(t,gr,.095) for t,gr in comp]
        melodia(T0,TEMA,ton+12,mo,lambda t,n,l,b,u:m.flauta(t,n,.050*V,l*1.02+.12,.44))
        melodia(T0+32,TEMB,ton+12,mo,lambda t,n,l,b,u:(m.flauta(t,n,.050*V,l+.12,.44),m.campana(t,n+12,.018*V,.7)))
        m.aire(7,52,.010,220,900,.3,.7)
    elif k==2:
        # marzo: el mar; piano como agua
        arp(lambda t,n,v,p:m.piano(t,n,v,p,3.6),.5,[0,4,7,9,11,9,7,4],.064,oc=0)
        cuerdas(.022,4,4)
        [ba(t,gr,.10) for t,gr in comp]
        melodia(T0+8,TEMA[:7],ton+12,mo,lambda t,n,l,b,u:(m.piano(t,n+0,.120*V,.56,4.8),m.cuerda(t-.05,n,.020*V,l+.7,.6,.30,.6,5)))
        melodia(T0+36,TEMB[:3]+[TEMB[3]],ton+12,mo,lambda t,n,l,b,u:(m.piano(t,n,.115*V,.56,4.8),m.flauta(t,n+12,.018*V,l+.1,.35)))
        for i in range(4):
            m.aire(15+i*4.6,6.4,.050,500,1500,.2+.2*i,.7-.15*i,lambda u:np.sin(np.pi*u)**2.4)
    elif k==3:
        # abril: la mano en la piedra; tambor y flauta, y la humanidad crece
        cuerdas(.018,3,4)
        [ba(t,gr,.10) for t,gr in comp]
        for t in np.arange(8,59,1.):
            b=int(t-8)
            e=.35+.65*s5((t-8)/26)
            m.tambor(t,(.25 if b%4==0 else .13)*e,56 if b%4==0 else 74,.45)
            (m.tambor(t+.5,.085*e,92,.62,.5) if b%2 else 0)
            [m.seco(t+q,.055*e*(1.3 if q==.5 else .8),.68,1500) for q in(.0,.5,.75)] if t>24 else 0
            m.sacu(t+.25,.020*e,.28)
            m.sacu(t+.75,.026*e,.74)
        melodia(T0,TEMA,ton,mo,lambda t,n,l,b,u:m.flauta(t,n,.075*V,l*1.0+.10,.44,4.4,.26))
        melodia(T0+32,TEMB,ton,mo,lambda t,n,l,b,u:(m.flauta(t,n+12,.045*V,l+.1,.40,4.8,.2),m.cuerda(t-.04,n,.034*V,l+.6,.6,.25,.6,7),m.metal(t,n-12,.016*V,l+.2,.5)))
        arp(lambda t,n,v,p:m.cuerdita(t,n,v,p,2.6,.55),.5,[0,4,7,4,9,7,4,2],.050,8)
    elif k==4:
        # mayo: el barrio; guitarras, luz de manana
        for i,(t,gr) in enumerate(comp):
            ba(t,gr,.12,1.9)
            ba(t+2,gr+4 if gr<4 else gr,.085,1.8)
            for j,q in enumerate((1,1.5,2.5,3,3.5)):
                [m.cuerdita(t+q+.012*z,g(ton,mo,gr+w),.050*V*(1.15 if j in(0,3) else .8),.30+.05*z,1.9,.30) for z,w in enumerate((2,4,7))]
            for q in(.0,1.,2.,3.):
                m.sacu(t+q+.5,.024*V,.72)
            m.seco(t+1,.045*V,.42,2100)
            m.seco(t+3,.050*V,.42,2100)
            m.tambor(t,.13*V,62,.5,.6)
        melodia(T0,TEMA,ton+12,mo,lambda t,n,l,b,u:[m.cuerdita(t+q*.0,n+z,.115*V if z==0 else .055*V,.60,3.2,.18) for q,z in((0,0),(0,-3 if (n-ton)%12 in(4,11,9) else -4))])
        melodia(T0+32,TEMB,ton+12,mo,lambda t,n,l,b,u:(m.metal(t,n-0,.026*V,l*.96,.38),m.cuerdita(t,n,.090*V,.62,3.2,.18)))
        cuerdas(.017,4,4,4)
    elif k==5:
        # junio: los que caminan con nosotros; piano tierno y pellizcos
        arp(lambda t,n,v,p:m.cuerdita(t,n,v,p,1.5,.30),.5,[0,7,4,7,2,7,4,7],.050,0,99,0)
        cuerdas(.021,4,4,0)
        [ba(t,gr,.09,3.4) for t,gr in comp]
        [m.seco(t+q,.026*V,.6,1700) for t,_ in comp[2:] for q in(1,3)]
        melodia(T0,TEMA,ton+12,mo,lambda t,n,l,b,u:(m.piano(t,n,.110*V,.45,4.),m.caja(t,n+12,.020*V,.68)))
        melodia(T0+32,TEMB,ton,mo,lambda t,n,l,b,u:(m.cuerda(t-.05,n,.040*V,l+.6,.42,.28,.6,6),m.piano(t,n+12,.075*V,.55,4.)))
    elif k==6:
        # julio: silencio, una silla vacia... y llega Lupe con color
        for i,(t,gr) in enumerate(comp[:6]):
            m.acorde(t-.3,ton,mo,[1,6,3,7,4,5][i],.022*V,5.,3,1.4)
            ba(t,[1,6,3,7,4,5][i],.07)
        melodia(T0,TEMA[:6],ton,mo,lambda t,n,l,b,u:m.caja(t,n+12,.062*V,.5+.12*np.sin(t)))
        tg,mg=55,'mayor'
        for i,gr in enumerate((1,4,6,5,1,4,5)):
            t=32.+4*i
            m.acorde(t-.2,tg+12,mg,gr,.026*V,4.7,6,.7)
            [m.bajo(t+q,g(tg-12,mg,gr+w),.10*V,.95) for q,w in((0,0),(1,4),(2,7),(3,4))]
            [m.tambor(t+q,.17*V,60,.5,.6) for q in(0,2)]
            [m.seco(t+q,.070*V,.45,1900) for q in(1,3)]
            [m.sacu(t+q*.5,.024*V,.7) for q in range(8)]
            [m.cuerdita(t+j*.5,g(tg+12,mg,gr+q),.055*V,.3+.05*j,1.8,.2) for j,q in enumerate((0,2,4,7,9,7,4,2))]
        melodia(34.,[TEMA[0],TEMA[4],TEMA[1],TEMA[3],TEMB[2],TEMA[7]],tg+12,mg,lambda t,n,l,b,u:(m.metal(t,n,.036*V,l*.95,.45),m.piano(t,n+12,.070*V,.58,3.)))
    elif k==7:
        # agosto: el sol; metales calidos que amanecen
        cuerdas(.030,6,5)
        [ba(t,gr,.12) for t,gr in comp]
        arp(lambda t,n,v,p:m.piano(t,n,v,p,3.4),.5,[0,4,7,11,9,7,4,2],.050,0)
        melodia(T0,TEMA,ton,mo,lambda t,n,l,b,u:(m.metal(t,n,.042*V,l+.12,.46),m.metal(t,n-12,.016*V,l+.12,.6),m.cuerda(t-.05,n+12,.018*V,l+.7,.4,.35,.7,6)))
        melodia(T0+32,TEMB,ton+12,mo,lambda t,n,l,b,u:(m.cuerda(t-.05,n,.036*V,l+.7,.45,.30,.7,8),m.metal(t,n-12,.026*V,l+.1,.58),m.campana(t,n+12,.016*V,.7)))
        [m.tambor(t,.20*V,48,.5,1.2) for t,_ in comp[4:]]
    elif k==8:
        # septiembre: un corazon; cuna
        for t in range(8,60):
            m.latido(t,.12+.10*s5((t-20)/20)-.05*s5((t-46)/6))
        arp(lambda t,n,v,p:m.caja(t,n+12,v,p),1.,[0,4,7,4],.034)
        cuerdas(.020,3,4,1)
        [ba(t,gr,.08) for t,gr in comp]
        melodia(T0+8,TEMA[:6],ton+12,mo,lambda t,n,l,b,u:m.piano(t,n,.100*V,.48,5.))
        melodia(40,TEMB,ton+12,mo,lambda t,n,l,b,u:(m.piano(t,n,.105*V,.48,5.),m.flauta(t,n,.030*V,l+.15,.58,4.6,.14)))
        m.aire(8,30,.012,160,420,.4,.6)
    elif k==9:
        # octubre: una mano, muchas manos; crece
        for i,(t,gr) in enumerate(comp):
            e=.45+.55*i/12
            m.acorde(t-.3,ton,mo,gr,.032*V*e,4.9,3+4*e,1.,0,5)
            ba(t,gr,.12*e)
            [m.tambor(t+q,.21*V*e*(1 if q==0 else .6),52 if q==0 else 66,.5) for q in((0,2) if i<8 else (0,1.5,2,3))]
            [m.seco(t+q,.085*V*e,.40+.2*(q>2),1300,.2) for q in(1,3)] if i>1 else 0
        arp(lambda t,n,v,p:m.cuerdita(t,n,v,p,2.4,.30),.5,[0,4,7,9,11,9,7,4],.052,4)
        melodia(T0,TEMA,ton,mo,lambda t,n,l,b,u:(m.piano(t,n,.10*V,.45,4.),m.cuerda(t-.05,n,(.014+.004*b)*V,l+.6,.5,.30,.6,7)))
        melodia(T0+32,TEMB,ton+12,mo,lambda t,n,l,b,u:(m.metal(t,n-12,.044*V,l+.1,.45),m.cuerda(t-.05,n,.032*V,l+.6,.55,.25,.6,8),m.piano(t,n,.08*V,.5,4.)))
    elif k==10:
        # noviembre: los que ya no estan, y las luces de todos
        P_=[1,6,3,7,1,4,6,5]
        [(m.acorde(t-.3,ton,mo,gr,.025*V,5.,4,1.4,0,5),ba(t,gr,.10)) for t,gr in zip([8+4*i for i in range(13)],P_+[6,3,4,1,5])]
        melodia(T0+4,TEMA[:7],ton,mo,lambda t,n,l,b,u:(m.cuerda(t-.05,n,.046*V,l+.7,.45,.30,.7,6),m.piano(t,n,.050*V,.55,4.)))
        melodia(T0+32,TEMB,ton+12,mo,lambda t,n,l,b,u:(m.flauta(t,n,.044*V,l+.12,.42,4.6,.14),m.cuerda(t-.05,n-12,.030*V,l+.7,.6,.30,.7,6)))
        [m.campana(38+j*.45,g(ton+12,mo,[1,5,8,10,5,8,12,10][j%8])+0,.020,(j*.37)%1,2.4) for j in range(44)]
        arp(lambda t,n,v,p:m.cuerdita(t,n,v,p,2.8,.40),1.,[0,4,7,9],.055)
    elif k==11:
        # diciembre: todos juntos
        for i,(t,gr) in enumerate(comp):
            m.acorde(t-.25,ton,mo,gr,.034*V,4.9,7,.8,0,5)
            ba(t,gr,.13)
            [m.tambor(t+q,.22*V*(1 if q==0 else .55),50 if q==0 else 66,.5) for q in(0,2,3)]
            [m.seco(t+q,.075*V,.42,1500) for q in(1,3)]
            [m.sacu(t+q*.5+.25,.022*V,.7) for q in range(8)]
        arp(lambda t,n,v,p:m.cuerdita(t,n,v,p,2.4,.28),.5,[0,4,7,9,11,9,7,4],.060)
        [m.campana(26+j*1.15,g(ton,mo,[8,10,12,15,17,15,12,10,8,12,15,17][j%12]),.040,.12+.07*(j%12),3.6) for j in range(12)]
        melodia(T0,TEMA,ton,mo,lambda t,n,l,b,u:(m.metal(t,n,.044*V,l+.1,.42),m.cuerda(t-.05,n+12,.030*V,l+.7,.58,.28,.7,8),m.piano(t,n+12,.060*V,.5,4.)))
        melodia(T0+32,TEMB,ton,mo,lambda t,n,l,b,u:(m.flauta(t,n+12,.034*V,l+.1,.6),m.metal(t,n,.042*V,l+.1,.42),m.cuerda(t-.05,n+12,.030*V,l+.7,.5,.28,.7,8)))
    return m.sale()

def bloque():
    m=Orq(25,900)
    ton,mo=62,'mayor'
    for t in range(0,24):
        m.latido(t,.13-.05*s5((t-14)/9))
    for i,gr in enumerate((1,6,4,5,1)):
        m.acorde(.0+4*i,ton,mo,gr,.028*(1-.13*i),5.4,5-.6*i,1.4)
    melodia(.6,TEMA[:4],ton+12,mo,lambda t,n,l,b,u:m.caja(t,n,.060,.5+.15*np.sin(t)))
    [m.cuerdita(1+j*.5,g(ton,mo,[1,5,8,10,12,10,8,5][j%8]),.050*(1-j/40),.5+.3*np.sin(j),2.8,.35) for j in range(34)]
    for i,(t,d) in enumerate(((17.4,10),(18.8,8),(20.4,12),(22.0,15))):
        m.campana(t,g(ton,mo,d),.055,.6-.1*i,2.8)
    return m.sale()

if __name__=='__main__':
    if sys.argv[1]!='junta':
        for k in map(int,sys.argv[1:]):
            y=mes(k) if k<12 else AW.cierre() if k==12 else bloque()
            np.save(O+f'{k:02d}.npy',y.astype(np.float32))
            print(k,'pico',round(float(np.abs(y).max()),3),'fuerza',round(float(np.sqrt((y**2).mean())),4),flush=True)
    else:
        import subprocess
        Y=np.zeros((2,809*F),np.float32)
        INI=[60*k for k in range(12)]+[720,784]
        ob=dict(zip(range(14),[.058,.062,.070,.074,.076,.070,.072,.078,.062,.084,.068,.090,.088,.052]))
        for k,t in enumerate(INI):
            y=np.load(O+f'{k:02d}.npy')
            d=(INI+[809])[k+1]-t
            r=np.sqrt((y[:,:d*F]**2).mean())
            y=y*(ob[k]/r)
            n=min(y.shape[1],d*F+int(5.5*F))
            y=y[:,:n]
            x=np.arange(n)/F
            y=y*np.where(x<d,1,1-s5((x-d)/5.4))*(s5(x/3.2)*.9+.1*s5(x/.8) if k==13 else 1)
            a=t*F
            n=min(n,Y.shape[1]-a)
            Y[:,a:a+n]+=y[:,:n]
        so=butter(2,28,'high',fs=F,output='sos')
        Y=sosfilt(so,Y,axis=1)
        e=np.sqrt(fftconvolve((Y**2).mean(0),np.hanning(F//4)/np.hanning(F//4).sum(),'same').clip(1e-12))
        ga=np.minimum(1,(.20/e)**.45)
        Y=Y*ga
        Y=np.tanh(Y*1.9)*.62
        x=np.arange(Y.shape[1])/F
        Y*=s5(x/.6)*s5((809-x)/1.6)
        Y=(Y/np.abs(Y).max()*.89).astype(np.float32)
        p=subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(F),'-ac','2','-i','-','-c:a','pcm_s16le',O+'historia10.wav'],input=Y.T.tobytes())
        print('musica',Y.shape[1]/F,'s',p.returncode)
