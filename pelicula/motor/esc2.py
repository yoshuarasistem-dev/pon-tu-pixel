# Barco, cohete, ciudad y recien nacido con detalle de verdad (los primeros salieron de juguete)
import sys
sys.path.insert(0,'C:/PROYECTO/motor/v10')
from esculturas import *
from motor import _h

def sup(f,n):
    "puntos parejos sobre una superficie f(u,v), con su normal"
    m=int(n*1.6)+64
    u,v=uni(m),uni(m)
    e=2e-3
    p=f(u,v)
    x=torch.linalg.cross(f(u+e,v)-p,f(u,v+e)-p)
    a=x.norm(dim=1)
    i=torch.multinomial(a+1e-12,n,replacement=True,generator=G)
    return p[i],nz(x[i]),u[i],v[i]

def tubo(A,B_,r0,r1,n):
    A,B_=T(A),T(B_)
    d=nz((B_-A)[None])[0]
    q=nz(torch.linalg.cross(d,T([.31,.17,.93]))[None])[0]
    w=torch.linalg.cross(d,q)
    u=uni(n)
    a=uni(n)*6.2832
    m=q*a.cos()[:,None]+w*a.sin()[:,None]
    return A+(B_-A)*u[:,None]+m*(r0+(r1-r0)*u)[:,None],m,u,a

def raya(P_,n,g=.0012):
    "cuerdas: lista de (A,B)"
    P_=T(P_)
    l=(P_[:,3:]-P_[:,:3]).norm(dim=1)
    k=torch.multinomial(l,n,replacement=True,generator=G)
    u=uni(n,1)
    return P_[k,:3]*(1-u)+P_[k,3:]*u+nor(n,3)*g

class Junta:
    def __init__(s):
        s.l=[]
    def mas(s,p,m,c,k=0.,z=1.):
        n=len(p)
        s.l.append((p,m,c if c.dim()==2 else c.expand(n,3),torch.full((n,),float(k),device=D),torch.full((n,),float(z),device=D) if not torch.is_tensor(z) else z))
    def fin(s):
        return [torch.cat([a[i] for a in s.l]) for i in range(5)]

class Barco2(Base):
    "un galeon con la luna detras: tablas, velas infladas, cuerdas, ventanas encendidas y mar con reflejo"
    MA=[(.50,1.00),(-.04,1.16),(-.56,.84)]
    def arma(s):
        w=lambda X:.255*torch.where(X>0,1-X.clamp_min(0)**2.5,1-.26*(-X).clamp_min(0)**2.4).clamp_min(.0)
        S_=lambda X:.215+.07*X**2+.215*sm(.47,.55,-X)+.07*sm(.76,.80,-X)+.085*sm(.56,.63,X)
        s.w=w
        J=Junta()
        nt=int(N*.60)
        q=lambda a:int(nt*a)
        for l in(-1,1):
            def h(u,v,l=l):
                X=u*2-1
                k=-.17+.15*X.clamp_min(0)**5
                y=k+(S_(X)-k)*v
                z=l*w(X)*(torch.sin((v*1.35).clamp(.002,1)*math.pi/2)**.62)*(1-.20*sm(.62,1.,v))
                return torch.stack([X+.13*v*sm(.35,1.,X),y,z],1)
            p,m,u,v=sup(h,q(.19))
            m=m*torch.sign((m[:,2]*l))[:,None]
            X,Y=p[:,0],p[:,1]
            ta=torch.frac(Y/.0235+20)
            ju=(torch.frac(X/.21+(Y/.0235).floor()*.37)-.5).abs()
            ve=fbm(p*T([5,60,5]),4)
            c=mix(T([.20,.095,.040]),T([.60,.33,.145]),ve[:,None])
            c=c*(.45+.55*sm(0,.16,torch.minimum(ta,1-ta)))[:,None]*(.6+.4*sm(0,.012,.5-ju))[:,None]
            top=S_(X)
            wa=((Y-.085).abs()<.011)|((Y-.185).abs()<.010)|((top-Y).abs()<.013)
            c=torch.where(wa[:,None],T([.055,.035,.028]),c)
            oc=(Y>.196)&(Y<top-.014)
            c=torch.where(oc[:,None],c*T([1.35,1.12,.62]),c)
            cu=((Y-.052).abs()<.0)
            px=torch.frac(X/.135+.3)-.5
            gy=(Y-.135)/.024
            po=(px.abs()*.135<.024)&(gy.abs()<1)&(X>-.80)&(X<.62)
            pi=(px.abs()*.135<.017)&(gy.abs()<.70)&po
            c=torch.where(po[:,None],T([.52,.10,.05]),c)
            c=torch.where(pi[:,None],T([.015,.010,.010]),c)
            vx=torch.frac(X/.085+.1)-.5
            vn=(X<-.60)&(X>-.99)&((Y-.335).abs()<.032)&(vx.abs()*.085<.026)
            cr=vn&((vx.abs()*.085<.022)&((Y-.335).abs()<.027))&(vx.abs()*.085>.002)&((Y-.335).abs()>.002)
            c=torch.where(vn[:,None],T([.80,.55,.18]),c)
            k=cr.float()
            J.l.append((p,m,torch.where(cr[:,None],T([2.1,1.25,.42]),c),k,torch.ones(len(p),device=D)))
            do=((top-Y).abs()<.004)&(X<-.5)
        # espejo de popa con ventanas
        def po_(u,v):
            zz=(u*2-1)
            W_=float(w(T([-1.]))[0])
            y=.02+(.50-.02)*v
            return torch.stack([-1.0-.05*v+.02*zz**2,y,zz*W_*(torch.sin((.35+v*.9).clamp(0,1)*math.pi/2))*(1-.16*sm(.55,1.,v))],1)
        p,m,u,v=sup(po_,q(.035))
        m=m*(-torch.sign(m[:,0]))[:,None]
        fu=(torch.frac(u*6)-.5).abs()
        fila=((v-.56).abs()<.085)|((v-.80).abs()<.07)
        cr=fila&(fu<.33)&(fu>.03)
        c=mix(T([.22,.10,.04]),T([.55,.29,.12]),fbm(p*T([5,40,9]),3)[:,None])
        c=torch.where((fila&(fu>=.33)&(fu<.44))[:,None],T([.85,.58,.20]),c)
        J.l.append((p,m,torch.where(cr[:,None],T([2.1,1.25,.42]),c),cr.float(),torch.ones(len(p),device=D)))
        def cub(u,v):
            X=u*1.94-.98
            return torch.stack([X,S_(X)-.030,(v*2-1)*w(X)*.80],1)
        p,m,u,v=sup(cub,q(.05))
        J.mas(p,T([0,1.,0]).expand(len(p),3),mix(T([.22,.13,.07]),T([.50,.33,.19]),fbm(p*T([6,1,70]),3)[:,None]))
        be=-.62
        Lx,Lz=math.sin(be),math.cos(be)
        Fx,Fz=math.cos(be),-math.sin(be)
        cor=[]
        for i,(mx,H_) in enumerate(s.MA):
            p,m,u,a=tubo((mx,.12,0),(mx-.03,.14+H_*1.08,0),.0175,.006,q(.013))
            J.mas(p,m,mix(T([.24,.13,.06]),T([.50,.30,.15]),fbm(p*T([30,5,30]),3)[:,None]))
            VE=[(.235,.555,.60,.54),(.585,.835,.50,.38),(.855,1.0,.35,.24)] if i<2 else [(.40,.68,.42,.36),(.71,.92,.33,.22)]
            for (a0,a1,w0,w1) in VE:
                y0,y1=.14+a0*H_,.14+a1*H_
                w0,w1=w0*(H_/1.16)**.8,w1*(H_/1.16)**.8
                def ve_(u,v,mx=mx,y0=y0,y1=y1,w0=w0,w1=w1):
                    a=(u-.5)*(w0+(w1-w0)*v)*(1-.10*torch.sin(v*math.pi)*(1-4*(u-.5)**2)*0)
                    b=.30*w0*(torch.sin(math.pi*(v*.86+.02)).clamp_min(0)**.75)*(1-(2*(u-.5)).abs()**2.6)*.92
                    ar=.004*torch.sin(u*38+v*4)*torch.sin(v*math.pi)+.006*torch.sin(v*17+u*5)*(1-v)
                    yy=y0+(y1-y0)*v-.035*(1-v)*(1-(2*(u-.5))**2)*-1
                    return torch.stack([mx+Lx*a+Fx*(b+.02+ar),yy,Lz*a+Fz*(b+.02+ar)],1)
                p,m,u,v=sup(ve_,q(.30*(y1-y0)*(w0+w1)/1.05))
                pa=(torch.frac(u*7)-.5).abs()
                ri=((v-.78).abs()<.006)|((v-.62).abs()<.005)
                bo=(torch.minimum(u,1-u)<.012)|(torch.minimum(v,1-v)<.018)
                te=fbm(p*9+i,4)
                c=mix(T([.70,.56,.38]),T([1.,.93,.78]),te[:,None])*(.80+.20*sm(0,.035,.5-pa))[:,None]
                c=torch.where((ri|bo)[:,None],c*.62,c)
                J.mas(p,m,c,2.)
                for yy,ww in((y1+.006,w1*1.10),):
                    p,m,u,a=tubo((mx-Lx*ww/2,yy,-Lz*ww/2),(mx+Lx*ww/2,yy,Lz*ww/2),.0085,.0085,q(.004))
                    J.mas(p,m,T([.27,.15,.07]))
                for l in(-1,1):
                    cor+=[[mx+Lx*l*w0/2,y0,Lz*l*w0/2,mx-.12,.30,l*.22]]
            # cofa y obenques con escalones
            yc=.14+.565*H_
            p,m,u,a=tubo((mx,yc,0),(mx,yc+.022,0),.050,.056,q(.004))
            J.mas(p,m,T([.30,.17,.08]))
            for l in(-1,1):
                X0=[mx-.13+k*.045 for k in range(6)]
                wb=float(w(T([mx-.03]))[0])*.86
                pie=[(x,float(S_(T([x]))[0]),l*wb) for x in X0]
                ci=(mx-.01,yc,l*.045)
                cor+=[[*pp,ci[0],ci[1],ci[2]] for pp in pie]
                for e in np.linspace(.06,.92,17):
                    A_=[pie[0][j]*(1-e)+ci[j]*e for j in range(3)]
                    B2=[pie[-1][j]*(1-e)+ci[j]*e for j in range(3)]
                    cor.append(A_+B2)
        bp=(1.02,.36,0)
        bq=(1.46,.60,0)
        p,m,u,a=tubo(bp,bq,.018,.007,q(.008))
        J.mas(p,m,T([.38,.21,.10]))
        fm=s.MA[0]
        for (e,yy,k) in((.98,.96,.0),(.62,.80,.03)):
            A_=T([bp[0]+(bq[0]-bp[0])*e,bp[1]+(bq[1]-bp[1])*e+.02,0])
            B3=T([fm[0]+.03,.14+fm[1]*yy,0])
            C3=T([fm[0]+.13+k,.40+k,.07])
            def fo(u,v):
                u=u*.98
                a=u*(1-v*.999)
                return A_*(1-u)[:,None]+(B3*(1-v)[:,None]+C3*v[:,None])*u[:,None]+T([.02,0,.11])*(torch.sin(u*math.pi)*torch.sin(v*math.pi))[:,None]
            p,m,u,v=sup(fo,q(.032))
            J.mas(p,m,mix(T([.72,.58,.40]),T([1.,.92,.77]),fbm(p*8,3)[:,None])*(.8+.2*sm(0,.06,.5-(torch.frac(v*5)-.5).abs()))[:,None],2.)
            cor.append([*A_.tolist(),*B3.tolist()])
        m1,m2,m3=[(a,.14+b) for a,b in s.MA]
        cor+=[[m2[0],m2[1]*.93,0,m1[0],.40,0],[m3[0],m3[1]*.93,0,m2[0],.42,0],[m2[0],m2[1],0,m1[0],m1[1]*.86,0],[m3[0],m3[1],0,m2[0],m2[1]*.72,0],[m3[0],m3[1]*.9,0,-1.04,.52,0]]
        n=q(.055)
        p=raya(cor,n)
        J.mas(p,T([0,0,1.]).expand(n,3),T([.30,.21,.13]),3.,.62)
        for zz in(-.11,.11):
            p=T([-1.07,.565,zz])+nor(q(.0015),3)*.0045
            J.mas(p,nz(p-T([-1.07,.565,zz])),T([1.9,1.1,.32]),1.)
        s.P,s.M,s.C,s.k,s.z=J.fin()
        s.nb=len(s.P)
        s.nm=int(N*.055)
        s.F=fibn(s.nm*2)
        s.F=s.F[s.F[:,2]>0][:s.nm]
        s.nm=len(s.F)
        s.ns=N-s.nb-s.nm
        s.sx=(uni(s.ns)*2-1)*1.86
        s.sy=uni(s.ns)
        r=np.random.default_rng(4)
        a=r.normal(.35,.75,13)
        L_=.95*.74**np.arange(13)
        s.o=[(math.cos(a[k])*6.283/L_[k],math.sin(a[k])*6.283/L_[k],.0105*L_[k]**.95,math.sqrt(9.8*6.283/L_[k])*.16,r.random()*6.28) for k in range(13)]
        lo=torch.atan2(s.F[:,0],s.F[:,2])
        la=s.F[:,1].asin()
        s.mc=Fn.grid_sample(T(cv2.imread(B+'web/mundo/luna.jpg')[:,:,::-1].copy()).permute(2,0,1)[None]/255,torch.stack([lo/math.pi,-la/(math.pi/2)],1).view(1,1,-1,2),align_corners=False)[0,:,0].T
    def olas(s,x,z,t):
        h=0
        gx=0
        gz=0
        for kx,kz,A_,om,f in s.o:
            a=x*kx+z*kz-t*om+f
            c=torch.cos(a)
            h=h+A_*torch.sin(a)
            gx=gx+A_*kx*c
            gz=gz+A_*kz*c
        return h,gx,gz
    def haz(s,t,dur):
        yaw,pit,dis,f=.66-.030*t,-.115,4.6,3.45
        cen=(.12,.56,0)
        x=torch.zeros(N,device=D)
        y=x.clone()
        C=torch.zeros(N,3,device=D)
        z=x.clone()
        o=x.clone()+1
        zz=x.clone()+60
        i=slice(0,s.nb)
        ca,ba=.030*math.sin(t*.75),.018*math.sin(t*.75+1)
        cb=.045*math.sin(t*.6+.5)
        pos=lambda p:rot(rot(p,'z',ba),'x',cb)+T([0,.012*math.sin(t*.9),0])
        P=pos(s.P)
        M=rot(rot(s.M,'z',ba),'x',cb)
        x[i],y[i],zz[i],e=cam(P,yaw,pit,dis,f,cen)
        Mv=rot(rot(M,'y',yaw),'x',pit)
        Mv=torch.where((Mv[:,2]<0)[:,None],-Mv,Mv)
        Ll=nz(T([[-.62,.42,-.45]]))[0]
        Lf=nz(T([[.55,.35,.75]]))[0]
        dl=(Mv@Ll)
        df=(Mv@Lf).clamp(0,1)
        ri=(1-Mv[:,2].clamp(0,1))**3
        ve=(s.k==2)[:,None]
        lu=(s.k==1)[:,None]
        tr=dl.abs()*.75+.12
        Cb=s.C*(df[:,None]*T([.98,.78,.60])*.95+T([.13,.16,.27])+dl.clamp(0,1)[:,None]*T([.8,.85,1.]))+(ri*.25)[:,None]*T([.62,.74,1.])
        Cv=s.C*(tr[:,None]*T([1.05,.92,.72])+df[:,None]*T([.62,.50,.40])+.08)
        C[i]=torch.where(lu,s.C*(1+.06*math.sin(t*2.3)),torch.where(ve,Cv,Cb))
        z[i]=1.02*s.z*(e/(f/dis))
        # luna
        j=slice(s.nb,s.nb+s.nm)
        mx,my,mr=-.70,.50,.40
        x[j]=mx+s.F[:,0]*mr
        y[j]=my+s.F[:,1]*mr
        C[j]=(.40+.60*s.mc)*T([1.16,1.02,.82])*(.80+.35*s.F[:,2])[:,None]
        z[j]=1.1
        zz[j]=50
        # mar: parejo en pantalla
        k=slice(s.nb+s.nm,N)
        hor=math.tan(-pit)*f
        sy=hor-.006-(hor+1.09)*s.sy**.98
        q=torch.stack([s.sx/f,sy/f,torch.full_like(sy,-1.)],1)
        R=lambda v:rot(rot(v,'x',-pit),'y',-yaw)
        O=R(T([[0,0,dis]]))[0]+T(cen)
        d=R(q)
        tau=(-O[1]/d[:,1]).clamp(0,60)
        p=O+d*tau[:,None]
        av=p[:,0]+t*.10
        at=(1/(1+(tau/8)**3))
        h,gx,gz=s.olas(av,p[:,2],t)
        rz=fbm(torch.stack([av*15,p[:,2]*15,av*0+t*.55],1),3)-.5
        rx=fbm(torch.stack([av*15+40,p[:,2]*15,av*0+t*.55],1),3)-.5
        gx,gz=(gx+rz*.34)*at,(gz+rx*.34)*at
        p[:,1]=h*at
        x[k],y[k],zz[k],e=cam(p,yaw,pit,dis,f,cen)
        n_=nz(torch.stack([-gx,torch.ones_like(gx),-gz],1))
        V=nz(O-p)
        nv=(n_*V).sum(1).clamp(.02,1)
        Fr=.03+.97*(1-nv)**5
        Rf=2*nv[:,None]*n_-V
        Lm=nz(R(T([[mx/f,my/f,-1.]])))[0]
        br=(Rf@Lm).clamp(0,1)
        al=Rf[:,1].clamp(0,1)
        cie=mix(T([.20,.17,.33]),T([.030,.055,.16]),(al**.5)[:,None])
        C[k]=T([.006,.045,.075])*(1+7*(h+.012).clamp_min(0))[:,None]+T([.01,.16,.19])*((h*9+.2).clamp(0,1)*(1-Fr))[:,None]*.55+cie*Fr[:,None]*.95+(br**240*2.6+br**38*.30+br**9*.035)[:,None]*T([1.22,1.,.70])
        X,Z=p[:,0],p[:,2]
        dh=torch.where(X.abs()<1,(Z.abs()-s.w(X.clamp(-1,1))*.93),((X.abs()-1)**2+Z**2).sqrt())
        es=torch.exp(-(dh.clamp_min(0)/.050)**1.2)
        at_=(-1-X).clamp_min(0)
        ab=.16+.24*at_
        este=((X<-.95).float())*torch.exp(-at_*.75)*(torch.exp(-((Z.abs()-ab)/.055)**2)*.8+.40*(Z.abs()<ab))
        ru=fbm(torch.stack([av*11,Z*11,av*0+t*.4],1),4)
        es=(es*1.1+este)*sm(.40,.62,ru)
        C[k]=C[k]+es.clamp(0,1)[:,None]*T([.62,.70,.78])
        so=torch.exp(-(dh.clamp_min(0)/.22)**2)*.55
        C[k]=C[k]*(1-so*(1-es.clamp(0,1)))[:,None]
        z[k]=(1.75+.4*s.sy)
        neb=torch.exp(-((zz[k]-7).clamp_min(0)/22))
        C[k]=C[k]*neb[:,None]+T([.10,.09,.20])*(1-neb)[:,None]
        vi=tapa(x,y,zz,.10+.012*zz**1.7,360)
        z=z*vi
        return x,y-.03,C,z,o*vi

def cajas(L_,n):
    "L_: (cx,cy,cz,hx,hy,hz,tipo)"
    Q=T([q[:6] for q in L_])
    ti=torch.tensor([q[6] for q in L_],device=D)
    h=Q[:,3:]
    ar=torch.stack([h[:,1]*h[:,2],h[:,0]*h[:,2],h[:,0]*h[:,1]],1).repeat_interleave(2,1)
    k=torch.multinomial(ar.reshape(-1),n,replacement=True,generator=G)
    b,c=k//6,k%6
    ej=c//2
    sg=(c%2)*2.-1
    p=uni(n,3)*2-1
    m=torch.zeros(n,3,device=D)
    p[torch.arange(n,device=D),ej]=sg
    m[torch.arange(n,device=D),ej]=sg
    return Q[b,:3]+p*h[b],m,ti[b],p,h[b]

class Cohete2(Base):
    "cohete de varias etapas sobre la Tierra de la NASA, con humo de volumen; arriba, la estacion espacial"
    def arma(s):
        J=Junta()
        a,b,c,d,e,g=reparte(.27,.22,.24,.10,.12,.05)
        s.g=(a,b,c,d,e,g)
        nr=b.stop-b.start
        q=lambda v:int(nr*v)
        def cu(perf,n,cx=0.,cz=0.):
            H_=T([v[0] for v in perf])
            R_=T([v[1] for v in perf])
            def f(u,v):
                y=H_[0]+(H_[-1]-H_[0])*v
                i=torch.searchsorted(H_,y.contiguous()).clamp(1,len(H_)-1)
                k=((y-H_[i-1])/(H_[i]-H_[i-1]).clamp_min(1e-6)).clamp(0,1)
                r=R_[i-1]+(R_[i]-R_[i-1])*k
                th=u*6.28319
                return torch.stack([cx+r*th.cos(),y,cz+r*th.sin()],1)
            p,m,u,v=sup(f,n)
            k=p-T([cx,0,cz])
            m=m*torch.sign((m[:,0]*k[:,0]+m[:,2]*k[:,2])+1e-6)[:,None]
            return p,m,u,p[:,1]
        lin=lambda y,ys,g:torch.stack([((y-v).abs()<g) for v in ys]).any(0)
        p,m,u,y=cu([(0,.082),(.03,.085),(1.02,.085),(1.055,.083)],q(.34))
        c_=mix(T([.62,.24,.07]),T([.98,.50,.18]),(fbm(p*T([22,14,22]),4)*.75+.25*fbm(p*70,2))[:,None])
        c_=torch.where(lin(y,[.10,.30,.52,.74,.96],.003)[:,None],c_*.62,c_)
        c_=torch.where(((torch.frac(u*8)-.5).abs()<.010)[:,None],c_*.72,c_)
        c_=torch.where((y<.035)[:,None],T([.80,.80,.80]),c_)
        J.mas(p,m,c_)
        p,m,u,y=cu([(1.055,.083),(1.12,.060),(1.30,.060),(1.31,.064),(1.345,.064),(1.42,.034),(1.44,.030)],q(.13))
        c_=T([.90,.91,.94])*(.86+.14*fbm(p*30,3))[:,None]
        c_=torch.where(lin(y,[1.12,1.17,1.22,1.27,1.30,1.345],.0025)[:,None],c_*.45,c_)
        c_=torch.where(((torch.frac(u*10)-.5).abs()<.02)[:,None]&(y<1.30)[:,None],c_*.74,c_)
        c_=torch.where(((y>1.225)&(y<1.262)&((torch.frac(u*5)-.5).abs()<.18))[:,None],T([.08,.13,.32]),c_)
        J.mas(p,m,c_)
        p,m,u,y=cu([(1.44,.026),(1.47,.010),(1.60,.008),(1.63,.001)],q(.02))
        J.mas(p,m,T([.88,.88,.90]))
        for l in(-1,1):
            p,m,u,y=cu([(-.045,.050),(.0,.043),(.86,.043),(.90,.041),(.95,.024),(.985,.002)],q(.155),l*.134)
            c_=T([.93,.93,.95])*(.88+.12*fbm(p*26,3))[:,None]
            c_=torch.where(lin(y,[.02,.20,.38,.56,.74,.86],.0035)[:,None],c_*.40,c_)
            c_=torch.where(((y>.56)&(y<.60))[:,None],T([.10,.11,.13]),c_)
            c_=torch.where((y<-.01)[:,None],T([.30,.30,.32]),c_)
            J.mas(p,m,c_)
            for yy in(.06,.80):
                p,m,u,a_=tubo((l*.08,yy,0),(l*.10,yy,0),.010,.010,q(.004))
                J.mas(p,m,T([.55,.55,.58]))
        for (X,Z) in((-.036,-.036),(.036,-.036),(-.036,.036),(.036,.036)):
            p,m,u,y=cu([(-.075,.033),(-.05,.028),(-.02,.017),(.005,.013)],q(.028),X,Z)
            J.mas(p,m,T([.42,.36,.33])*(.7+.3*(torch.frac(y/.007)<.5).float())[:,None])
        P,M,C,_,_=J.fin()
        r=nr-len(P)
        s.P,s.M,s.C=[torch.cat([v,v[:r]]) if r>0 else v[:nr] for v in(P,M,C)]
        # humo: nubes redondas con luz
        n=c.stop-c.start
        K_=640
        s.pu=uni(K_)
        s.pa=uni(K_)*6.283
        s.pr=uni(K_)
        s.pt=uni(K_)
        s.pk=torch.multinomial(.15+s.pu,n,replacement=True,generator=G)
        s.pf=nz(nor(n,3))
        s.pd=1+.42*(fbm(s.pf*2.3+s.pk[:,None]*3.1,4)-.45)
        n=d.stop-d.start
        s.fu,s.fr,s.fz,s.fl=uni(n),nor(n),nor(n),(uni(n)*3).long()
        # Tierra
        n=a.stop-a.start
        s.ex=(uni(n)*2-1)*1.84
        s.ey=uni(n)
        R_=3.3
        cy=-3.92
        top=cy+(R_**2-s.ex**2).sqrt()
        y=-1.06+(top+1.06)*s.ey**.82
        nx,ny=s.ex/R_,(y-cy)/R_
        s.en=torch.stack([nx,ny,(1-nx**2-ny**2).clamp_min(0).sqrt()],1)
        s.eyy=y
        s.tx=T(cv2.imread(B+'web/tierra.jpg')[:,:,::-1].copy()).permute(2,0,1)[None]/255
        Lc=[(0,0,0,1.0,.018,.018,0)]
        for x_ in(-.86,-.60,.60,.86):
            for l in(-1,1):
                Lc.append((x_,l*.24,0,.105,.205,.003,1))
        Lc+=[(-.22,-.13,-.02,.045,.11,.003,2),(.22,-.13,-.02,.045,.11,.003,2),(-.30,.10,0,.03,.09,.003,2),(.30,.10,0,.03,.09,.003,2)]
        ni=e.stop-e.start
        p,m,ti,lo,hh=cajas(Lc,int(ni*.74))
        gx,gy=torch.frac(p[:,0]/.026+40),torch.frac(p[:,1]/.034+40)
        gr=((gx-.5).abs()>.43)|((gy-.5).abs()>.44)|((p[:,0]-(p[:,0]/.26).round()*.26).abs()<.0)
        c0=torch.where((torch.frac((p[:,0]+p[:,1])/.05+30)<.5)[:,None],T([.60,.61,.64]),T([.30,.31,.34]))
        c1=torch.where(gr[:,None],T([.95,.72,.34]),T([.42,.20,.055])*(.8+.5*_h(torch.stack([(p[:,0]/.026+40).floor(),(p[:,1]/.034+40).floor(),p[:,0]*0],1)))[:,None])
        c2=T([.96,.97,1.])*(.80+.2*((torch.frac(p[:,1]/.03+20)-.5).abs()<.4).float())[:,None]
        cc=torch.where((ti==0)[:,None],c0,torch.where((ti==1)[:,None],c1,c2))
        JJ=[(p,m,cc)]
        r=ni-len(p)
        mo=[((-.02,0,-.03),(-.02,0,.42),.040),((-.02,0,.30),(.17,0,.30),.034),((-.02,0,.30),(-.20,0,.30),.034),((-.02,0,.42),(-.02,.0,.50),.030),((-.02,-.02,.12),(-.02,-.16,.12),.030)]
        k=r//5
        for j,(A_,B3,rr) in enumerate(mo):
            nn=k if j<4 else r-4*k
            p,m,u,a_=tubo(A_,B3,rr,rr,nn)
            JJ.append((p,m,T([.93,.92,.90])*(.70+.30*((torch.frac(u*7)-.5).abs()<.42).float())[:,None]))
        s.ip,s.im,s.ic=[torch.cat([v[i] for v in JJ]) for i in range(3)]
    def haz(s,t,dur):
        a,b,c,d,e,g=s.g
        x=torch.zeros(N,device=D)
        y=x.clone()
        C=torch.zeros(N,3,device=D)
        z=x.clone()+1.05
        o=x.clone()+1
        zz=x.clone()+60
        Ls=nz(T([[.72,.38,.58]]))[0]
        # Tierra: foto de la NASA doblada en esfera
        p=rot(rot(s.en,'x',-.74),'y',1.72-.012*t)
        la=p[:,1].clamp(-1,1).asin()
        lo=torch.atan2(p[:,0],p[:,2])
        ct=Fn.grid_sample(s.tx,torch.stack([lo/math.pi,-la/(math.pi/2)],1).view(1,1,-1,2),mode='bicubic',align_corners=False)[0,:,0].T.clamp(0,1)
        dl=s.en@nz(T([[.80,.42,.42]]))[0]
        lz=sm(-.10,.75,dl)
        bo=1-s.en[:,2].clamp(0,1)
        x[a],y[a]=s.ex,s.eyy
        C[a]=(ct**1.12)*(.03+1.18*lz)[:,None]*(1-.35*bo**2)[:,None]+((bo**3.2)*(.06+.95*lz))[:,None]*T([.26,.56,1.])
        z[a]=1.12
        zz[a]=50
        n=g.stop-g.start
        an=(R1[g]-.5)*1.14
        rr=3.3+.16*R2[g]**2.4
        x[g],y[g]=rr*an.sin(),-3.92+rr*an.cos()
        C[g]=mix(T([.42,.72,1.]),T([.10,.28,1.]),R2[g][:,None])*(.30*(1-R2[g])**2*sm(-.62,.45,an))[:,None]
        z[g]=2.4
        o[g]=0
        zz[g]=49
        v=max(t+1.4,0)
        hx,hy=-.52+.045*v+.006*v*v,-.68+.045*v+.009*v*v
        gi=.40+.022*v
        es=.88
        R=lambda X,Y:(hx+X*math.cos(gi)+Y*math.sin(gi),hy-X*math.sin(gi)+Y*math.cos(gi))
        W=lambda p,m,ro:(rot(p,'y',ro),rot(m,'y',ro))
        p,m=W(s.P,s.M,.35+.10*t)
        x[b],y[b]=R(p[:,0]*es,p[:,1]*es)
        zz[b]=10-p[:,2]
        mv=torch.stack([m[:,0]*math.cos(gi)+m[:,1]*math.sin(gi),-m[:,0]*math.sin(gi)+m[:,1]*math.cos(gi),m[:,2]],1)
        l=(mv@Ls)
        h_=nz((Ls+T([0,0,1.]))[None])[0]
        sp=(mv@h_).clamp(0,1)**38
        ti=(-(mv@nz(T([[.2,1.,-.2]]))[0])).clamp(0,1)
        fu=torch.exp(-p[:,1].clamp_min(0)/.10)
        C[b]=s.C*(sm(-.12,1.,l)[:,None]*T([1.38,1.30,1.18])+T([.045,.06,.10])+ti[:,None]*T([.20,.36,.62])+(fu*.9)[:,None]*T([1.,.52,.16])*(.3+(1-mv[:,2].clamp(0,1)))[:,None])+sp[:,None]*.35
        z[b]=1.0*(mv[:,2]>-.02)
        # fuego
        u=torch.frac(s.fu+t*.55)
        bo=s.fl
        X0=T([-.134,.134,0.])[bo]
        an_=torch.where(bo<2,.020+.052*u**.7,.040+.030*u)
        L_=torch.where(bo<2,.62,.40)
        y0=torch.where(bo<2,-.045,-.075)
        X,Y,Z=X0+s.fr*an_*.62,y0-u*L_,s.fz*an_*.62
        q=rot(torch.stack([X,Y,Z],1),'y',.35+.10*t)
        x[d],y[d]=R(q[:,0]*es,q[:,1]*es)
        di=1+.9*torch.cos(u*42)**2*torch.exp(-u*3)*(bo==2)
        C[d]=torch.where((bo<2)[:,None],mix(T([1.5,1.15,.62]),T([1.4,.42,.07]),sm(.05,.75,u)[:,None]),mix(T([.75,.85,1.5]),T([.9,.45,.35]),sm(.1,.8,u)[:,None]))*((1-u)**1.25*.085*di)[:,None]
        z[d]=1.5+2.4*u
        o[d]=0
        zz[d]=5
        # humo con volumen, iluminado por el sol y por el fuego
        u=torch.frac(s.pu+t*.045)
        ce_=torch.where(s.pt<.5,-.134,.134)*torch.exp(-u*5)
        ra=(.028+.150*u**.75)*(.65+.7*s.pr)
        se=.075*u**.8
        Y=-.40-u*2.0
        X=ce_+se*2.0*torch.cos(s.pa)+.16*u**2
        Z=se*2.0*torch.sin(s.pa)
        k=s.pk
        q=torch.stack([X,Y,Z],1)[k]+s.pf*(ra[k]*s.pd)[:,None]
        x[c],y[c]=R(q[:,0]*es,q[:,1]*es)
        zz[c]=10-q[:,2]
        uu=u[k]
        l=s.pf@Ls
        fg=torch.exp(-((uu)/.16))*(.35+.65*(s.pf[:,1]).clamp(0,1))
        C[c]=(sm(-.55,1.,l)[:,None]*T([.98,.92,.88])+T([.10,.13,.20]))*(.72+.45*(s.pd-.8))[:,None]+fg[:,None]*T([1.5,.62,.15])
        ap=sm(0,.05,u)[k]*(1-sm(.80,1.,u))[k]
        z[c]=2.9*ap*(s.pf[:,2]>-.15)*torch.where(R3[c]<ap+.02,1.,0.)
        # estacion espacial
        q=rot(rot(s.ip,'x',.95),'y',.55+.05*t)
        m=rot(rot(s.im,'x',.95),'y',.55+.05*t)
        q=rot(q,'z',-.30)
        m=rot(m,'z',-.30)
        E_=.40
        x[e],y[e]=.98-.030*t+q[:,0]*E_,.50+.010*t+q[:,1]*E_
        zz[e]=12-q[:,2]
        m=torch.where((m[:,2]<0)[:,None],-m,m)
        l=(m@Ls)
        h2=(m@h_).clamp(0,1)**26
        C[e]=s.ic*(sm(-.1,1.,l)[:,None]*T([1.35,1.28,1.15])+T([.10,.15,.24]))+h2[:,None]*T([.6,.5,.35])
        z[e]=.85
        vi=torch.ones(N,device=D)
        w=slice(b.start,c.stop)
        vi[w]=tapa(x[w],y[w],zz[w],.055,400)
        vi[e]=tapa(x[e],y[e],zz[e],.030,540)
        tt=tapa(x,y,torch.where((o>0)&(z*vi>.1),zz,99.*torch.ones_like(zz)),25.,360)
        vi[a]=tt[a]
        z=z*vi
        return x,y,C,z,o

class Ciudad2(Base):
    "la luz electrica: edificios distintos, niebla, faroles, coches como hilos de luz y el lago que los repite"
    def arma(s):
        r=np.random.default_rng(12)
        BX=[]
        for f in range(5):
            x=-3.0-f*.75
            while x<3.0+f*.75:
                w=r.uniform(.16,.42)
                h=r.uniform(.20,.62)*(1+.30*f)+(r.random()<.22)*r.uniform(.3,.8)
                BX.append((x+w/2,-f*.62-r.uniform(0,.25),w*.94,h,.30,r.random(),f,r.integers(0,4)))
                if r.random()<.35 and h>.6:
                    BX.append((x+w/2,-f*.62-.1,w*.55,h+r.uniform(.08,.22),.18,r.random(),f,r.integers(0,4)))
                x+=w+r.uniform(.0,.06)
        Q=T(BX)
        s.e,s.a,s.l=reparte(.93,.045,.025)
        n=s.e.stop
        ar=Q[:,2]*Q[:,3]/(1+Q[:,6]*.45)**1.4
        k=torch.multinomial(ar,n,replacement=True,generator=G)
        q=Q[k]
        la=uni(n)<.20
        u,v=uni(n),uni(n)
        X=torch.where(la,q[:,0]-torch.sign(q[:,0])*q[:,2]/2,q[:,0]+(u-.5)*q[:,2])
        Z=torch.where(la,q[:,1]-u*q[:,4],q[:,1])
        s.P=torch.stack([X,v*q[:,3],Z],1)
        es=T([.036,.050,.028,.062])[q[:,7].long()]
        al=T([.050,.044,.060,.040])[q[:,7].long()]
        cu=torch.where(la,Z,X)-q[:,0]
        iu,iv=(cu/es).floor(),(s.P[:,1]/al).floor()
        fu,fv=torch.frac(cu/es+50),torch.frac(s.P[:,1]/al)
        an=T([.30,.40,.24,.44])[q[:,7].long()]
        dx,dy=((fu-.5).abs()-an)*es,((fv-.5).abs()-.30)*al
        de=torch.maximum(dx,dy)
        s.ve=sm(.0022,-.0022,de)*(s.P[:,1]<q[:,3]-.025)*(s.P[:,1]>.03)
        h=_h(torch.stack([iu+300,iv+7,k.float()],1))
        h2=_h(torch.stack([iv+90,iu+41,k.float()+9],1))
        h3=_h(torch.stack([iv+11,iu+4,k.float()+31],1))
        s.h=h
        w=torch.where((h2<.66)[:,None],T([1.,.64,.27]),torch.where((h2<.90)[:,None],T([1.,.88,.70]),T([.42,.70,1.])))
        s.w=w*(.22+1.15*h3**1.6)[:,None]*(.8+.4*fv)[:,None]
        s.pr=(h<.70).float()
        ba=T([[.075,.085,.13],[.11,.085,.085],[.055,.075,.12],[.10,.10,.115]])[q[:,7].long()]
        bor=(((q[:,3]-s.P[:,1])<.012)|(((u-.5).abs()>.485)&~la)).float()
        s.m=ba*(.55+.75*s.P[:,1]/q[:,3]+.5*la.float())[:,None]*(.8+.4*fbm(s.P*T([18,9,18]),3))[:,None]+bor[:,None]*T([.10,.12,.18])
        s.ni=torch.exp(-q[:,6]*.30)
        s.re=uni(n)<.36
        s.rr=nor(n,2)
        m=s.a.stop-s.a.start
        s.cu=uni(m)
        s.cl=torch.randint(4,(m,),device=D,generator=G).float()
        s.cg=nor(m,2)
        m=s.l.stop-s.l.start
        s.lk=torch.randint(34,(m,),device=D,generator=G).float()
        s.lg=nor(m,3)
        s.lv=uni(m)<.5
    def haz(s,t,dur):
        e,a,l=s.e,s.a,s.l
        P=torch.zeros(N,3,device=D)
        C=torch.zeros(N,3,device=D)
        z=torch.ones(N,device=D)
        o=torch.ones(N,device=D)
        p=s.P.clone()
        en=sua((t+1.3)*.55-s.h*1.1)*s.pr
        c=s.m+(s.ve*en)[:,None]*(s.w*1.35)+((1-s.ve)*en*.0)[:,None]
        c=c*s.ni[:,None]+T([.085,.070,.135])*(1-s.ni)[:,None]*(.55+.6*(1-p[:,1]).clamp(0,1))[:,None]
        re=s.re
        y=p[:,1]
        on=(.010*torch.sin(y*60+t*1.4)+.012*torch.sin(y*23-t*.9))*(.4+y)
        p[:,0]=torch.where(re,p[:,0]+on+s.rr[:,0]*.009*(.3+y),p[:,0])
        p[:,1]=torch.where(re,-y*1.04-.035+s.rr[:,1]*.006,y)
        c=torch.where(re[:,None],c*T([.52,.55,.66])*(1-.55*y.clamp(0,1.4)/1.4)[:,None]+T([.004,.010,.022]),c)
        P[e]=p
        C[e]=c
        d=torch.where(s.cl<2,1.,-1.)
        X=((s.cu*7.4+d*t*.16)%7.4)-3.7
        gr=torch.frac(X*1.9+s.cl*.37+(X*.6).floor()*.2)
        br=torch.exp(-((gr-.5)/.16)**2)
        P[a]=torch.stack([X+s.cg[:,0]*.004,-.004+s.cl*.006+s.cg[:,1]*.0016,.10+s.cl*.03],1)
        C[a]=torch.where((d>0)[:,None],T([1.,.20,.09]),T([1.,.90,.66]))*(br*.62)[:,None]
        z[a]=.95
        o[a]=0
        lx=-3.3+s.lk*.20
        P[l]=torch.stack([lx+s.lg[:,0]*.0045,torch.where(s.lv,.072+s.lg[:,1]*.0045,-.095+s.lg[:,1]*.022),.16+0*lx],1)
        C[l]=T([1.,.76,.42])*torch.where(s.lv,.42,.10)[:,None]
        z[l]=1.2
        o[l]=0
        x,y_,zz,E_=cam(P,.16-.035*t,-.015,4.0-.06*t,2.75,(0,.36,0))
        z[e]=(2.0*E_[e]).clamp(.9,2.4)
        vi=torch.ones(N,device=D)
        vi[e]=tapa(x[e],y_[e],zz[e],.16,400)
        return x,y_-.10,C,z*vi,o*vi

class Nacido2(Feto):
    "recien nacido dormido boca abajo sobre una manta tibia"
    nac=True
    def arma(s):
        super().arma()
        s.p=rot(s.p,'z',-1.56)
        s.m=rot(s.m,'z',-1.56)
        n=int(N*.50)
        s.n=n
        u,v=uni(n)*2-1,2*uni(n)**.62-1
        X,Z=u*2.7,v*1.7-.45
        fo=lambda X,Z:.16*(fbm(torch.stack([X*1.5+.5*Z,Z*2.1,X*0+3],1),4)-.5)+.030*torch.sin(X*5+fbm(torch.stack([X*1.3,Z*1.3,X*0],1),3)*9)*sm(.2,.9,(X**2+Z**2*1.4).sqrt())
        hu=lambda X,Z:.115*torch.exp(-(((X+.42)/.34)**2+(Z/.42)**2))
        h=lambda X,Z:-.372+fo(X,Z)*(1-.80*torch.exp(-((X/.8)**2+(Z/.45)**2)))+hu(X,Z)+.135*0
        e=.006
        y=h(X,Z)
        s.bp=torch.stack([X,y,Z],1)
        s.bm=nz(torch.stack([-(h(X+e,Z)-y)/e,torch.ones_like(y),-(h(X,Z+e)-y)/e],1))
        q=s.bp
        te=(torch.sin(q[:,0]*330)*torch.sin(q[:,2]*330))
        s.bc=mix(T([.80,.66,.58]),T([1.,.92,.82]),(fbm(q*8,3)*.8+.10*te)[:,None])
        s.bs=1-.62*torch.exp(-((X/.52)**2+((Z-.02)/.30)**2)**1.6)
    def haz(s,t,dur):
        yaw,pit=-.12+.030*t,-.30
        f,cen=5.0,(0,-.06,0)
        re=1+.006*math.sin(t*1.5)
        q=s.p
        s.p=q*re
        x,y,C,z,o=carne(s,t,yaw,pit,f,cen,[.50,.66,.56],T([.88,.40,.26]),T([1.,.80,.62]))
        s.p=q
        C=C*(1-.62*s.pa.clamp(0,1)-.35*s.bc_.clamp(0,1))[:,None] if hasattr(s,'bc_') else C*(1-.62*s.pa.clamp(0,1))[:,None]
        X,Y,Z,e=cam(q,yaw,pit,4.,f,cen)
        n=s.n
        xb,yb,zb,eb=cam(s.bp,yaw,pit,4.,f,cen)
        Lk=nz(T([[.50,.66,.56]]))[0]
        l=(s.bm@Lk).clamp(0,1)
        x[:n],y[:n]=xb,yb
        Z[:n]=zb
        C[:n]=s.bc*(.13+1.02*l**1.5)[:,None]*s.bs[:,None]*T([1.,.90,.80])
        o[:n]=1
        z=torch.where(z>0,z*1.25,z)
        z[:n]=2.15*eb/(f/4)
        bo=1-sm(1.9,3.1,(s.bp[:,0]**2+((s.bp[:,2]+.1)*1.35)**2).sqrt())
        z[:n]=z[:n]*(R4[:n]<bo**1.4)*(.62+.38*bo)
        vi=tapa(x,y,torch.where(z>0,Z,99.*torch.ones_like(Z)),.12)
        return x,y-.02,C,z*vi,o*vi

CL.update(barco=Barco2,cohete=Cohete2,ciudad=Ciudad2,nacido=Nacido2)
import esculturas as _e
_e.CL=CL
