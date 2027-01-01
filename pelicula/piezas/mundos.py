# Pieles de planetas y lunas, hechas por cuentas (mapas de 2048x1024). No son fotos: son dibujos fieles a lo que se conoce de cada mundo.
import sys
sys.path.insert(0,'C:/PROYECTO/motor/diez')
from nubes import *
import cv2
W,H=2048,1024
lo,la=torch.meshgrid(torch.linspace(-math.pi,math.pi,W+1,device=D)[:-1]+math.pi/W,math.pi/2-(torch.arange(H,device=D)+.5)*math.pi/H,indexing='xy')
d=torch.stack([la.cos()*lo.sin(),la.sin(),la.cos()*lo.cos()],-1).reshape(-1,3)
lo,la=lo.reshape(-1),la.reshape(-1)
R=math.pi/180
gl=la/R
F=lambda f,o=5,s=0.,g=.5:torch.cat([fbm(q*f+s,o,g) for q in d.split(700000)])
FW=lambda f,am,o=5,s=0.:(lambda w:torch.cat([fbm(q*f+s+am*v,o) for q,v in zip(d.split(700000),w.split(700000))]))(torch.stack([F(f*.7,4,s+3),F(f*.7,4,s+11),F(f*.7,4,s+23)],1)-.5)
C=lambda *c:T([c])/255
rampa=lambda x,P:(lambda x:sum((mix(C(*P[i][1]),C(*P[i+1][1]),((x-P[i][0])/(P[i+1][0]-P[i][0])).clamp(0,1)[:,None])*((x>=P[i][0])&(x<P[i+1][0]))[:,None]) for i in range(len(P)-1)))(x.clamp(P[0][0],P[-1][0]-1e-5))

def lug(a,o):
    return T([math.cos(a*R)*math.sin(o*R),math.sin(a*R),math.cos(a*R)*math.cos(o*R)])

dis=lambda a,o:torch.acos((d@lug(a,o)).clamp(-1,1))/R

def crat(n,r0,r1,sem,pot=2.2,fu=1.):
    g=np.random.default_rng(sem)
    v=g.standard_normal((n,3))
    v/=np.linalg.norm(v,axis=1,keepdims=True)
    r=(r0*(1-g.random(n)**pot)+r1*g.random(n)**(pot*3)).clip(r0*.4)
    s=torch.zeros(len(d),device=D)
    b=T([-.6,.55,.0])
    for q in range(n):
        c=T(v[q])
        co=d@c
        m=co>math.cos(min(3.1,r[q]*R*2.2))
        x=torch.acos(co[m].clamp(-1,1))/R/r[q]
        u=nz(d[m]-c*co[m][:,None])
        L=(u@b)
        s[m]+=fu*(torch.exp(-((x-.98)/.13)**2)*(.10-.16*L)+(x<.95)*(-.10+.22*L*x)*sm(1.0,.75,x)+torch.exp(-((x-1.35)/.4)**2)*.03)
    return s

def rayos(a,o,L,sem,n=9):
    x=dis(a,o)
    c=lug(a,o)
    e=nz(torch.linalg.cross(c,T([0,1.,0])))
    u=torch.linalg.cross(e,c)
    t=torch.atan2(d@u,d@e)
    q=0
    g=np.random.default_rng(sem)
    for k in range(n):
        w=torch.remainder(t-g.random()*6.283+math.pi,2*math.pi)-math.pi
        q=q+torch.exp(-(w*x/ (1.1+.9*g.random()))**2)*torch.exp(-x/(L*(.5+.8*g.random())))
    return q.clamp(0,1)*(x>.5)+torch.exp(-(x/1.6)**2)

def sal(n,c,k=1.):
    c=(c*k).clamp(0,1).reshape(H,W,3).cpu().numpy()[:,:,::-1]
    cv2.imwrite(f'C:/PROYECTO/motor/web/mundo/{n}.jpg',(c*255).astype(np.uint8),[1,93])
    I=cv2.resize(c,(512,256),interpolation=cv2.INTER_AREA)
    return (I*255).astype(np.uint8)

X=lambda v:v[:,None]
O={}

def mercurio():
    b=FW(2,1.2)
    c=mix(C(104,92,84),C(196,178,158),X(sm(.3,.7,b)))
    x=dis(30,20)
    cal=sm(27,22,x)
    c=mix(c,C(214,184,142),X(cal*.55*(.6+.8*F(6))))
    c=c+X(torch.exp(-((x-25)/1.6)**2)*.16-torch.exp(-((x-29)/2)**2)*.08)
    return c+X(crat(620,1.2,9,3))+X(rayos(-20,-40,20,2)*.22+rayos(-55,60,15,5)*.18)

def venus():
    y=gl+17*(F(1.1,3,4)-.5)-9*torch.cos(lo*1.0+gl.abs()*.045)
    b=FW(1.6,2.2,6)*.55+.45*ruido(torch.stack([y*.11,lo.sin()*.7,lo.cos()*.7],1))
    return rampa(b,[(.2,(176,112,48)),(.42,(222,166,88)),(.58,(246,214,146)),(.8,(255,243,208))])

def marte():
    b=FW(1.8,1.4,7)
    c=rampa(b,[(.2,(120,48,26)),(.42,(188,82,40)),(.6,(222,124,66)),(.85,(244,176,116))])
    o=sm(.50,.60,FW(1.3,.9,6,31)+.10*torch.exp(-(dis(8,70)/16)**2)+.12*torch.exp(-((gl+28)/16)**2)-.12*torch.exp(-((gl-22)/16)**2))
    c=mix(c,C(84,44,36),X(o*.72))
    e=(lo/R+68)
    yv=gl+9+3.2*torch.sin(e*.09)+3*(F(5,4,9)-.5)
    v=torch.exp(-(yv/(1.7+1.5*torch.exp(-((e-4)/13)**2)))**2)*sm(32,26,e.abs())
    v2=torch.exp(-((yv+2.6)/1.0)**2)*sm(18,13,(e-3).abs())
    c=c*(1-.78*X((v+.7*v2).clamp(0,1)))+X(torch.exp(-((yv-3.6)/1.2)**2)*sm(32,26,e.abs())*.09)
    for a,oo,r in((18.6,-134,6.5),(11,-104,4),(1,-113,4),(-9,-120,4)):
        x=dis(a,oo)/r
        c=mix(c,C(236,156,98),X(torch.exp(-x**2*1.2)*.55))
        c=c-X(torch.exp(-(x/.22)**2)*.30)+X(torch.exp(-((x-1.0)/.14)**2)*.10)
    c=c+X(crat(300,.8,5,8)*.7)
    n=F(7,5,2)*16-8
    return mix(mix(c,C(255,250,244),X(sm(74,79,gl+n))),C(255,248,240),X(sm(-79,-84,gl+n*.7)))

def jupiter():
    tu=FW(3.2,1.5,6)-.5
    fi=torch.cat([fbm(torch.stack([q[:,0]*5,q[:,1]*26,q[:,2]*5],1)+7,5) for q in d.split(700000)])-.5
    x=dis(-22,-30)
    es=((lo/R+30)/15.5)**2+((gl+22)/8.6)**2
    y=gl+tu*7.5*(.35+.65*sm(60,10,gl.abs()))+fi*3.0+3.2*torch.exp(-es*.35)*torch.sign(gl+22)*(es>.8)
    P=[(-90,(112,96,92)),(-66,(142,120,108)),(-54,(196,170,146)),(-46,(150,112,88)),(-38,(226,204,174)),(-30,(236,214,184)),(-24,(164,92,56)),(-15,(150,78,46)),(-9,(190,122,76)),(-6,(244,226,194)),(3,(250,236,208)),(7,(206,142,92)),(12,(140,70,40)),(17,(168,100,62)),(21,(238,214,178)),(29,(224,194,158)),(33,(168,124,96)),(38,(224,200,172)),(48,(158,130,114)),(60,(136,120,114)),(90.1,(104,96,100))]
    c=rampa(y,P)*(1+X(fi)*.55+X(tu)*.28)
    an=torch.atan2((gl+22)/8.6,(lo/R+30)/15.5)
    g=es.sqrt()
    w=ruido(torch.stack([an.cos()*g*2+torch.sin(g*7+an),an.sin()*g*2+torch.cos(g*7+an),g*4],1))
    c=mix(c,C(250,232,204),X(torch.exp(-((g-1.16)/.16)**2)*.75))
    c=mix(c,mix(C(198,72,38),C(238,132,84),X(w)),X(sm(1.06,.88,g)))
    for k in range(7):
        q=((lo/R-(-170+44*k))/3.6)**2+((gl+33)/2.6)**2
        c=mix(c,C(252,240,220),X(torch.exp(-q*1.4)*.85))
    return c

def saturno():
    fi=torch.cat([fbm(torch.stack([q[:,0]*2,q[:,1]*30,q[:,2]*2],1)+3,4) for q in d.split(700000)])-.5
    y=gl+fi*4+(F(3,4)-.5)*2
    P=[(-90,(150,126,84)),(-60,(186,156,104)),(-40,(214,184,126)),(-25,(236,208,150)),(-12,(222,188,128)),(0,(250,228,176)),(10,(232,198,140)),(24,(244,216,160)),(38,(214,182,126)),(54,(196,170,122)),(70,(166,152,118)),(82,(124,136,124)),(90.1,(96,120,122))]
    return rampa(y,P)*(1+X(fi)*.22)

def urano():
    y=gl+(F(2,3)-.5)*8
    return rampa(y,[(-90,(120,196,214)),(-20,(136,214,226)),(30,(160,228,236)),(60,(196,242,244)),(90.1,(226,252,250))])*(1+.012*X(torch.sin(gl*.22+F(1.5,2)*3)))

def neptuno():
    tu=FW(2.4,1.3,5)-.5
    y=gl+tu*12
    c=rampa(y,[(-90,(26,62,170)),(-50,(36,84,214)),(-20,(44,108,238)),(5,(60,136,250)),(30,(36,92,224)),(60,(30,72,190)),(90.1,(24,54,150))])
    e=((lo/R-10)/15)**2+((gl+21)/7.5)**2
    c=mix(c,C(14,34,120),X(torch.exp(-e*1.3)*.85))
    f=torch.cat([fbm(torch.stack([q[:,0]*3,q[:,1]*24,q[:,2]*3],1)+19,5) for q in d.split(700000)])
    n=sm(.62,.78,f)*torch.exp(-(((gl.abs()-30)/13)**2))+torch.exp(-((gl+30.5)/1.4)**2)*sm(20,8,(lo/R-10).abs())*.9
    return mix(c,C(236,248,255),X((n*.9).clamp(0,1)))

def sol():
    g=1-(2*F(26,3)-1).abs()
    g2=1-(2*FW(9,1.0,4)-1).abs()
    v=(g*.55+g2*.45)
    b=F(2.2,4,5)
    c=rampa(v+.22*(b-.5),[(.35,(196,58,6)),(.62,(248,128,20)),(.80,(255,190,64)),(1.05,(255,246,196))])
    for a,o,r in((14,-22,3.4),(16,-15,2.0),(-18,30,3.0),(-20,37,1.7),(10,80,2.6),(-13,-90,3)):
        x=dis(a,o)/r+.5*(F(20,3)-.5)
        c=c*(1-X(torch.exp(-(x/.62)**4)*.86))*(1-.25*X(torch.exp(-(x/1.1)**2)))
    return c

def luna():
    # mares unidos entre si, con orillas rotas; de frente a la Tierra
    m=torch.zeros(len(d),device=D)
    w1,w2=(FW(2.2,1.1,6,3)-.5)*16,(FW(2.2,1.1,6,41)-.5)*16
    h=lambda a,o:torch.sqrt(((gl+w1-a))**2+((lo/R+w2-o)*la.cos().clamp_min(.3))**2)
    for a,o,r in((33,-16,17),(24,-8,8),(28,17,10),(19,24,7),(8,31,12),(3,36,8),(17,59,6),(20,-57,17),(5,-50,15),(35,-42,11),(-10,-42,11),(-24,-39,6),(-14,-28,9),(-21,-17,9),(-8,51,9),(-4,44,7),(-15,35,5),(12,4,5),(5,-14,6)):
        m=1-(1-m)*(1-sm(1.25,.55,h(a,o)/r))
    m=torch.maximum(m,.8*torch.exp(-((gl+w1*1.3-56+5*torch.cos(lo*4))/3.2)**2)*sm(50,30,(lo/R).abs()))
    m=sm(.30,.74,m+.35*(F(6,5,3)-.5))
    b=F(3,5)
    c=mix(C(164,156,146),C(230,222,210),X(sm(.3,.7,b)))
    c=mix(c,mix(C(82,80,84),C(120,112,106),X(sm(.3,.7,F(4,5,9)))),X(m*.90))
    return c+X(crat(900,.6,5,5)*(1-.7*m)*.85)+X(rayos(-43,-11,34,4,12)*.24+rayos(10,-20,11,6)*.20+rayos(8,-38,8,7)*.18+rayos(24,-47,6,9)*.20)

def io():
    b=FW(2.2,1.4,6)
    c=rampa(b,[(.2,(196,112,40)),(.40,(236,184,56)),(.55,(250,226,104)),(.72,(255,246,190)),(.9,(255,255,240))])
    g=np.random.default_rng(4)
    for k in range(46):
        a,o,r=math.asin(g.random()*1.7-.85)/R,g.random()*360-180,1.2+3.4*g.random()**2
        x=dis(a,o)/r+.4*(F(9,3)-.5)
        c=mix(c,C(226,84,30) if k%5==0 else C(236,150,60),X(torch.exp(-((x-1.5)/.6)**2)*.55))
        c=c*(1-X(torch.exp(-(x/.6)**4)*.88))
    return mix(c,C(168,96,60),X(sm(58,80,gl.abs())*.6))

def europa():
    c=mix(C(214,200,180),C(250,248,242),X(sm(.35,.65,F(2,5))))
    c=mix(c,C(180,138,104),X(sm(.55,.74,FW(1.7,1.2,5,8))*.50))
    g=np.random.default_rng(12)
    for k in range(26):
        n=nz(T(g.standard_normal(3))[None])[0]
        h=(g.random()-.5)*.9
        w=(d@n+.10*(F(1.6,4,k)-.5)+h)/R
        an=.22+.45*g.random()**2
        z=sm(.38,.58,F(1.1,2,k*3.))
        c=mix(c,C(152,88,58),X((torch.exp(-((w-an*1.5)/an)**2)+torch.exp(-((w+an*1.5)/an)**2)).clamp(0,1)*(.30+.35*g.random())*z))
    return c

def ganimedes():
    b=FW(1.6,1.2,6)
    r=1-(2*F(12,3)-1).abs()
    c=mix(C(96,82,72),C(184,172,158),X(sm(.42,.56,b)))
    return mix(c,c*1.18,X(r*.6))+X(crat(260,.8,5,9)*.8)+X(rayos(-20,30,16,3)*.3+rayos(25,-60,12,8)*.28)

def calisto():
    c=mix(C(70,60,54),C(118,104,90),X(F(4,5)))
    k=np.random.default_rng(6)
    s=crat(700,.7,4,15)
    for q in range(90):
        a,o=math.asin(k.random()*2-1)/R,k.random()*360-180
        c=c+X(torch.exp(-(dis(a,o)/(.7+1.4*k.random()))**2)*.5)
    x=dis(15,-55)
    return c+X(s)+X(sum(torch.exp(-((x-r)/.9)**2)*.07 for r in range(8,32,5))+torch.exp(-(x/6)**2)*.22)

def titan():
    y=gl+(FW(1.5,1,4)-.5)*14
    return rampa(y,[(-90,(196,120,44)),(-20,(226,150,62)),(20,(238,168,80)),(60,(214,138,64)),(90.1,(160,98,72))])

def encelado():
    c=mix(C(224,236,244),C(255,255,255),X(F(3,5)))+X(crat(260,.6,3.2,18)*.32*sm(-20,20,gl))
    for k in(-1.5,-.5,.5,1.5):
        e=(d[:,0]-k*.085+.03*(F(5,3)-.5))/R
        c=mix(c,C(64,156,200),X(torch.exp(-(e/.7)**2)*sm(-58,-68,gl)*.85))
    g=np.random.default_rng(8)
    for k in range(18):
        n=nz(T(g.standard_normal(3))[None])[0]
        w=(d@n+.12*(F(1.8,3,k+5.)-.5)+(g.random()-.5)*1.1)/R
        c=c*(1-X(torch.exp(-(w/.55)**2)*.09*sm(.4,.6,F(1.2,2,k*2.))))
    return c

def rea():
    return mix(C(150,146,142),C(214,210,204),X(F(2.4,5)))+X(crat(720,.9,7,21))

def miranda():
    # tres coronas: surcos en trapecio con orillas irregulares
    c=mix(C(134,132,134),C(200,198,198),X(F(3,5)))+X(crat(420,.8,5,25)*.8)
    for a,o,r,gi in((-40,0,23,.5),(8,72,21,1.2),(4,-66,19,2.1)):
        q=lug(a,o)
        e=nz(torch.linalg.cross(q,T([0,1.,.01])))
        u=torch.linalg.cross(e,q)
        x,y=(d@e)*math.cos(gi)+(d@u)*math.sin(gi),(d@u)*math.cos(gi)-(d@e)*math.sin(gi)
        k=(torch.maximum(x.abs()*.95,y.abs()*1.15+.25*x)/math.sin(r*R)+.22*(FW(3,1.,4,o*.1)-.5)).masked_fill(d@q<0,9.)
        su=torch.sin(k*19+5*F(4,4))*sm(.30,.60,F(5,4,3))
        c=mix(c,C(168,168,172)*(1+.15*X(su)),X(sm(1.04,.94,k)*.85))
        c=c*(1-.25*X(torch.exp(-((k-1.0)/.03)**2)))
    return c

def titania():
    c=mix(C(150,138,130),C(206,194,184),X(F(2.6,5)))+X(crat(420,.8,6,27)*.9)
    e=(d@nz(T([[.5,.7,.3]]))[0]+.09*(F(3,4)-.5))/R
    return c*(1-X(torch.exp(-(e/1.1)**2)*.55*sm(60,20,lo.abs()/R)))

def triton():
    b=1-(2*F(14,4)-1).abs()
    c=mix(C(190,186,180),C(224,220,212),X(b*.8))
    bo=sm(6,-14,gl+(FW(2.6,1.2,6,4)-.5)*46)
    c=mix(c,mix(C(236,196,184),C(252,226,212),X(F(5,5,7))),X(bo))
    g=np.random.default_rng(3)
    v=(F(6,4,2)-.5)
    for k in range(40):
        a,o,l,z=-20-38*g.random(),g.random()*360-180,3+5*g.random(),.6+.8*g.random()
        dx=torch.remainder(lo/R-o+180,360)-180
        e=((dx-l*.6)/l+v*.8)**2+((gl-a-dx*.18+v*3)/z)**2
        c=c*(1-X(torch.exp(-e*1.3)*(.20+.25*g.random())))
    return c

def fobos():
    c=mix(C(112,98,88),C(160,142,128),X(F(4,5)))+X(crat(300,1.6,10,31)*1.1)
    x=dis(0,-40)
    c=c*(1-X(sm(24,16,x)*.35))+X(torch.exp(-((x-24)/2.6)**2)*.16)
    y=(d@nz(T([[.2,1,.4]]))[0])*30+1.2*(F(3,3)-.5)
    return c*(1-X(torch.exp(-((torch.frac(y+99)-.5)/.13)**2)*.16*sm(.35,.65,F(2.4,3,6))))

def deimos():
    return mix(C(148,130,112),C(192,174,154),X(F(2,5)))+X(crat(120,2,8,33)*.6)

if __name__=='__main__':
    Q=[mercurio,venus,marte,jupiter,saturno,urano,neptuno,sol,luna,io,europa,ganimedes,calisto,titan,encelado,rea,miranda,titania,triton,fobos,deimos]
    Q=[q for q in Q if q.__name__ in sys.argv[1:]] or Q
    L=[sal(q.__name__,q()) for q in Q]
    while len(L)%4:
        L.append(L[0]*0)
    cv2.imwrite(f'C:/PROYECTO/pruebas/mundos-{Q[0].__name__}.jpg',np.vstack([np.hstack(L[i:i+4]) for i in range(0,len(L),4)]))
