import sys
sys.path.insert(0,'C:/PROYECTO/motor/v10')
from motor import *
S12=['capricornio','acuario','piscis','aries','tauro','geminis','cancer','leo','virgo','libra','escorpion','sagitario']
H9='C:/PROYECTO/salida/LA-HISTORIA-9.mp4'

def orden(x,y,n=96):
    "ordena por columnas y luego por alto: asi los vecinos vuelan juntos"
    m=len(x)
    a=torch.argsort(x)
    c=torch.empty(m,dtype=torch.long,device=D)
    c[a]=torch.arange(m,device=D)*n//m
    return torch.argsort(c.double()*10+(y.double()-y.min())/(y.max()-y.min()+1e-6))

OU=orden(XB,YB)
INV=torch.empty(N,dtype=torch.long,device=D)
INV[OU]=torch.arange(N,device=D)

def empareja(P):
    "indice de la nube que le toca a cada punto; si sobran puntos se repiten y se reparte la luz"
    n=len(P)
    i=torch.arange(N,device=D)%n if n<N else torch.randperm(n,device=D,generator=G)[:N]
    i=i[orden(P[i,0],P[i,1])]
    return i[INV],min(1.,n/N)

def dir_(p,yaw=0,pit=0):
    return rot(rot(p,'y',yaw),'x',pit)

class Signo:
    def __init__(s,n,esc=.86):
        s.n,s.esc,s.p=n,esc,None
    def carga(s):
        p,_,e,c=lee('g-'+s.n)
        p=T(p.copy())
        i,s.k=empareja(p)
        s.p=p[i]
        s.e=T(e.copy())[i]
        s.c=T(c.copy())[i]
        s.est=(s.e>=.5).float()
        s.z=((s.e%.5)*1.2*1.61*1.12).clamp(.16,4)*(.72+.28*s.est)+.0
        s.p=s.p+nor(N,3)*.0012
        s.sub=s.p[:,1]
    def da(s,t,dur):
        if s.p is None:
            s.carga()
        p=dir_(s.p,.20*math.sin((t-dur*.5)*.32),.05*math.sin(t*.4))
        q=5/(5-p[:,2])*s.esc*(1+.012*t)
        v=sua((t+.4)*.36-R2*.35)
        tw=.86+.14*torch.sin(t*1.1+R3*6.283)
        c=s.c*(s.k*2.55*torch.where(s.est>.5,torch.full_like(v,1.),v)*tw)[:,None]
        return p[:,0]*q,p[:,1]*q+.02,c,s.z*q/s.esc*1.05,torch.zeros(N,device=D)

def luz_de(c,k=1.):
    return c*k

MU={}

def mundo(n):
    if n in MU:
        return MU[n]
    MU[n]=T(cv2.imread(B+(f'web/mundo/{n}.jpg' if n!='tierra' else 'web/tierra.jpg'))[:,:,::-1].copy()).permute(2,0,1)[None]/255
    if n=='tierra':
        # el polo venia en noche polar: hielo suave
        h,w=MU[n].shape[2:]
        la=torch.linspace(90,-90,h,device=D)[:,None].expand(h,w)
        k=sm(.16,.02,MU[n][0].max(0).values)*sm(56,68,la.abs())
        k=torch.maximum(Fn.avg_pool2d(k[None,None],41,1,20)[0,0],sm(50,56,la))
        pf=MU[n][0].max(0).values.mean(1,keepdim=True)
        MU[n]=(MU[n]*torch.where(la[:,:1]>40,(.76/pf).clamp(1,3.4),torch.ones_like(pf))[None,None]).clamp(0,1)
        ru=fbm(torch.stack([la*.12,torch.linspace(0,20,w,device=D)[None].expand(h,w),la*0],-1).reshape(-1,3)[::1],3).reshape(h,w)
        MU[n]=MU[n]*(1-k)+k*(.52+.30*ru)*T([.86,.93,1.])[None,:,None,None]
    return MU[n]

def fib(n):
    i=torch.arange(n,device=D).double()+.5
    f=torch.acos(1-2*i/n)
    a=(math.pi*(1+5**.5)*i)%(2*math.pi)
    return torch.stack([f.sin()*a.cos(),f.cos(),f.sin()*a.sin()],1).float()

# nombre, radio, inclinacion, giro, anillos, lunas [(nombre, radio, distancia, fase, alto)], segundos
VIA=[('sol',.74,.1,.05,0,[],9.),('mercurio',.40,.02,.10,0,[],4.2),('venus',.52,.05,-.08,0,[],4.4),('tierra',.55,.41,.16,0,[('luna',.13,.92,.5,.18)],5.2),('marte',.48,.44,.15,0,[('fobos',.055,.74,2.6,.12),('deimos',.04,.95,.4,-.14)],5.0),('jupiter',.66,.05,.24,0,[('io',.075,.86,3.6,.05),('europa',.066,1.02,5.6,-.12),('ganimedes',.10,1.18,2.5,.14),('calisto',.092,1.36,.2,-.05)],8.0),('saturno',.46,.46,.22,1,[('encelado',.04,1.02,3.9,.24),('rea',.055,1.20,.4,-.27),('titan',.10,1.38,2.5,.30)],8.0),('urano',.45,1.70,.14,0,[('miranda',.045,.70,2.4,.14),('titania',.06,.94,.3,-.16)],4.6),('neptuno',.47,.49,.15,0,[('triton',.07,.84,.5,.16)],4.6)]

class Solar:
    def __init__(s,vel=1.):
        s.n1=int(N*.46)
        s.F=fib(s.n1)
        s.nl=N//2-s.n1
        s.Fl=fib(s.nl//4)
        s.t0=np.cumsum([0]+[v[6] for v in VIA])
        s.X=np.arange(len(VIA))*3.9
        s.pol=None
    def cuerpo(s,F,n,r,inc,ang,cx,cy,L,anillo=False,amb=.035,tilt=.22):
        p=rot(rot(F,'y',ang),'z',inc)
        p=rot(p,'x',tilt)
        fr=p[:,2]>0
        la=F[:,1].clamp(-1,1).asin()
        lo=torch.atan2(F[:,0],F[:,2])
        g=torch.stack([lo/math.pi,-la/(math.pi/2)],1).view(1,1,-1,2)
        c=Fn.grid_sample(mundo(n),g,align_corners=False,padding_mode='border')[0,:,0].T
        if n=='sol':
            lz=(.55+.75*p[:,2].clamp_min(0)**.5)
            c=c*lz[:,None]*T([1.5,1.22,.95])
        else:
            d=(p@L)
            lz=sm(-.08,.9,d)**.85*1.22+amb
            c=c*lz[:,None]+((1-p[:,2].clamp(0,1))**3*sm(-.1,.6,d)*.22)[:,None]*T([.55,.72,1.])
        o=torch.ones(len(F),device=D)
        if anillo:
            nn=rot(rot(T([[0,1.,0]]),'z',inc),'x',.22)[0]
            tt=-(p@nn)/nn[2]
            q=p+tt[:,None]*T([0,0,1.])
            o=1-s.dens(q.norm(dim=1))*(tt>0)*.97
        return cx+p[:,0]*r,cy+p[:,1]*r,c,o*fr,p
    def dens(s,r):
        k=T([0,1.22,1.24,1.5,1.53,1.93,1.95,2.02,2.04,2.2,2.27,2.29,9])
        v=T([0,0,.18,.25,.75,.95,.06,.06,.62,.55,.5,0,0])
        i=torch.searchsorted(k,r.contiguous()).clamp(1,len(k)-1)
        u=((r-k[i-1])/(k[i]-k[i-1])).clamp(0,1)
        return (v[i-1]+(v[i]-v[i-1])*u)*(.86+.14*torch.sin(r*95)*torch.sin(r*37))
    def da(s,t,dur):
        t=min(max(t,-1.5),s.t0[-1]+1.4)
        u=0
        nb=len(VIA)
        for k in range(1,nb):
            u+=sua((t-(s.t0[k]-1.15))/2.9)
        k0=int(min(nb-1,math.floor(u+1e-6)))
        fr=u-k0
        cam=u*3.9
        x=torch.zeros(N,device=D)+9
        y=x*0
        c=torch.zeros(N,3,device=D)
        z=torch.full((N,),1.02,device=D)
        o=x*0+1
        pr=[(k0,k0%2)]+([(k0+1,(k0+1)%2)] if k0+1<nb else [])
        for k,sl in pr:
            n,r,inc,gi,an,lu,du=VIA[k]
            a=sl*(N//2)
            cx=s.X[k]-cam
            cy=.02+.03*math.sin(t*.3+k)
            L=nz(T([[-.72,.30,.62]]))[0]
            ang=t*gi+k*1.3
            ac=1+.10*sua((t-s.t0[k])/max(du,1))
            r=r*ac
            F=s.F
            if an:
                nr=int(s.n1*.42)
                F=s.F[torch.arange(s.n1-nr,device=D)*s.n1//(s.n1-nr)]
                X_,Y_,C_,O_,_=s.cuerpo(F,n,r,inc,ang,cx,cy,L,True)
                q=slice(a,a+len(F))
                x[q],y[q],c[q],z[q]=X_,Y_,C_*T([1.05,1.,.92]),torch.where(O_>.02,1.02,0.)
                o[q]=O_
                if s.pol is None:
                    rr=torch.cat([(1.22+1.07*uni(60000)) for _ in range(12)])
                    rr=rr[uni(len(rr))<s.dens(rr)*rr/2.3][:nr]
                    th=uni(len(rr))*2*math.pi
                    s.pol=(rr,th)
                rr,th=s.pol
                th=th+t*.35/rr**1.5
                p=torch.stack([rr*th.cos(),0*rr,rr*th.sin()],1)
                p=rot(rot(p,'z',inc),'x',.22)
                det=(p[:,2]<0)&(p[:,:2].norm(dim=1)<1)
                som=((p-(p@L)[:,None]*L).norm(dim=1)<1)&((p@L)<0)
                br=(.62+.38*s.dens(rr))*torch.where(som,.12,1.)
                cc=T([.97,.84,.64])[None]*br[:,None]*(.9+.2*torch.sin(rr*60))[:,None]
                q=slice(a+len(F),a+len(F)+len(rr))
                x[q],y[q],c[q],z[q]=cx+p[:,0]*r,cy+p[:,1]*r,cc,torch.where(det,0.,.92)
            else:
                X_,Y_,C_,O_,_=s.cuerpo(F,n,r,inc,ang,cx,cy,L)
                q=slice(a,a+s.n1)
                x[q],y[q],c[q],z[q]=X_,Y_,C_,torch.where(O_>0,1.02,0.)
            m=s.nl//4
            for j in range(4):
                q=slice(a+s.n1+j*m,a+s.n1+(j+1)*m)
                if n=='sol':
                    # corona de luz
                    e=slice(q.start,q.stop)
                    an_=R1[e]*2*math.pi
                    rr=r*(1.0+.02*R2[e]+.42*R3[e]**2.2*(.5+.5*torch.sin(an_*5+t*.12+j)**2))
                    x[e],y[e]=cx+rr*an_.cos(),cy+rr*an_.sin()
                    c[e]=T([1.,.50,.14])*(.55*(1-R3[e])**2)[:,None]
                    z[e]=2.6
                    o[e]=0
                elif j<len(lu):
                    ln,lr,ld,fa,al=lu[j]
                    w=fa+t*.10/ld
                    X_,Y_,C_,O_,_=s.cuerpo(s.Fl,ln,lr*ac,.1,t*.1+j,cx+ld*math.cos(w),cy+al+.10*math.sin(w),L)
                    x[q],y[q],c[q]=X_,Y_,C_
                    z[q]=torch.where(O_>0,.95 if lr>.05 else .7,0.)
                else:
                    z[q]=0
        return x,y,c,z,o

class Galaxia:
    "Via Lactea dibujada con cuentas: barra, brazos, polvo y nubes rosas. Sale una sola vez"
    def __init__(s):
        a=uni(N)
        r=torch.where(a<.20,nor(N).abs()*.16,(-torch.log(1-uni(N)*.985))*.36+.05).clamp(0,1.75)
        br=torch.randint(4,(N,),device=D,generator=G).float()
        th=br*math.pi/2+torch.log(r.clamp_min(.05)/.25)*3.6+nor(N)*(.20+.10*(1-r).clamp(0,1))*torch.where(uni(N)<.7,1.,3.4)
        bar=(a>.2)&(a<.29)
        x,z=r*th.cos(),r*th.sin()
        x=torch.where(bar,nor(N)*.21,x)
        z=torch.where(bar,nor(N)*.06,z)
        y=nor(N)*(.012+.075*torch.exp(-(r/.16)**2))
        s.p=torch.stack([x,y,z],1)
        R=s.p[:,[0,2]].norm(dim=1)
        f=fbm(s.p*T([4,1,4])+7,4)
        c=mix(T([1.,.80,.52]),T([.46,.64,1.]),sm(.10,.75,R)[:,None])
        ro=(uni(N)<.10)&(f>.52)&(R>.2)
        c=torch.where(ro[:,None],T([1.,.26,.46]),c)
        s.c=c*(.10+.55*uni(N)**5+.25*torch.exp(-(R/.2)**2))[:,None]*(.35+1.3*sm(.36,.62,f))[:,None]
        s.z=torch.where(uni(N)>.985,1.5,torch.where(uni(N)<.10,3.4,.75))
        s.c=torch.where((s.z>3)[:,None],s.c*.18,s.c)
        i=orden(s.p[:,0],-s.p[:,2])[INV]
        s.p,s.c,s.z=s.p[i],s.c[i],s.z[i]
    def da(s,t,dur):
        p=dir_(s.p,t*.035+.3,.78-.012*t)
        q=3/(3-p[:,2]*1.0)*(.98+.012*t)
        return p[:,0]*q,p[:,1]*q,s.c*1.25,s.z*q,torch.zeros(N,device=D)

class Rueda:
    "los doce signos juntos; se prenden en orden, ninguno se toca"
    def carga(s):
        J=json.load(open(B+'web/nube/rueda.json'))
        P=[]
        C=[]
        Z=[]
        M=[]
        m=N//12
        for k,n in enumerate(S12):
            p,_,e,c=lee('g-'+n)
            p,e,c=T(p.copy()),T(e.copy()),T(c.copy())
            i=torch.randperm(len(p),device=D,generator=G)[:m]
            x,y,w=J[n]
            q=5/(5-p[i,2])*w*840/1080/1.10
            P.append(torch.stack([p[i,0]*q+x*1.0,p[i,1]*q+y],1))
            C.append(c[i]*len(p)/m)
            Z.append((e[i]%.5)*1.2*1.61)
            M.append(torch.full((m,),float(k),device=D))
        P,C,Z,M=[torch.cat(v+[v[0][:N-12*m]]) for v in(P,C,Z,M)]
        i=orden(P[:,0],P[:,1])[INV]
        s.p,s.c,s.z,s.m=P[i],C[i],Z[i],M[i]
    def da(s,t,dur):
        if not hasattr(s,'p'):
            s.carga()
        v=sua((t-s.m*1.15)*.5+.2-R2*.2)
        tw=.88+.12*torch.sin(t*.9+R3*6.283)
        a=0.
        e=.90+.0022*t
        return s.p[:,0]*e,s.p[:,1]*e,s.c*((.10+.90*v)*tw*.48)[:,None],(s.z*.62).clamp(.16,3),torch.zeros(N,device=D)

class TierraSola:
    "la Tierra real de cerca; el punto dorado queda en Guadalajara"
    def __init__(s):
        s.F=fib(int(N*.90))
        s.at=N-len(s.F)
        s.S=Solar.__new__(Solar)
    def da(s,t,dur):
        r=.60+.045*t+.0016*t*t
        L=nz(T([[-.50,.42,.72]]))[0]
        ang=-1.98+.026*t
        x,y,c,o,_=s.S.cuerpo(s.F,'tierra',r,-.10,ang,0,-.02,L,amb=.05,tilt=-.24)
        n=s.at
        an=R1[:n]*6.2832
        rr=r*(.995+.10*R2[:n]**2.2)
        lz=sm(-.9,.6,-(an.cos()*.8-an.sin()*.45))
        c2=mix(T([.45,.76,1.]),T([.10,.30,1.]),R2[:n][:,None])*(.085*(1-R2[:n])**2*lz)[:,None]
        p=T([[math.cos(.361)*math.sin(-1.804),math.sin(.361),math.cos(.361)*math.cos(-1.804)]])
        p=rot(rot(rot(p,'y',ang),'z',-.10),'x',-.24)[0]
        s.oro=(float(p[0])*r,-.02+float(p[1])*r)
        return torch.cat([x,rr*an.cos()]),torch.cat([y,-.02+rr*an.sin()]),torch.cat([(c**1.18)*.98,c2]),torch.cat([torch.where(o>0,torch.full_like(o,1.05),0*o),torch.full((n,),2.6,device=D)]),torch.cat([o,torch.zeros(n,device=D)])

PO=None

def polo(I,t9):
    "la Tierra de la palma, en la 9, tenia el polo negro: aqui se le pone su hielo con la luz que tenga alrededor"
    global PO
    if not 366.5<t9<402:
        return I
    if PO is None:
        PO=torch.load('C:/PROYECTO/motor/v10/polo.pt')
        yy,xx=torch.meshgrid(torch.linspace(1,-1,720,device=D),torch.linspace(-1.7778,1.7778,1280,device=D),indexing='ij')
        PO['x'],PO['y']=xx,yy
        PO['c']=PO['c'].numpy()
        PO['r2']=torch.rand(1,1,16,16,device=D,generator=torch.Generator(D).manual_seed(5))
    k=min(1,max(0,(t9-376.2)/1.6))
    k=k*k*(3-2*k)
    i=min(len(PO['c'])-1,max(0,round((t9-PO['t0'])*24)))
    c=PO['c'][i]
    cx,cy,r=[float(q) for q in(c[0]-1.7778,1-c[1],c[2]*.968)]
    cx,cy,r=cx+(-.006-cx)*k,cy+(0-cy)*k,r+(.773-r)*k
    u,v=(PO['x']-cx)/r,(PO['y']-cy)/r
    q=u*u+v*v
    z=(1-q).clamp_min(0).sqrt()
    la=torch.asin((v*math.cos(.24)+z*math.sin(.24)).clamp(-1,1))*57.2958
    de=1-sm(.93,1.0,q)
    w=sm(35,47.5,la)*de
    an=((la>30)&(la<42)&(q<.8)).float()
    if an.sum()<20:
        return I
    L=I.mean(0)
    b=float(torch.quantile(L[an>0],.45))
    b=min(b,.74)
    X=u
    Z=z*math.cos(.24)-v*math.sin(.24)
    gi=(t9-376)*.15
    X,Z=X*math.cos(gi)-Z*math.sin(gi),X*math.sin(gi)+Z*math.cos(gi)
    nb=0
    for o_ in range(4):
        nb=nb+Fn.grid_sample(PO['r2'],torch.stack([(X*(.42*2**o_)+.37*o_),(Z*(.42*2**o_)+.61*o_)],-1)[None],mode='bicubic',padding_mode='reflection',align_corners=False)[0,0]*.5**o_
    hi=T([.95,.985,1.03])[:,None,None]*b*(.80+.36*nb)*(.62+.38*z)[None]
    e=sua((t9-366.5)/1.5)*(1-sua((t9-398.5)/3.2))
    return I+(1-I.clamp(0,1))*0+(torch.maximum(I,hi)-I)*w*e

class Densa(Toma):
    "una toma de puntos de la 9 con los huecos rellenos: misma mano, mas viva"
    def __init__(s,*a,sat=1.25,luz2=1.25,**k):
        super().__init__(*a,**k)
        s.sat,s.luz2=sat,luz2
    def da(s,t,dur):
        q=s.v.lee
        f=s
        class V_:
            def lee(_,t):
                I=q(t)
                w=(I.max(0,keepdim=True).values*7-.25).clamp(0,1)
                A=LZ_.borra(torch.cat([I*w,w]),1.15)
                J=A[:3]/A[3:].clamp_min(.05)*sm(.10,.42,A[3:])
                J=torch.maximum(J,I)
                J=polo(J,f.v0.t0+t)
                l=J.mean(0,keepdim=True)
                return ((l+(J-l)*f.sat)*f.luz2).clamp(0,1)
        v=s.v0=s.v
        s.v=V_()
        r=Toma.da(s,t,dur)
        s.v=v
        return r

LZ_=Lienzo()

def tm(n,**k):
    return Toma(B+f'v10/tomas/{n}.mp4',**k)

def d9(t0,vel=1.,**k):
    return Densa(H9,t0=t0,vel=vel,rel=.0,zoom=(1.,1.),negro=k.pop('negro',True),**k)

def p9(t0,vel=1.,**k):
    return Toma(H9,t0=t0,vel=vel,rel=.0,zoom=(1.,1.),negro=k.pop('negro',True),**k)
