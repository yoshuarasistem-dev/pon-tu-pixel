# La historia humana y el origen de la vida, esculpidas con cuentas y hechas puntos. Cada clase da: x,y,color,tamano,opaco
import sys
sys.path.insert(0,'C:/PROYECTO/motor/v10')
from motor import *
from motor import _h
import os
CA=B+'v10/esc/'
os.makedirs(CA,exist_ok=True)

def guardado(n,f):
    a=CA+n+'.pt'
    if os.path.exists(a):
        return [q.to(D) for q in torch.load(a)]
    r=f()
    torch.save([q.cpu() for q in r],a)
    torch.cuda.empty_cache()
    return r

def cam(p,yaw=0,pit=0,dis=4.,f=2.,cen=(0,0,0)):
    "mira la figura: regresa x,y en pantalla, distancia y escala"
    q=rot(rot(p-T(cen),'y',yaw),'x',pit)
    z=(dis-q[:,2]).clamp_min(.05)
    return q[:,0]*f/z,q[:,1]*f/z,z,f/z*(q[:,2]<dis-.1)

def tapa(x,y,z,ap=.05,h=300):
    "quita lo que queda atras"
    w=int(h*1.7778)
    u=((x/1.7778+1)/2*w).long().clamp(0,w-1)
    v=((1-y)/2*h).long().clamp(0,h-1)
    i=v*w+u
    b=torch.full((h*w,),99.,device=D).scatter_reduce_(0,i,z,'amin')
    b=-Fn.max_pool2d(-b.view(1,1,h,w),3,1,1).view(-1)
    return (z<b[i]+ap).float()

def reparte(*w):
    "parte los N puntos en grupos segun peso"
    w=np.array(w,float)
    c=np.concatenate([[0],np.round(np.cumsum(w)/w.sum()*N).astype(int)])
    return [slice(int(a),int(b)) for a,b in zip(c,c[1:])]

BA=torch.randperm(N,device=D,generator=G)

def fibn(n):
    i=torch.arange(n,device=D).double()+.5
    f=torch.acos(1-2*i/n)
    a=(math.pi*(1+5**.5)*i)%(2*math.pi)
    return torch.stack([f.sin()*a.cos(),f.cos(),f.sin()*a.sin()],1).float()

class Base:
    def da(s,t,dur):
        if not hasattr(s,'ok'):
            s.arma()
            s.ok=1
        x,y,c,z,o=s.haz(t,dur)
        return x[BA],y[BA],c[BA],z[BA],o[BA]
    def arma(s):
        pass

class Piramide(Base):
    "Los Guachimontones de Jalisco: circulos en escalones bajo las estrellas"
    def arma(s):
        a,b,c,d=reparte(.50,.22,.22,.06)
        nb=8
        P=torch.zeros(N,3,device=D)
        M=torch.zeros(N,3,device=D)
        C=torch.zeros(N,3,device=D)
        n=a.stop-a.start
        ne=13
        rr=T([1.02-.064*k for k in range(ne)])
        k=torch.multinomial(rr**1.0,n,replacement=True,generator=G)
        th=uni(n)*6.2832
        ver=uni(n)<.40
        r=torch.where(ver,rr[k],rr[k]-.066*uni(n))
        h=torch.where(ver,.054*(k+uni(n)),.054*(k+1.))
        P[a]=torch.stack([r*th.cos(),h,r*th.sin()],1)
        M[a]=torch.where(ver[:,None],torch.stack([th.cos(),0*r,th.sin()],1),T([0,1.,0]))
        pi=fbm(P[a]*T([9,16,9])+3,4)
        j=(torch.frac(th*rr[k]*7+.5*(k%2))-.5).abs()
        C[a]=mix(T([.42,.30,.20]),T([.86,.70,.50]),pi[:,None])*(.75+.25*sm(.02,.07,(.5-j)))[:,None]*torch.where(ver[:,None],1.,1.08)
        es=((th%(math.pi/2)-math.pi/4).abs()*r<.10)
        C[a]=torch.where((es)[:,None],C[a]*1.22,C[a])
        n=b.stop-b.start
        q=torch.randint(nb,(n,),device=D,generator=G).float()*6.2832/nb+.39
        u,v=(uni(n)-.5),(uni(n)-.5)
        ca=uni(n)
        h=torch.where(ca<.5,.16,.16*uni(n))
        fr=ca>=.5
        v=torch.where(fr,-.5+0*v,v)
        ta=torch.where((ca>.8),torch.sign(u)*.5,u)
        v=torch.where(ca>.8,uni(n)-.5,v)
        R=1.72+v*.42
        L_=ta*.62
        P[b]=torch.stack([R*q.cos()-L_*q.sin(),h,R*q.sin()+L_*q.cos()],1)
        M[b]=torch.where((ca<.5)[:,None],T([0,1.,0]),torch.where((ca>.8)[:,None],torch.stack([-q.sin()*torch.sign(u),0*u,q.cos()*torch.sign(u)],1),torch.stack([-q.cos(),0*u,-q.sin()],1)))
        C[b]=mix(T([.46,.33,.22]),T([.86,.70,.50]),fbm(P[b]*9,4)[:,None])
        n=c.stop-c.start
        r=uni(n)**.5*4.2
        th=uni(n)*6.2832
        P[c]=torch.stack([r*th.cos(),0*r,r*th.sin()],1)
        M[c]=T([0,1.,0])
        g=fbm(P[c]*3.1,5)
        C[c]=mix(T([.16,.22,.09]),T([.42,.44,.20]),g[:,None])
        n=d.stop-d.start
        th=uni(n)*6.2832
        P[d]=torch.stack([.016*th.cos(),.70+.55*uni(n),.016*th.sin()],1)
        M[d]=torch.stack([th.cos(),0*th,th.sin()],1)
        C[d]=T([.62,.42,.26])
        s.P,s.M,s.C=P,M,C
        L=nz(T([[.75,.34,.55]]))[0]
        d_=(M@L)
        som=sm(1.0,1.15,P[:,[0,2]].norm(dim=1))*0+1
        s.K=C*((sm(-.05,.9,d_)*1.55)[:,None]*T([1.18,.80,.48])+(.30+.18*M[:,1])[:,None]*T([.42,.52,.95]))
    def haz(s,t,dur):
        x,y,z,e=cam(s.P,.35+t*.045,-.36+.010*t,4.1,2.55,(0,.34,0))
        o=tapa(x,y,z,.07)
        r=s.P[:,[0,2]].norm(dim=1)
        o=o*(1-sm(2.6,4.1,r+R2*.6))
        return x,y-.06,s.K,2.0*e*o,o

class Barco(Base):
    "una vela cruzando el mar de noche"
    def arma(s):
        a,b,c,d=reparte(.52,.17,.26,.05)
        s.g=(a,b,c,d)
        n=a.stop-a.start
        u=uni(n)
        s.mz=1.1-9.5*u**1.6
        s.mx=(uni(n)-.5)*(2.4+(3.9-s.mz)*1.05)
        n=b.stop-b.start
        u=uni(n)*2-1
        v=uni(n)
        la=torch.sign(uni(n)-.5)
        w=.17*(1-(u.abs())**2.6)*(.35+.65*v**.6)
        y=.02+.24*v+.13*u.abs()**2.5*v
        s.hp=torch.stack([u*(.62+.12*v),y,la*w],1)
        ta=(torch.frac(v*7)-.5).abs()
        s.hc=mix(T([.23,.12,.06]),T([.66,.38,.18]),(fbm(s.hp*T([4,30,4]),3)*.7+.3*v)[:,None])*(.7+.3*sm(.02,.10,.5-ta))[:,None]
        n=c.stop-c.start
        k=torch.randint(3,(n,),device=D,generator=G)
        u,v=uni(n)-.5,uni(n)
        X=T([-.33,.06,.46])[k]
        Wd=T([.40,.56,.34])[k]
        H0=T([.42,.40,.42])[k]
        Ht=T([.62,.92,.55])[k]
        bo=.13*torch.sin(math.pi*v)**.8*(1-(2*u)**2*.6)
        s.sp=torch.stack([X+bo+.03,H0+v*Ht,u*Wd*(1.05-.25*v)*1.5],1)
        co=(torch.frac(v*4)-.5).abs()
        s.sc=mix(T([.95,.80,.58]),T([1.,.95,.84]),fbm(s.sp*7,3)[:,None])*(.80+.20*sm(0,.06,.5-co))[:,None]*(.72+.5*(u+.5))[:,None]
        n=d.stop-d.start
        k=torch.randint(3,(n,),device=D,generator=G)
        h=uni(n)
        s.dp=torch.stack([T([-.33,.06,.46])[k],.2+h*T([.95,1.24,.86])[k],nor(n)*.006],1)+nor(n,3)*.004
    def ola(s,x,z,t):
        return .035*torch.sin(x*2.3+t*.8+z*1.1)+.022*torch.sin(-x*4.1+z*3.7+t*1.1)+.012*torch.sin(x*9+z*7-t*1.5)
    def haz(s,t,dur):
        a,b,c,d=s.g
        P=torch.zeros(N,3,device=D)
        C=torch.zeros(N,3,device=D)
        h=s.ola(s.mx,s.mz,t)
        e=.02
        dx=(s.ola(s.mx+e,s.mz,t)-h)/e
        dz=(s.ola(s.mx,s.mz+e,t)-h)/e
        P[a]=torch.stack([s.mx,h,s.mz],1)
        fi=fbm(torch.stack([s.mx*13+t*.3,s.mz*13,s.mx*0+t*.35],1),3)-.5
        l=((dz+fi*.55)*3.0+.30).clamp(0,1)
        lu=torch.exp(-((s.mx+.9-(1.1-s.mz)*.12)/(.16+.12*(1.1-s.mz)))**2)*sm(.52,.80,.5+dz*1.6+fi*1.5)
        C[a]=mix(T([.012,.055,.13]),T([.05,.30,.46]),l[:,None])+lu[:,None]*T([1.5,1.0,.55])
        ca,ba=.045*math.sin(t*.8),.022*math.sin(t*.8+1)
        bx=-.35+.10*t
        R=lambda p:rot(p,'z',ca)*1.15+T([bx,-.03+ba,.0])
        P[b],P[c],P[d]=R(s.hp),R(s.sp),R(s.dp)
        C[b]=s.hc*1.15
        C[c]=s.sc*T([1.12,.98,.80])
        C[d]=T([.42,.25,.13])
        x,y,z,e=cam(P,-.42,-.13,3.9,2.75,(0,.50,0))
        o=torch.ones(N,device=D)
        k=slice(b.start,N)
        o[k]=tapa(x[k],y[k],z[k],.09)
        ni=torch.exp(-(z-3).clamp_min(0)*.16)
        C=C*ni[:,None]
        sz=1.75*e
        sz[a]=(2.6*e[a]).clamp(.95,1.9)
        o[a]=1-sm(-1.2,-7.5,s.mz)*0
        y=y-.02
        # luna
        return x,y,C,sz*o.clamp(0,1),o

class Ciudad(Base):
    "la luz electrica: una ciudad que se enciende ventana por ventana y se refleja"
    def arma(s):
        r=np.random.default_rng(5)
        BX=[]
        for f in range(4):
            x=-3.4-f*.5
            while x<3.4+f*.5:
                w=r.uniform(.22,.5)
                BX.append((x+w/2,-f*.75-r.uniform(0,.3),w*.92,r.uniform(.25,.75)+.16*f+(r.random()<.2)*.6,.35))
                x+=w+r.uniform(.02,.12)
        Q=T(BX)
        ar=Q[:,2]*Q[:,3]
        s.n=n=N
        k=torch.multinomial(ar+.05,n,replacement=True,generator=G)
        q=Q[k]
        la=uni(n)<.24
        u,v=uni(n),uni(n)
        X=torch.where(la,q[:,0]-torch.sign(q[:,0])*q[:,2]/2,q[:,0]+(u-.5)*q[:,2])
        Z=torch.where(la,q[:,1]-u*q[:,4],q[:,1])
        s.P=torch.stack([X,v*q[:,3],Z],1)
        cu=torch.where(la,Z,X)
        iu,iv=(cu/.058).floor(),(s.P[:,1]/.072).floor()
        fu,fv=torch.frac(cu/.058+50),torch.frac(s.P[:,1]/.072)
        ve=((fu-.5).abs()<.31)&((fv-.5).abs()<.33)&(s.P[:,1]<q[:,3]-.03)
        h=_h(torch.stack([iu+300,iv+7,k.float()],1))
        h2=_h(torch.stack([iv+90,iu+41,k.float()+9],1))
        s.h=h
        s.ve=ve
        s.w=torch.where((h2<.72)[:,None],T([1.,.70,.32]),torch.where((h2<.88)[:,None],T([1.,.92,.78]),T([.46,.76,1.])))
        s.m=mix(T([.030,.045,.095]),T([.10,.12,.20]),(q[:,3]*.5+.3*la.float()+.2*uni(n))[:,None])
        s.re=uni(n)<.34
        s.rr=nor(n,2)
    def haz(s,t,dur):
        P=s.P.clone()
        en=sua((t+1.0)*.42-s.h*.75)*(s.h<.86)
        C=s.m+(s.ve*en)[:,None]*s.w*1.25
        re=s.re
        y=P[:,1]
        on=.012*torch.sin(y*46+t*1.2)+.01*torch.sin(y*21-t)
        P[:,0]=torch.where(re,P[:,0]+on*(1+y)+s.rr[:,0]*.010,P[:,0])
        P[:,1]=torch.where(re,-y*1.02-.01,y)
        C=torch.where(re[:,None],C*T([.50,.52,.60])*(1-.45*y.clamp(0,1))[:,None],C)
        x,y_,z,e=cam(P,.10*math.sin(t*.25),.03,3.7-.09*t,2.15,(0,.30,0))
        o=torch.where(re,1.,1.)*tapa(x,y_,z,.12)
        return x,y_-.02,C,(1.75*e).clamp(.8,2.2)*o,o

class Cohete(Base):
    "un cohete sale del planeta azul; un satelite espera"
    def arma(s):
        a,b,c,d,e=reparte(.42,.20,.22,.08,.08)
        s.g=(a,b,c,d,e)
        n=a.stop-a.start
        an=(uni(n)-.5)*1.1
        r=uni(n)
        s.an,s.r=an,r
        p=torch.stack([an*3.2,r*3,0*r],1)
        g=fbm(p*1.6,5)
        s.tc=mix(mix(T([.02,.13,.38]),T([.05,.34,.62]),sm(.3,.6,fbm(p*2.7+9,4))[:,None]),T([.95,.97,1.]),sm(.50,.68,g)[:,None])
        n=b.stop-b.start
        h=uni(n)
        th=uni(n)*math.pi
        R=.075*torch.where(h>.74,((1-h)/.26).clamp(0,1)**.62,1.)
        s.cp=torch.stack([R*th.cos(),h*.80,R*th.sin()],1)
        al=uni(n)<.16
        la=torch.sign(uni(n)-.5)
        v=uni(n)
        u=uni(n)
        s.cp=torch.where(al[:,None],torch.stack([la*(.07+.10*u*(1-v)),.0+.24*v-.05*u,0*u],1),s.cp)
        li=(s.cp[:,0]/.075).clamp(-1,1)
        col=torch.where(((h>.74)|((h>.30)&(h<.35)))[:,None],T([.95,.20,.10]),T([.95,.95,.97]))
        col=torch.where(al[:,None],T([.90,.18,.10]),col)
        ve=((s.cp[:,1]-.52)**2+s.cp[:,0]**2).sqrt()
        col=torch.where((ve<.032)[:,None],T([.25,.75,1.]),torch.where((ve<.042)[:,None],T([.3,.32,.38]),col))
        s.cc=col*(.32+.85*(1-(li-.35).abs())).clamp(.15,1.3)[:,None]
        n=c.stop-c.start
        s.fu,s.fr,s.fk=uni(n),nor(n),nor(n)
        n=e.stop-e.start
        k=uni(n)
        u,v=uni(n)-.5,uni(n)-.5
        pa=k<.72
        la=torch.sign(uni(n)-.5)
        X=torch.where(pa,la*(.10+.24*(u+.5)),u*.12)
        Y=torch.where(pa,v*.12,v*.13)
        gr=((torch.frac(X/.04+9)-.5).abs()>.42)|((torch.frac(Y/.04+9)-.5).abs()>.42)
        s.sp=torch.stack([X,Y],1)
        s.sc=torch.where(pa[:,None],torch.where(gr[:,None],T([.55,.62,.75]),T([.08,.20,.62])),T([.95,.72,.30])*(.6+.8*(u+.5))[:,None])
    def haz(s,t,dur):
        a,b,c,d,e=s.g
        x=torch.zeros(N,device=D)
        y=x.clone()
        C=torch.zeros(N,3,device=D)
        z=x.clone()+1.05
        o=x.clone()+1
        R0=3.2
        r=R0-s.r**1.4*1.1
        an=s.an+t*.006
        x[a],y[a]=r*an.sin(),-3.72+r*an.cos()
        pr=1-s.r**1.4
        lz=sm(-.75,.55,s.an*-1.3+.15)
        C[a]=s.tc*(.10+1.0*lz)[:,None]*(.55+.45*pr)[:,None]+((pr**9)*(.25+lz))[:,None]*T([.30,.62,1.])*.8
        v=max(t+1.2,0)
        hx,hy=-.55+.16*v+.012*v*v,-.62+.10*v+.030*v*v
        gi=-.42-.03*v
        R=lambda X,Y:(hx+X*math.cos(gi)-Y*math.sin(gi)*-1*-1,hy+X*math.sin(gi)+Y*math.cos(gi))
        esc=1.05
        x[b],y[b]=R(s.cp[:,0]*esc,s.cp[:,1]*esc)
        C[b]=s.cc
        L=.30+.62*torch.frac(s.fu+t*.35)
        u=torch.frac(s.fu+t*.35)
        an_=.030+.12*u**.8
        x[c],y[c]=R(s.fr*an_,-.02-u*1.15)
        C[c]=mix(T([1.4,1.1,.6]),mix(T([1.2,.42,.08]),T([.20,.22,.32]),sm(.25,.7,u)[:,None]),sm(0,.22,u)[:,None])*((1-u)**1.3*.15)[:,None]
        z[c]=1.4+4*u
        o[c]=0
        n=d.stop-d.start
        an2=(R1[d]-.5)*1.1
        rr=R0+.10*R2[d]**2
        x[d],y[d]=rr*an2.sin(),-3.72+rr*an2.cos()
        C[d]=T([.22,.55,1.])*(.35*(1-R2[d])**2*sm(-.75,.5,-an2*1.3+.2))[:,None]
        z[d]=2.6
        o[d]=0
        g=.5+.05*t
        X,Y=s.sp[:,0]*1.15,s.sp[:,1]*1.15*.72
        x[e]=.92-.02*t+X*math.cos(g)-Y*math.sin(g)
        y[e]=.46+.01*t+X*math.sin(g)+Y*math.cos(g)
        C[e]=s.sc
        return x,y,C,z,o

def figura(HU,k,fin,n=N,lo=None,hi=None,extra=None):
    "escultura de capsulas: puntos en la piel, normal y sombra de contacto"
    def f(p):
        d=None
        for kk,B_ in HU:
            e=junta(conos(p,B_),kk) if kk>0 else conos(p,B_).min(1).values
            d=e if d is None else une(d,e,k)
        return extra(p,d) if extra else d
    A=np.concatenate([np.array(b,float) for _,b in HU])
    lo=(np.minimum(A[:,:3].min(0),A[:,3:6].min(0))-.4) if lo is None else lo
    hi=(np.maximum(A[:,:3].max(0),A[:,3:6].max(0))+.4) if hi is None else hi
    p,m=muestra(f,n,lo,hi,lote=500000,h=.016)
    ao=tapado(f,p,m,.14)
    i=torch.arange(N,device=D)%len(p)
    return p[i],m[i],ao[i]

class Abrazo(Base):
    "dos personas que se abrazan, hechas de luz; sin rostro, son todos"
    def arma(s):
        def f():
            def per(l,al,ca):
                # l=-1 izq mira a la derecha
                X=lambda x:l*x
                H=[(.020,[[X(.115),al*.86,0,X(.100),al*.93,0,.105,.098]]),(.03,[[X(.155),al*.74,0,X(.17),al*.62,0,.055,.085],[X(.185),al*.60,.0,X(.20),al*.30,0,.125,.105],[X(.185),al*.585,.11,X(.185),al*.585,-.11,.075,.075],[X(.20),al*.26,.055,X(.21),al*.26,-.055,.105,.105]]),(.02,[[X(.21),al*.22,.075,X(.215),al*-.14,.080,.088,.060],[X(.215),al*-.14,.08,X(.235),al*-.50,.085,.060,.040],[X(.21),al*.22,-.075,X(.20),al*-.14,-.08,.088,.060],[X(.20),al*-.14,-.08,X(.215),al*-.50,-.085,.060,.040],[X(.235),al*-.52,.085,X(.15),al*-.53,.09,.036,.030],[X(.215),al*-.52,-.085,X(.13),al*-.53,-.09,.036,.030]])]
                return H
            A=per(-1,1.0,0)
            B2=per(1,.93,0)
            br=[(.02,[[-.17,.57,.17,.02,.45,.215,.050,.043],[.02,.45,.215,.27,.42,.16,.043,.034],[.27,.42,.16,.33,.41,.10,.034,.030]]),(.02,[[.17,.53,.17,-.03,.52,.235,.048,.040],[-.03,.52,.235,-.27,.56,.17,.040,.032],[-.27,.56,.17,-.33,.55,.10,.032,.028]])]
            pe=[(.03,[[.135,.93*.955,0,.155,.93*.90,0,.112,.112],[.17,.88,0,.215,.70,0,.100,.075],[.20,.72,.05,.235,.52,.03,.070,.030],[.20,.72,-.05,.235,.54,-.03,.070,.030]]),(.02,[[-.135,.965,0,-.14,.93,0,.108,.105]])]
            return figura(A+B2+br+pe,.012,0)
        s.p,s.m,s.ao=guardado('abrazo',f)
    def haz(s,t,dur):
        p=s.p
        x,y,z,e=cam(p,-.30+.09*t,.0,4.,5.7,(0,.42,0))
        m=rot(rot(s.m,'y',-.30+.09*t),'x',.03)
        o=tapa(x,y,z,.05)
        ri=(1-m[:,2].clamp(0,1))**2.2
        L=nz(T([[-.6,.5,.35]]))[0]
        l=(m@L).clamp(0,1)
        co=mix(T([.95,.42,.16]),T([.30,.42,1.]),sm(-.12,.12,p[:,0])[:,None])
        es=R1**9*2.2
        C=co*(.035+.26*l**1.4*s.ao)[:,None]+T([1.,.78,.44])*(ri*1.05*s.ao)[:,None]+(es*(.7+.3*torch.sin(t*1.3+R3*6.28)))[:,None]*T([1.,.93,.80])
        v=sm(-.62,-.05,p[:,1]+R2*.10)
        return x,y,C*(.03+.97*v)[:,None],torch.where(R1>.97,1.7,1.10)*o*(v>.02),o

# ---- origen de la vida: todo translucido, como luz a traves de una gota
def piel(p,yaw,pit,k=2.0):
    m=rot(rot(p,'y',yaw),'x',pit)
    return m,(1-m[:,2].abs()).clamp(0,1)**k

class Ovulo(Base):
    "muchos llegan; uno solo entra"
    def arma(s):
        a,b,c,d,e=reparte(.22,.13,.20,.40,.05)
        s.g=(a,b,c,d,e)
        s.F=fibn(a.stop-a.start)
        n=b.stop-b.start
        s.I=nz(nor(n,3))*(uni(n,1)**.4)
        s.ig=fbm(s.I*3.2,4)
        n=c.stop-c.start
        K_=170
        ce=fibn(K_)*(.70+.12*uni(K_,1))
        k=torch.randint(K_,(n,),device=D,generator=G)
        s.co=ce[k]+nz(nor(n,3))*(.050+.028*_h(torch.stack([k.float(),k*0.,k*0.],1)))[:,None]
        s.cm=nz(s.co-ce[k])
        M=64
        n=d.stop-d.start
        s.k=torch.randint(M,(n,),device=D,generator=G)
        s.k[:n//22]=0
        s.u=uni(n)
        s.he=uni(n)<.34
        di=fibn(M*2)[torch.randperm(M*2,device=D,generator=G)[:M]]
        di[:,2]*=.75
        di=nz(di)
        di[0]=nz(T([[-.92,.30,.26]]))[0]
        s.di=di
        s.r0=1.15+1.5*uni(M)
        s.r0[0]=2.1
        s.fa=uni(M)*6.28
        s.h=nz(nor(n,3))
    def haz(s,t,dur):
        a,b,c,d,e=s.g
        P=torch.zeros(N,3,device=D)
        C=torch.zeros(N,3,device=D)
        z=torch.ones(N,device=D)
        w=t*.07
        R=.50
        P[a]=s.F*R*(1+.008*torch.sin(3*s.F[:,1]+t*.7))[:,None]
        _,ri=piel(s.F,w,.1,2.6)
        C[a]=(ri*.62+.02)[:,None]*T([1.,.62,.36])
        P[b]=s.I*.46
        C[b]=(.02+.15*sm(.40,.72,s.ig))[:,None]*T([1.,.50,.30])
        z[b]=1.5
        P[c]=s.co*(1+.02*math.sin(t*.5))
        _,r2=piel(s.cm,w,.1,2.)
        C[c]=(.03+.20*r2)[:,None]*T([1.,.74,.42])
        q=t+1.5
        ve=.17
        r=(s.r0-ve*q).clamp_min(.60+.06*torch.sin(s.fa*7))
        en=sua((q-6.0)/2.4)
        r=torch.cat([(T([max(2.1-.255*q,.52)])*(1-en)+.17*en),r[1:]])
        di=s.di[s.k]
        rr=r[s.k]
        n1=nz(torch.linalg.cross(di,T([.2,.9,.3]).expand_as(di)))
        n2=torch.linalg.cross(di,n1)
        u=s.u
        L=.30
        am=.022*u**.7
        fa=u*11-t*5.2+s.fa[s.k]
        cu=di*(rr+.035+u*L)[:,None]+n1*(am*torch.sin(fa))[:,None]+n2*(am*.35*torch.cos(fa))[:,None]+s.h*.0022
        ca=di*rr[:,None]+di*(s.h[:,2]*.030)[:,None]+n1*(s.h[:,0]*.017)[:,None]+n2*(s.h[:,1]*.012)[:,None]
        P[d]=torch.where(s.he[:,None],ca,cu)
        uno=(s.k==0).float()
        co=mix(T([.42,.78,1.]),T([1.,.80,.36]),uno[:,None])
        C[d]=co*torch.where(s.he,.34,.26*(1-u*.7))[:,None]*(1+.9*uno)[:,None]*(1-uno*en*(~s.he).float()*.9)[:,None]
        z[d]=torch.where(s.he,1.05,.8)
        n=e.stop-e.start
        P[e]=nz(nor(n,3)*0+s.h[:n])*(.085*(R1[e]**.5))[:,None]+T([.06,.02,0])
        C[e]=T([1.,.72,.60])*(.035+.05*sua((q-7)/2))
        z[e]=1.3
        x,y,zz,E_=cam(P,w,.1,4.,3.9-.0*t)
        return x,y,C*.95,z*(E_/.98).clamp(.3,2.2),torch.zeros(N,device=D)

class Celulas(Base):
    "una celula, dos, cuatro, ocho, dieciseis"
    def arma(s):
        def relaja(c,r,it=500):
            for _ in range(it):
                d=c[:,None]-c[None]
                l=d.norm(dim=2)+torch.eye(len(c),device=D)*9
                f=(d/l[...,None]*((2*r*.86-l).clamp_min(0))[...,None]).sum(1)
                c=c+f*.12-c*.012
            return c-c.mean(0)
        r=[.50,.385,.310,.248,.200]
        C0=torch.zeros(1,3,device=D)
        E_=[C0]
        ej=[[1.,.12,.1],[.1,1.,.25],[.15,-.2,1.],[.8,.7,-.3]]
        for k in range(4):
            c=E_[-1]
            o=nz(T([ej[k]])+.45*nor(len(c),3))*r[k+1]*.7
            c=torch.stack([c+o,c-o],1).reshape(-1,3)
            E_.append(relaja(c,r[k+1]))
        s.E=[e.repeat_interleave(2**(4-i),0) for i,e in enumerate(E_)]
        s.r=r
        a,b,c,d=reparte(.62,.16,.10,.12)
        s.g=(a,b,c,d)
        n=a.stop-a.start
        s.k=torch.arange(n,device=D)%16
        s.F=fibn(n//16+1)[torch.arange(n,device=D)//16]
        s.F=nz(s.F+.0)
        n=b.stop-b.start
        s.kb=torch.arange(n,device=D)%16
        s.I=nz(nor(n,3))*uni(n,1)**.33
        s.ig=fbm(s.I*4+s.kb[:,None]*3,4)
        n=c.stop-c.start
        s.kc=torch.arange(n,device=D)%16
        s.J=nz(nor(n,3))*uni(n,1)**.5
        s.Z=fibn(d.stop-d.start)
    def haz(s,t,dur):
        a,b,c,d=s.g
        TT=[1.6,5.2,8.8,12.4]
        u=sum(sua((t-q)/3.0) for q in TT)
        i=min(3,int(u))
        f=u-i
        ce=s.E[i]*(1-f)+s.E[i+1]*f
        ra=s.r[i]+(s.r[i+1]-s.r[i])*f
        est=math.sin(f*math.pi)
        w=t*.10
        P=torch.zeros(N,3,device=D)
        C=torch.zeros(N,3,device=D)
        z=torch.ones(N,device=D)
        ho=T([1.,.34,.26])
        fr=T([1.,.62,.22])
        tono=mix(ho,fr,_h(torch.stack([torch.arange(16,device=D)*3.,torch.arange(16,device=D)*0.+2,torch.arange(16,device=D)*0.],1))[:,None])
        q=ce[s.k]+s.F*ra
        P[a]=q
        _,ri=piel(s.F,w,.12,2.4)
        D2=torch.cdist(q,ce)
        ce_=((D2<ra*.985)&(torch.cdist(ce[s.k],ce)>.02)).any(1).float()
        C[a]=tono[s.k]*((ri*.26+.012)*(1-.80*ce_))[:,None]
        P[b]=ce[s.kb]+s.I*ra*.9
        C[b]=tono[s.kb]*(.004+.050*sm(.42,.7,s.ig))[:,None]
        z[b]=1.5
        P[c]=ce[s.kc]+s.J*ra*.26*(1+.25*est)
        C[c]=T([1.,.62,.22])*.034
        z[c]=1.1
        P[d]=s.Z*.66
        _,rz=piel(s.Z,w,.12,5.)
        C[d]=T([.50,.72,1.])*(rz*.30)[:,None]
        z[d]=1.4
        x,y,zz,e=cam(P,w,.12,4.,4.05+.02*t)
        return x,y,C*1.25,z*(e/1.).clamp(.3,2.2),torch.zeros(N,device=D)

class Blasto(Base):
    "la bolita se abre por dentro: nace un hueco y un racimo que sera el cuerpo"
    def arma(s):
        a,b,c,d=reparte(.50,.34,.08,.08)
        s.g=(a,b,c,d)
        n=a.stop-a.start
        s.F=fibn(n)
        ce=nz(fibn(74)+nor(74,3)*.06)
        D2=torch.cdist(s.F,ce).topk(2,largest=False)
        s.bo=sm(0,.075,D2.values[:,1]-D2.values[:,0])
        s.nu=torch.exp(-(D2.values[:,0]/.055)**2)
        K_=34
        c0=nz(nor(K_,3))*uni(K_,1)**.4*.20
        for _ in range(400):
            q=c0[:,None]-c0[None]
            l=q.norm(dim=2)+torch.eye(K_,device=D)*9
            c0=c0+(q/l[...,None]*((.115-l).clamp_min(0))[...,None]).sum(1)*.15-c0*.01
        c0=c0*T([1.25,.80,1.25])+T([0,.36,0])
        n=b.stop-b.start
        k=torch.randint(K_,(n,),device=D,generator=G)
        s.m=nz(nor(n,3))
        s.P=c0[k]+s.m*.072
        n=c.stop-c.start
        k=torch.randint(K_,(n,),device=D,generator=G)
        s.N=c0[k]+nor(n,3)*.013
    def haz(s,t,dur):
        a,b,c,d=s.g
        w=.3+t*.11
        P=torch.zeros(N,3,device=D)
        C=torch.zeros(N,3,device=D)
        z=torch.ones(N,device=D)
        re=.56+.012*t
        P[a]=s.F*(re-.018*(1-s.bo))[:,None]
        _,ri=piel(s.F,w,.15,2.)
        C[a]=T([1.,.60,.46])*((.030+.25*ri)*(.30+.70*(1-s.bo))+.10*s.nu*(.3+ri))[:,None]
        k=re/.60
        P[b]=s.P*k
        _,r2=piel(s.m,w,.15,2.2)
        C[b]=T([1.,.76,.38])*(.012+.085*r2)[:,None]
        P[c]=s.N*k
        C[c]=T([1.,.80,.42])*.10
        n=d.stop-d.start
        P[d]=nz(nor(n,3)*0+s.F[torch.arange(n,device=D)*7%len(s.F)])*re*.93*(R1[d]**.33)[:,None]
        C[d]=T([.35,.55,1.])*.05
        z[d]=2.4
        x,y,zz,e=cam(P,w,.15,4.,3.9)
        return x,y,C*1.2,z*(e/1.).clamp(.3,2.2),torch.zeros(N,device=D)

def curva(P,n=40):
    "Catmull-Rom con radio"
    P=np.array(P,float)
    Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]])
    R=[]
    for u in np.linspace(0,len(P)-1-1e-6,n):
        i=int(u)
        f=u-i
        a,b,c,d=Q[i:i+4]
        R.append(.5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3))
    R=np.array(R)
    return [[*R[i,:3],*R[i+1,:3],R[i,3],R[i+1,3]] for i in range(n-1)]

def carne(s,t,yaw,pit,f,cen,luz,co1,co2,o_=.0,z0=1.05):
    x,y,z,e=cam(s.p,yaw,pit,4.,f,cen)
    m=rot(rot(s.m,'y',yaw),'x',pit)
    v=(m[:,2]>-.05).float()
    ta=tapa(x,y,z,.05)
    ri=(1-m[:,2].clamp(0,1))**1.7
    L=nz(T([luz]))[0]
    l=(m@L)
    lu=sm(-.35,1.,l)
    if not hasattr(s,'ven'):
        q=s.p
        d=fbm(q*4.2+3,4)*2.6
        a=torch.frac(fbm(q*3.1+d[:,None]*.5+7,4)*6.5)
        s.ven=torch.exp(-((a-.5)/.045)**2)*sm(.42,.62,fbm(q*2.3+21,3))
        s.man=fbm(q*7+5,4)-.5
        s.por=fbm(q*46,2)-.5
    lu=(lu+s.por*.07+s.man*.05).clamp(0,1)
    fi=(1-s.ao).clamp(0,1)
    C=mix(co1,co2,(lu*s.ao)[:,None])*(.09+.92*lu**1.35*s.ao**1.3)[:,None]*(1+s.man*.18)[:,None]+(ri**1.35*(.22+.75*sm(-.5,.7,l)))[:,None]*T([1.,.52,.26])*.95+(fi*.16)[:,None]*T([1.,.16,.07])
    C=C*(1-s.ven[:,None]*T([.05,.17,.15]))
    return x,y,C,z0*v*ta*(e/(f/4)),v*ta

class Embrion(Base):
    "cuatro o cinco semanas: el cuerpo es una letra C con su corazon"
    def arma(s):
        def f():
            c=curva([(.10,.30,0,.150),(-.10,.42,0,.165),(-.30,.30,0,.125),(-.40,.06,0,.118),(-.38,-.20,0,.118),(-.22,-.42,0,.098),(.02,-.48,0,.070),(.18,-.38,0,.045),(.22,-.24,0,.022)],46)
            so=[]
            for i in range(9,40):
                q=c[i]
                so+= [[q[0]*1.10,q[1]*1.10,l*.050,q[0]*1.10,q[1]*1.10,l*.062,.030*min(1,q[6]/.08),.030*min(1,q[6]/.08)] for l in(-1,1)] if i%2==0 else []
            ca=[[.10,.24,0,.17,.16,0,.115,.085],[.02,.12,.05,.06,.04,.05,.045,.036],[.02,.12,-.05,.06,.04,-.05,.045,.036],[-.06,.03,.05,-.02,-.03,.05,.036,.028],[-.13,-.02,0,-.10,-.10,0,.125,.120]]
            li=[[-.24,-.06,.10,-.13,-.09,.17,.055,.040],[-.24,-.06,-.10,-.13,-.09,-.17,.055,.040],[-.14,-.36,.08,-.05,-.28,.13,.050,.036],[-.14,-.36,-.08,-.05,-.28,-.13,.050,.036]]
            return figura([(.018,c),(.02,ca),(.012,li),(.010,so)],.030,0)
        s.p,s.m,s.ao=guardado('embrion',f)
        p=s.p
        s.oj=torch.exp(-(((p-T([.13,.32,.115]))/.038).norm(dim=1))**4)+torch.exp(-(((p-T([.13,.32,-.115]))/.038).norm(dim=1))**4)
        s.cz=torch.exp(-((p-T([-.10,-.06,.05])).norm(dim=1)/.115)**2)
    def haz(s,t,dur):
        x,y,C,z,o=carne(s,t,.42+.05*t,.05,4.5,(-.08,-.03,0),[-.5,.55,.65],T([.62,.16,.14]),T([1.,.66,.50]))
        C=C*(1-.80*s.oj)[:,None]
        la=.55+.45*math.sin(t*4.4)**2*math.exp(-0.)
        C=C+(s.cz*(.35+.35*math.sin(t*3.6)))[:,None]*T([1.,.22,.12])
        return x,y,C,z,o

class Feto(Base):
    "ya es alguien: duerme encogido, con la mano cerca de la cara"
    nac=False
    def arma(s):
        def f():
            tr=curva([(.00,.13,0,.115),(-.13,.02,0,.165),(-.20,-.16,0,.182),(-.15,-.36,0,.180),(-.02,-.48,0,.150)],22)
            ca=[[-.02,.40,0,-.06,.42,0,.262,.262],[.085,.27,0,.10,.25,0,.165,.150],[.13,.175,0,.155,.165,0,.080,.066]]
            na=[[.232,.315,0,.262,.265,0,.018,.030],[.262,.262,0,.262,.262,0,.031,.031]]
            bo=[[.246,.205,0,.246,.205,0,.034,.034],[.236,.172,0,.236,.172,0,.032,.032],[.205,.118,0,.205,.118,0,.048,.048]]
            me=[[.155,.225,l*.105,.155,.225,l*.105,.082,.082] for l in(-1,1)]
            or_=[[-.075,.33,l*.248,-.085,.265,l*.232,.042,.026] for l in(-1,1)]
            br=[]
            pi=[]
            for l in(-1,1):
                br+=[[-.09,.01,l*.165,-.02,-.17,l*.225,.066,.055],[-.02,-.17,l*.225,.155,-.05,l*.150,.055,.040],[.155,-.05,l*.150,.195,.02,l*.115,.038,.046]]
                br+=[[.20,.03,l*.115+k*.020,.235+.004*k,.085-abs(k)*.006,l*.100+k*.018,.0165,.0125] for k in(-1.5,-.5,.5,1.5)]
                pi+=[[-.05,-.46,l*.105,.20,-.24,l*.175,.110,.080],[.20,-.24,l*.175,.10,-.50,l*.120,.075,.048],[.10,-.51,l*.115,.215,-.565,l*.095,.043,.036]]
                pi+=[[.225,-.563,l*.095+k*.017,.246,-.563,l*.095+k*.018,.0150-.0012*k*l,.013] for k in(-2,-1,0,1,2)]
            def ex(p,d):
                for l in(-1,1):
                    e=elip(p,[.182,.312,l*.095],[.040,.034,.050])
                    d=une(d,e,.022)  # parpado cerrado
                return d
            return figura([(.020,tr),(.035,ca),(.012,na),(.016,bo),(.02,me),(.012,or_),(.012,br),(.014,pi)],.026,0,extra=ex)
        s.p,s.m,s.ao=guardado('feto',f)
        p=s.p
        s.pa=sum(torch.exp(-((((p[:,1]-(.303-.35*(p[:,2].abs()-.095)**2*20*.2))/.0048))**2))*torch.exp(-((p[:,2]-l*.095)/.042)**4)*(p[:,0]>.15) for l in(-1,1))
        s.bc=torch.exp(-((p[:,1]-.189)/.005)**2)*torch.exp(-(p[:,2]/.042)**4)*(p[:,0]>.2)
        # cordon y bolsa
        a,b,c=reparte(.86,.05,.09)
        s.g=(a,b,c)
        cu=T(curva([(.02,-.16,.0,.03),(.22,-.13,.10,.03),(.40,-.28,.05,.03),(.52,-.10,-.10,.03),(.66,-.26,-.22,.03),(.86,-.20,-.35,.03)],200))
        n=b.stop-b.start
        u=uni(n)
        i=(u*198).long()
        f=u*198-i
        q=cu[i,:3]*(1-f[:,None])+cu[i,3:6]*f[:,None]
        th=uni(n)*6.283
        s.cm=torch.stack([th.cos()*.3,th.cos(),th.sin()],1)
        s.co=q+s.cm*.024*(1+.16*torch.sin(th*2+u*75))[:,None]
        s.cv=torch.sin(th*2+u*75)
        s.S=fibn(c.stop-c.start)
    def haz(s,t,dur):
        yaw,pit=-.62+.055*t,.04
        C2=(T([.80,.30,.22]),T([1.,.76,.60])) if not s.nac else (T([.86,.40,.28]),T([1.,.84,.68]))
        x,y,C,z,o=carne(s,t,yaw,pit,4.35 if not s.nac else 4.9,(.0,-.06,0),[.45,.60,.66],*C2)
        C=C*(1-.62*s.pa.clamp(0,1)-.35*s.bc.clamp(0,1))[:,None]
        a,b,c=s.g
        if not s.nac:
            X,Y,Z,e=cam(s.co,yaw,pit,4.,4.35,(0,-.06,0))
            x[b],y[b]=X,Y
            m=rot(s.cm,'y',yaw)
            C[b]=mix(T([.62,.20,.24]),T([.86,.66,.70]),(.5+.5*s.cv)[:,None])*(.35+.65*m[:,2].clamp(0,1))[:,None]
            z[b]=1.05*(m[:,2]>-.1)
            o[b]=(m[:,2]>-.1).float()
            X,Y,Z,e=cam(s.S*T([.98,.82,.8]),t*.03,0,4.,4.35)
            _,ri=piel(s.S,t*.03,0,4.5)
            x[c],y[c]=X,Y
            C[c]=T([1.,.46,.34])*(ri*.32+.006)[:,None]*(.6+.8*sm(.4,.7,fbm(s.S*3+4,3)))[:,None]
            z[c]=1.9
            o[c]=0
        return x,y,C,z,o

class Nacido(Feto):
    nac=True

CL=dict(piramide=Piramide,barco=Barco,ciudad=Ciudad,cohete=Cohete,abrazo=Abrazo,ovulo=Ovulo,celulas=Celulas,blasto=Blasto,embrion=Embrion,feto=Feto,nacido=Nacido)

def hace(n,dur=9):
    return CL[n]()

if __name__=='__main__':
    import esc2
    CL=esc2.CL
    hace=lambda n:CL[n]()
    LZ=Lienzo()
    FO=fondo()
    S=sys.argv[1]
    R=[]
    for q in sys.argv[2:]:
        n,t=q.split(':')
        o=hace(n)
        x,y,c,z,op=o.da(float(t),9)
        b,a,l=LZ.pinta(x,y,c.clamp(0,6),z,op)
        fo=Fn.interpolate(FO[None],size=(720,1280),mode='area')[0]
        im=fo*(1-a)+b*a
        br=LZ.borra(Fn.avg_pool2d((im*a+l).clamp(0,3)[None],8)[0],3.2)
        br=Fn.interpolate(br[None],size=(720,1280),mode='bicubic')[0].clamp_min(0)
        l=l+br*.16
        im=1-(1-im.clamp(0,1))*torch.exp(-1.15*l)
        i=(im.clamp(0,1).permute(1,2,0)*255).byte().cpu().numpy()[:,:,::-1].copy()
        i=cv2.resize(i,(960,540),interpolation=3)
        cv2.putText(i,q,(8,24),0,.7,(0,255,255),2)
        R.append(i)
        print(q,flush=True)
        del o
        torch.cuda.empty_cache()
    while len(R)%2:
        R.append(R[0]*0)
    cv2.imwrite(S,np.vstack([np.hstack(R[k:k+2]) for k in range(0,len(R),2)]),[1,88])
