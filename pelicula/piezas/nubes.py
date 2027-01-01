# Esculpe con cuentas (distancias) y lo vuelve puntos con luz, sombra y relieve. Lo usan signos.py, historia.py, vida.py y cielo.py
import torch,numpy as np,math,os
D='cuda'
torch.set_grad_enabled(False)
SAL='C:/PROYECTO/motor/web/nube/'
G=torch.Generator(D)
G.manual_seed(2027)
T=lambda x:torch.as_tensor(x,dtype=torch.float32,device=D)
uni=lambda *s:torch.rand(*s,device=D,generator=G)
nor=lambda *s:torch.randn(*s,device=D,generator=G)
nz=lambda v:v/v.norm(dim=-1,keepdim=True).clamp_min(1e-9)
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(((x-a)/(b-a)).clamp(0,1))
mix=lambda a,b,t:a+(b-a)*t

def conos(p,B):
    "B: [M,8] ax ay az bx by bz r1 r2 -> distancias [N,M]"
    B=T(B)
    a,b,r1,r2=B[:,:3],B[:,3:6],B[:,6],B[:,7]
    ba=b-a
    l2=(ba*ba).sum(1).clamp_min(1e-8)
    rr=r1-r2
    a2=(l2-rr*rr).clamp_min(1e-9)
    il=1/l2
    pa=p[:,None]-a[None]
    y=(pa*ba).sum(2)
    z=y-l2
    q=pa*l2[None,:,None]-ba[None]*y[...,None]
    x2=(q*q).sum(2)
    y2=y*y*l2
    z2=z*z*l2
    k=torch.sign(rr)*rr*rr*x2
    return torch.where(torch.sign(z)*a2*z2>k,(x2+z2).sqrt()*il-r2,torch.where(torch.sign(y)*a2*y2<k,(x2+y2).sqrt()*il-r1,((x2*a2*il).sqrt()+y*rr)*il-r1))

def junta(d,k):
    return -k*torch.logsumexp(-d/k,1)

def une(a,b,k):
    h=(.5+.5*(b-a)/k).clamp(0,1)
    return b+(a-b)*h-k*h*(1-h)

def quita(a,b,k=.01):
    return -une(-a,b,k)

def elip(p,c,r):
    q=(p-T(c))
    r=T(r)
    k0=(q/r).norm(dim=1)
    k1=(q/(r*r)).norm(dim=1).clamp_min(1e-6)
    return k0*(k0-1)/k1

def esfera(p,c,r):
    return (p-T(c)).norm(dim=1)-r

def caja(p,c,h,r=.01):
    q=(p-T(c)).abs()-T(h)+r
    return q.clamp_min(0).norm(dim=1)+q.max(1).values.clamp_max(0)-r

def rot(p,eje,an):
    c,s=math.cos(an),math.sin(an)
    x,y,z=p.unbind(1)
    return torch.stack({'x':(x,c*y+s*z,-s*y+c*z),'y':(c*x-s*z,y,s*x+c*z),'z':(c*x+s*y,-s*x+c*y,z)}[eje],1)

def _h(i):
    i=i.long()
    n=(i[...,0]*374761393+i[...,1]*668265263+i[...,2]*2147483647%1000003*1274126177)&0xffffffff
    n=((n^(n>>13))*1274126177)&0xffffffff
    return ((n^(n>>16))&0xffffff).float()/16777215

def ruido(p):
    i=p.floor()
    f=p-i
    f=f*f*f*(f*(f*6-15)+10)
    r=0
    for dx in(0,1):
        for dy in(0,1):
            for dz in(0,1):
                w=(f[...,0] if dx else 1-f[...,0])*(f[...,1] if dy else 1-f[...,1])*(f[...,2] if dz else 1-f[...,2])
                r=r+w*_h(i+T([dx,dy,dz]))
    return r

def fbm(p,o=5,g=.5):
    s,a,t=0,1,0
    for k in range(o):
        s=s+a*ruido(p)
        t+=a
        a*=g
        p=p*2.03+17.3*(k+1)
    return s/t

def en_lotes(f,p,m=400000):
    return torch.cat([f(q) for q in p.split(m)]) if len(p)>m else f(p)

E4=None

def normal(f,p,e=.002):
    k=T([[1,-1,-1],[-1,-1,1],[-1,1,-1],[1,1,1]])
    return nz(sum(k[i]*en_lotes(f,p+k[i]*e)[:,None] for i in range(4)))

def muestra(f,n,lo,hi,h=.012,lote=1000000,mira=None):
    "puntos parejos sobre la piel de la figura"
    lo,hi=T(lo),T(hi)
    R=[]
    m=0
    for _ in range(400):
        p=lo+(hi-lo)*uni(lote,3)
        d=en_lotes(f,p)
        p=p[d.abs()<h]
        for _ in range(3):
            p=p-en_lotes(f,p)[:,None]*normal(f,p)
        p=p[en_lotes(f,p).abs()<h*.12]
        if mira is not None:
            p=p[mira(p)]
        R.append(p)
        m+=len(p)
        if m>=n:
            break
    p=torch.cat(R)
    p=p[torch.randperm(len(p),device=D,generator=G)[:n]]
    return p,normal(f,p)

def tapado(f,p,n,r=.12):
    o=0
    for i in range(1,6):
        h=r*i/5
        o=o+(h-en_lotes(f,p+n*h)).clamp_min(0)/h*(.8**i)
    return (1-o*.42).clamp(0,1)

def sombra(f,p,n,L,lejos=1.6,k=9,pasos=28):
    L=T(L)
    r=torch.ones(len(p),device=D)
    t=torch.full((len(p),),.015,device=D)
    p=p+n*.004
    for _ in range(pasos):
        d=en_lotes(f,p+L*t[:,None])
        r=torch.minimum(r,(k*d/t).clamp(0,1))
        t=t+d.clamp(.012,.12)
        r=torch.where(t>lejos,r,r)
    return r

def alumbra(f,p,n,al,L=(-.45,.62,.65),luz=(1.25,1.12,.95),cielo=(.34,.42,.60),suelo=(.26,.20,.17),sss=0,piel=(1.,.35,.22),r=.12,som=True):
    L=nz(T(L))
    ao=tapado(f,p,n,r)
    s=sombra(f,p,n,L) if som else 1.
    nl=(n@L)
    dif=(nl*.9+.1).clamp(0,1)*s
    h=(n[:,1]*.5+.5)[:,None]
    c=al*((T(cielo)*h+T(suelo)*(1-h))*ao[:,None]+T(luz)*dif[:,None])
    if sss:
        g=(-en_lotes(f,p-L*.05-n*.0)/.05).clamp(0,1)
        c=c+al*T(piel)*(sss*(1-g)*(.35+.65*(1-nl.abs())))[:,None]*ao[:,None]
    H=nz(L+T([0,0,1.]))
    return c,ao,s

def guarda(nom,p,n,c,ex=None,ext=None):
    "posicion 16 bits, normal 8, extra 8, color raiz 8 bits (tope 4)"
    i=torch.randperm(len(p),device=D,generator=G)
    p,n,c=p[i],n[i],c[i]
    ex=(ex[i] if ex is not None else torch.zeros(len(p),device=D))
    m=float(p.abs().max()) if ext is None else ext
    a=np.zeros((len(p),12),np.uint8)
    a[:,:6]=((p/m).clamp(-1,1)*32767).round().cpu().numpy().astype('<i2').view(np.uint8).reshape(-1,6)
    a[:,6:9]=(n*127).round().cpu().numpy().astype(np.int8).view(np.uint8)
    a[:,9:12]=0
    b=((c.clamp(0,4)/4).sqrt()*255).round().cpu().numpy().astype(np.uint8)
    e=(ex.clamp(0,1)*255).round().cpu().numpy().astype(np.uint8)
    with open(SAL+nom+'.bin','wb') as o:
        o.write(np.array([len(p)],'<u4').tobytes()+np.array([m],'<f4').tobytes()+a[:,:6].tobytes()+a[:,6:9].tobytes()+e.tobytes()+b.tobytes())
    return m

def lee(nom):
    b=open(SAL+nom+'.bin','rb').read()
    n=int(np.frombuffer(b[:4],'<u4')[0])
    m=float(np.frombuffer(b[4:8],'<f4')[0])
    q=8
    p=np.frombuffer(b[q:q+6*n],'<i2').reshape(-1,3)/32767*m
    q+=6*n
    N=np.frombuffer(b[q:q+3*n],np.int8).reshape(-1,3)/127
    q+=3*n
    e=np.frombuffer(b[q:q+n],np.uint8)/255
    q+=n
    c=(np.frombuffer(b[q:q+3*n],np.uint8).reshape(-1,3)/255)**2*4
    return p,N,e,c

def foto(p,c,W=480,H=360,esc=1.1,cen=(0,0),yaw=0,pit=0,tam=2,fondo=(.02,.03,.07),dis=4.):
    "vista rapida"
    p=T(p)
    c=T(c)
    p=rot(rot(p,'y',yaw),'x',pit)
    s=dis/(dis-p[:,2]).clamp_min(.05)
    x=((p[:,0]-cen[0])*s/esc*H/2+W/2)
    y=(H/2-(p[:,1]-cen[1])*s/esc*H/2)
    ok=(p[:,2]<dis-.05)
    Z=torch.full((H*W,),-9.,device=D)
    I=T(fondo).repeat(H*W,1)
    r=range(tam)
    X=torch.cat([x+i for i in r for j in r]).long()
    Y=torch.cat([y+j for i in r for j in r]).long()
    z=p[:,2].repeat(tam*tam)
    C=c.repeat(tam*tam,1)
    k=(X>=0)&(Y>=0)&(X<W)&(Y<H)&ok.repeat(tam*tam)
    q=(Y*W+X)[k]
    z=z[k]
    C=C[k]
    Z.scatter_reduce_(0,q,z,'amax')
    g=z>=Z[q]-1e-6
    I[q[g]]=C[g]
    return (((1-torch.exp(-1.3*I)).clamp(0,1))**(1/1.0)*255).byte().reshape(H,W,3).cpu().numpy()[:,:,::-1]

def hoja(fotos,sal,col=4):
    import cv2
    fotos=[np.ascontiguousarray(f) for f in fotos]
    while len(fotos)%col:
        fotos.append(np.zeros_like(fotos[0]))
    cv2.imwrite(sal,np.vstack([np.hstack(fotos[i:i+col]) for i in range(0,len(fotos),col)]),[1,90])

def persona(J,s=1.,o=(0,0,0),pelo=0):
    "huesos -> conos. J en metros, de pie mide ~1.7"
    B=[]
    o=np.array(o,float)
    A=lambda a,b,r,q=None:B.append([*(np.array(J[a],float)*s+o),*(np.array(J[b],float)*s+o),r*s,(q or r)*s])
    A('pecho','cintura',.135,.105)
    A('cintura','cadera',.105,.125)
    A('hi','hd',.078)
    A('ci','cd',.100)
    A('pecho','cuello',.075,.052)
    A('cuello','cabeza',.050,.055)
    c=np.array(J['cabeza'],float)
    f=np.array(J.get('cara',[0,0,1]),float)
    f/=np.linalg.norm(f)
    for q,r in((c+[0,.045,0],.100),(c+f*.025,.092),(c+f*.055+[0,-.05,0],.060),(c-f*.035+[0,.03,0],.095)):
        B.append([*(q*s+o),*(q*s+o+1e-3),r*s,r*s])
    for l in'id':
        A('h'+l,'k'+l,.058,.043)
        A('k'+l,'m'+l,.043,.029)
        A('m'+l,'x'+l,.034,.024)
        A('c'+l,'r'+l,.090,.060)
        A('r'+l,'t'+l,.060,.037)
        A('t'+l,'p'+l,.038,.026)
    return B

def pose(**k):
    J=dict(cabeza=(0,1.60,.02),cuello=(0,1.45,0),pecho=(0,1.28,0),cintura=(0,1.08,0),cadera=(0,.95,0),hi=(-.17,1.38,0),hd=(.17,1.38,0),ki=(-.24,1.10,0),kd=(.24,1.10,0),mi=(-.26,.85,.04),md=(.26,.85,.04),ci=(-.09,.92,0),cd=(.09,.92,0),ri=(-.10,.50,.02),rd=(.10,.50,.02),ti=(-.10,.08,-.02),td=(.10,.08,-.02),pi=(-.11,.035,.13),pd=(.11,.035,.13))
    J.update(k)
    for l in'id':
        if 'x'+l not in J:
            a,b=np.array(J['k'+l],float),np.array(J['m'+l],float)
            J['x'+l]=tuple(b+(b-a)/np.linalg.norm(b-a)*.10)
    return J
