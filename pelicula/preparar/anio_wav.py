# Musica de la entrada 2026 (11 s) y del cierre 2027 (64 s). Sin voces ni archivos: todo por cuentas. Lo usa suma9.py
import numpy as np
F=44100
rg=np.random.default_rng(2027)
hz=lambda m:440*2**((m-69)/12)
s5=lambda u:(lambda u:u*u*u*(u*(u*6-15)+10))(np.clip(u,0,1))

class Mesa:
    def __init__(s,d):
        s.n=int(d*F)
        s.o=np.zeros((2,s.n+6*F))
        s.w=np.zeros((2,s.n+6*F))
    def pon(s,x,t,p=.5,sala=.35):
        i=int(t*F)
        if i<0:
            x=x[-i:]
            i=0
        x=x[:s.o.shape[1]-i]
        g=(np.cos(p*np.pi/2),np.sin(p*np.pi/2))
        for c in(0,1):
            s.o[c,i:i+len(x)]+=x*g[c]
            s.w[c,i:i+len(x)]+=x*g[c]*sala
    def campana(s,t,m,v,p=.5,d=4.5):
        x=np.arange(int(d*F))/F
        f=hz(m)
        y=sum(a*np.sin(2*np.pi*f*r*x)*np.exp(-x*k) for a,r,k in((1,1,1.0),(.32,2,1.8),(.10,3.01,3.2),(.05,5.4,6)))
        s.pon(v*y*(1-np.exp(-x/.012))*np.clip((d-x)*2,0,1),t,p,.6)
    def cuerda(s,t,m,v,d,p=.5,at=1.2,de=1.8,br=6,dobla=None):
        x=np.arange(int(d*F))/F
        y=0
        for q,(det,pp) in enumerate(((-.0022,.22),(.0019,.78),(.0004,.5))):
            f=hz(m)*(1+det)*np.ones_like(x)*(1+.0025*np.sin(2*np.pi*4.6*x+q)*np.clip(x-.8,0,1))
            if dobla is not None:
                f=f*2**(dobla(x+t)/12)
            h=np.cumsum(f)/F*2*np.pi+q*2.1
            y=sum(np.sin(h*k)/k**1.25*np.exp(-(k-1)/br) for k in range(1,9))
            s.pon(v*y*s5(x/at)*s5((d-x)/de),t,p*.5+pp*.5,.5)
    def metal(s,t,m,v,d,p=.5):
        x=np.arange(int(d*F))/F
        f=hz(m)*(1+.003*np.sin(2*np.pi*5*x)*np.clip(x-.4,0,1))
        h=np.cumsum(f)/F*2*np.pi
        e=s5(x/.16)*s5((d-x)/.5)
        s.pon(v*sum(np.sin(h*k)/k*np.exp(-(k-1)/(1+4.5*e)) for k in range(1,10))*e,t,p,.55)
    def tambor(s,t,v,f=52,p=.5,d=1.1):
        x=np.arange(int(d*F))/F
        h=np.cumsum(f*(1+.8*np.exp(-x/.03)))/F*2*np.pi
        s.pon(v*(np.sin(h)*np.exp(-x/.26)+.25*np.sin(2.3*h)*np.exp(-x/.07))*(1-np.exp(-x/.006))*np.clip((d-x)*6,0,1),t,p,.30)
    def latido(s,t,v):
        s.tambor(t,v,50,.5,.5)
        s.tambor(t+.30,v*.6,64,.5,.45)
    def aire(s,t,d,v,f0,f1,p0=.5,p1=.5,forma=None):
        n=int(d*F)
        X=np.fft.rfft(rg.standard_normal(n))
        fr=np.fft.rfftfreq(n,1/F)
        u=np.linspace(0,1,n)
        a,b=[np.fft.irfft(X*np.exp(-(np.log2(np.maximum(fr,1)/c)/.75)**2),n) for c in(f0,f1)]
        y=a/a.std()*(1-u)+b/b.std()*u
        e=(np.sin(np.pi*u)**2 if forma is None else forma(u))
        i=int(t*F)
        p=p0+(p1-p0)*u
        y=y*e*v
        for c,g in enumerate((np.cos(p*np.pi/2),np.sin(p*np.pi/2))):
            s.o[c,i:i+n]+=y*g
            s.w[c,i:i+n]+=y*g*.3
    def sale(s):
        L=int(3.4*F)
        x=np.arange(L)/F
        r=[]
        for c in(0,1):
            ir=rg.standard_normal(L)*np.exp(-x*2.0)*(1-np.exp(-x/.02))
            X=np.fft.rfft(ir)
            fr=np.fft.rfftfreq(L,1/F)
            ir=np.fft.irfft(X/(1+(fr/3800)**2)*(fr>120),L)
            ir/=np.sqrt((ir**2).sum())
            n=s.o.shape[1]+L
            r.append(s.o[c]+.55*np.fft.irfft(np.fft.rfft(s.w[c],n)*np.fft.rfft(ir,n),n)[:s.o.shape[1]])
        return np.array(r)

def entrada():
    m=Mesa(11)
    for n,v in((45,.050),(52,.036),(57,.034),(60,.028),(64,.020)):
        m.cuerda(.2,n,v,9.6,.5,3.0,4.2,4)
    m.aire(.3,3.6,.020,500,2600,.3,.7,lambda u:u**2*(1-s5((u-.85)/.15)))  # el polvo se junta
    m.campana(3.6,69,.075,.4)
    m.campana(3.6,76,.045,.6)
    m.aire(5.0,5.6,.034,5200,3200,.25,.55,lambda u:s5(u*4)*(1-s5((u-.45)/.55))*(.75+.25*np.sin(u*91)*np.sin(u*57)))  # arena que cae
    m.campana(10.0,81,.060,.48)
    m.campana(10.0,69,.045,.52)
    for k in range(1,11):
        m.latido(k,.10+.16*np.sin(np.pi*min(1,k/11))**1)
    return m.sale()

def cierre():
    m=Mesa(64)
    for k in range(1,41):
        m.latido(k,.15+.17*s5((k-1)/20)-.10*s5((k-36)/4))
    for k in(41,42,43):
        m.latido(k,.17)  # solo el corazon, con el puno cerrado
    # escribe: cuatro notas por numero
    TE=[57,60,64,67,69,72,76,79,81,84,79,81,84,88,84,81]
    for k,n in enumerate(TE):
        q=(k//4+.24+.76*(k%4)/4)/4
        t=1.3+6*(q*4.2+.12)/5.2
        m.campana(t,n,.085,.2+.6*k/15)
        m.cuerda(t,n-12,.016,2.6,.2+.6*k/15,.25,1.8,3)
    ac=lambda t,L,d,v,br=5,at=1.4,de=2.0,do=None:[m.cuerda(t,n,v*(1.25 if i==0 else 1 if i<4 else .7),d,.25+.5*((i*.38)%1),at,de,br,do) for i,n in enumerate(L)]
    ac(.4,[45,52,57],7.6,.026,3,3)
    ac(6.6,[41,48,57,60,65],5.2,.032,5,.9)
    m.tambor(7.3,.34,46)
    for i,(t,n) in enumerate(((8.94,72),(9.51,77),(10.09,81),(10.66,84))):
        m.aire(t-.55,1.1,.018,700,2200,.15+.23*i,.25+.23*i)
        m.campana(t,n,.085,.15+.23*i)
        m.campana(t+.14,n+12,.030,.2+.23*i)
    do=lambda T:-1.0*np.sin(np.clip((T-11.6)/3.4,0,1)*np.pi)**2+.35*np.sin(2*np.pi*1.0*T)*s5((T-11.4)/1)*(1-s5((T-14.2)/1))  # se derrite: todo se dobla
    ac(11.0,[43,50,55,59,62],5.0,.034,4,1.1,1.6,do)
    for k in range(9):
        m.campana(11.6+k*.36,[83,79,86,74,81,77,84,72,79][k],.026,(k*.37)%1,2.5)
    # ADN: dos lineas que se cruzan
    ac(15.0,[45,52,57,60,64],5.2,.034,5,1.2)
    U=[57,60,64,69,72,76,81,84,88,84,81,76,72,69,64,60]
    for k in range(20):
        m.campana(15.2+k*.25,U[k%16],.050*s5((k+3)/6),.15,2.2)
        m.campana(15.325+k*.25,U[(8+k)%16],.042*s5((k+3)/6),.85,2.2)
    # universo
    ac(19.4,[41,48,53,57,60,65,69],4.4,.036,6,1.2)
    ac(23.2,[43,50,55,59,62,67,71],4.8,.038,7,1.0,1.4)
    for t,n,d in((20,72,1.9),(22,76,.95),(23,79,1.9),(25,74,.95),(26,79,1.5)):
        m.metal(t,n-12,.050,d,.42)
        m.cuerda(t,n,.022,d+.7,.6,.3,.8,7)
    for k in range(14):
        m.tambor(20+k*.5,.10+.012*k,58 if k%2 else 48,.35+.3*(k%2))
    m.aire(24.4,3.1,.030,300,3000,.3,.7,lambda u:u**2*(1-s5((u-.88)/.12)))
    # sus tomas dentro del numero: el tema completo
    for i,L in enumerate(([45,52,57,60,64,69],[41,48,53,57,60,65],[48,55,60,64,67,72],[43,50,55,59,62,67])):
        t=27.4+2.4*i
        ac(t-.15,L,3.3,.043,7,.35,.9)
        m.tambor(t,.36,46)
        m.tambor(t+1.2,.22,56,.6)
        for q in range(8):
            m.tambor(t+q*.3,.055,82,.25+.5*(q%2),.4)
            m.campana(t+q*.3,L[2+q%4]+12,.030,.2+.6*((q*.4)%1),1.8)
    for t,n,d in((27.4,69,.55),(28.0,72,.55),(28.6,76,1.1),(29.8,77,.55),(30.4,76,.55),(31.0,72,1.1),(32.2,79,1.1),(33.4,76,.55),(34.0,72,.55),(34.6,74,1.1),(35.8,79,1.5)):
        m.metal(t,n-12,.066,d+.12,.45)
        m.cuerda(t,n,.034,d+.6,.6,.12,.6,8)
    # se guarda en el puno
    ac(37.0,[45,52,57,60],4.4,.034,4,.6,3.2)
    m.aire(37.2,3.6,.030,2800,280,.5,.5,lambda u:s5(u*3)*(1-s5((u-.5)/.5)))
    for k,n in enumerate((84,81,76,72,69,64,60,57)):
        m.campana(37.4+k*.42,n,.055-.003*k,.75-.07*k,3)
    m.aire(41.9,2.4,.022,300,2600,.5,.5,lambda u:u**2.2*(1-s5((u-.93)/.07)))
    # lo suelta: do mayor y fuegos
    m.tambor(44.2,.46,44)
    m.tambor(44.2,.20,66)
    for t,L,d in((44.0,[36,48,55,60,64,67,72],3.2),(46.6,[35,47,55,59,62,67,74],3.2),(49.0,[33,45,52,57,60,64,72],3.2),(51.4,[29,41,53,57,60,65,69],2.9),(53.4,[31,43,50,55,59,65,67],2.5)):
        ac(t,L,d,.046,8,.35,1.0)
        m.tambor(max(t,44.21),.34,46)
        m.tambor(t+1.2,.22,56,.6)
    for t,n,d in((44.2,72,.6),(44.8,76,.6),(45.4,79,1.2),(46.6,79,.6),(47.2,83,.6),(47.8,79,1.2),(49.0,84,1.2),(50.2,83,.6),(50.8,81,.6),(51.4,81,1.2),(52.6,79,.8),(53.4,83,1.7)):
        m.metal(t,n-12,.072,d+.12,.45)
        m.cuerda(t,n,.036,d+.7,.6,.10,.6,9)
    for j in range(20):
        t=44.2+.76+j*.255
        p=.5+(1 if j%2 else -1)*(.12+.28*((j*.618)%1))
        m.tambor(t,.13,40+10*((j*.37)%1),p,.9)
        m.aire(t,.9,.020,900,300,p,p,lambda u:np.exp(-u*7)*s5(u*30))
        for q in range(7):
            m.aire(t+.35+rg.random()*1.1,.05,.012,6500,5200,p,p)
    # 2027 encendido: el acorde entero, campanas y la gente
    m.tambor(55.2,.46,42)
    for i,n in enumerate((36,43,48,52,55,60,64,67,72,76)):
        m.cuerda(55.0,n,.050*(1.2 if i==0 else 1 if i<7 else .7),8.6,.2+.6*((i*.38)%1),.45,4.2,8)
    for t,n in((55.2,72),(56.2,76),(57.2,79),(58.2,84),(59.2,88),(60.2,84)):
        m.campana(t,n,.10,.4+.05*(n%5),5)
        m.campana(t,n-12,.05,.5,5)
    m.metal(55.2,60,.066,2.9,.42)
    m.metal(55.2,67,.050,2.9,.58)
    for k in range(70):
        m.campana(53.6+6.2*(k/70)**.8,[72,74,76,79,81][int(rg.random()*5)]+12*int(rg.random()*2.2),.013,rg.random(),2.4)
    for k in(58,59,60,61,62):
        m.latido(k,.26-.03*(k-58))
    o=m.sale()
    x=np.arange(o.shape[1])/F
    return o*(1-s5((x-61.4)/2.5))
