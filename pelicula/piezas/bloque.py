# El bloque de tiempo: todos los cuadros de la pelicula apilados en 12 meses; el hilo dorado es la vida del punto. Empieza y termina en el ojo (bucle).
import sys
sys.path.insert(0,'C:/PROYECTO/motor/diez')
from nubes import *
import cv2,glob,subprocess
S=sys.argv[1]
W,H=(1280,720) if len(sys.argv)<3 else (640,360)
N=[f for f in sorted(glob.glob(S+'/blo/*-*.png'))][:216]
V=torch.stack([torch.from_numpy(cv2.imread(f)[:,:,::-1].copy()) for f in N]).to(D).float()/255  # 216x180x320
ojo=cv2.imread(S+'/blo-ojo.png')
ojo=cv2.resize(ojo,(960,540),interpolation=cv2.INTER_AREA)[:,:,::-1].copy()
Z0,LZ=1.9,2.5
ns=len(N)
pm=ns//12

def zeta(i,ab):
    # ab: cuanto se abren los meses
    m=i//pm
    return Z0-(i+.5)/ns*LZ-m*.09*ab-ab*.0

P=[]
C=[]
I=[]
K=[]
bri=V.max(3).values.mean((1,2))
mej=[m*pm+int((bri[m*pm:(m+1)*pm]*torch.linspace(1.15,.95,pm,device=D)).argmax()) for m in range(12)]  # la cara de cada mes: su cuadro mas claro
h,w=V.shape[1:3]
yy,xx=torch.meshgrid(torch.arange(h,device=D),torch.arange(w,device=D),indexing='ij')
bx=(torch.minimum(xx,w-1-xx)<3)|(torch.minimum(yy,h-1-yy)<3)
for i in range(ns):
    L=V[i].max(2).values
    cara=(i%pm in(0,pm-1))
    pr=torch.where(bx,.95,.10 if cara else .085)*sm(.03,.16,L)+(bx*.10)
    k=uni(h*w).reshape(h,w)<pr
    q=k.nonzero().float()
    if i in mej:
        Q=torch.nn.functional.interpolate(V[i].permute(2,0,1)[None],scale_factor=2,mode='bilinear')[0].permute(1,2,0)
        k2=uni(h*2*w*2).reshape(h*2,w*2)<(sm(.02,.10,Q.max(2).values)*.97+.03)
        q2=k2.nonzero().float()
        P.append(torch.stack([(q2[:,1]+.5)/w/2*3.2-1.6,.9-(q2[:,0]+.5)/h/2*1.8],1))
        C.append(Q[k2]*1.25+.012)
        I.append(torch.full((len(q2),),(i//pm)*pm,device=D))
        K.append(torch.ones(len(q2),device=D))
    K.append(torch.zeros(len(q),device=D))
    P.append(torch.stack([(q[:,1]+uni(len(q)))/w*3.2-1.6,.9-(q[:,0]+uni(len(q)))/h*1.8],1))
    C.append(V[i][k])
    I.append(torch.full((len(q),),i,device=D))
P=torch.cat(P)
C=torch.cat(C)**1.05*1.12
I=torch.cat(I)
K=torch.cat(K)
J=(uni(len(P))-.5)*(1-K)-.5*K
# el ojo real, al frente, entero
q=torch.stack(torch.meshgrid(torch.arange(540,device=D),torch.arange(960,device=D),indexing='ij'),-1).reshape(-1,2).float()
OP=torch.stack([(q[:,1]+.5)/960*3.2-1.6,.9-(q[:,0]+.5)/540*1.8,q[:,0]*0+Z0+.012],1)
OC=torch.from_numpy(ojo).to(D).float().reshape(-1,3)/255
# el hilo dorado: cruza los 12 meses de lado a lado
nh=60000
hu=uni(nh)

def hilo(u):
    return torch.stack([.34*torch.sin(u*9.2)*torch.sin(u*math.pi)+.0*u,.20*torch.sin(u*13+.6)*torch.sin(u*math.pi)],1)

HP=hilo(hu)+nor(nh,2)*(.0035+.022*uni(nh,1)**4)
print(len(P)+len(OP)+nh,'puntos',flush=True)
AB=.46
GI=1.
HG=1.

def cuadro(yaw,pit,dis,cx,cy,cz,ab,ojo_a,hil,hg=1.):
    global HG
    HG=hg
    z=Z0-(I+.5+J*.9)/ns*LZ-(I//pm)*AB*ab+AB*ab*5.5
    p=torch.cat([torch.cat([P,z[:,None]],1),OP+T([0,0,AB*ab*5.5]),torch.cat([HP,(Z0+.05+AB*ab*5.5-hu*(LZ+.1+AB*ab*11))[:,None]],1)])
    n1,n2=len(P),len(P)+len(OP)
    c=torch.cat([C,OC,T([1.,.66,.22]).expand(nh,3)*(.55+.9*uni(nh,1)**3)])
    ok=torch.ones(len(p),dtype=torch.bool,device=D)
    ok[n1:n2]=uni(len(OP))<ojo_a
    ok[n2:]=(hu<hil)&(uni(nh)<HG)
    p,c=p[ok],c[ok]
    p=p-T([cx,cy,cz])
    p=rot(rot(p,'y',yaw),'x',pit)
    zc=dis-p[:,2]
    k=zc>.06
    p,c,zc=p[k],c[k],zc[k]
    f=H*1.12
    X=p[:,0]/zc*f+W/2
    Y=H/2-p[:,1]/zc*f
    R=(.0070/zc*f*torch.cat([torch.ones(n2,device=D),torch.full((nh,),.62,device=D)])[ok][k]).clamp(.55,5)
    niebla=torch.exp(-(zc-1.5).clamp_min(0)*.03)[:,None]
    c=c*niebla
    B=torch.full((H*W,),2**62,dtype=torch.int64,device=D)
    id_=torch.arange(len(p),device=D)
    hz=torch.cat([torch.zeros(n2,device=D),torch.full((nh,),9.,device=D)])[ok][k]
    zi=((zc-hz).clamp_min(.01)*4e5+zc*200).long()
    for a,b,r in((0,1.0,0),(1.0,2.,1),(2.,3.2,2),(3.2,9,4)):
        m=(R>=a)&(R<b)
        if not m.any():
            continue
        x,y,zz,ii,rr=X[m],Y[m],zi[m],id_[m],R[m]
        for u in range(-r,r+1):
            for v in range(-r,r+1):
                s=(u*u+v*v)<=(rr*rr*.95+.3)
                xx=(x+u).long()
                yy=(y+v).long()
                g=s&(xx>=0)&(yy>=0)&(xx<W)&(yy<H)
                B.scatter_reduce_(0,(yy*W+xx)[g],(zz[g]<<23)|ii[g],'amin')
    o=torch.zeros(H*W,3,device=D)
    g=B<2**62
    o[g]=c[B[g]&((1<<23)-1)]
    o=o.reshape(H,W,3).cpu().numpy()
    b=cv2.GaussianBlur(np.maximum(o-.35,0),(0,0),H/60)
    o=o+b*.55
    o=1-np.exp(-1.35*o)
    o=(o[:,:,::-1]/(1-np.exp(-1.35))).clip(0,1)
    return 1-(1-o)*(1-np.where((B.reshape(H,W)<2**62).cpu().numpy()[...,None],0,CIE.clip(0,1)))

r_=np.random.default_rng(4)
yy_,xx_=np.mgrid[0:H,0:W]
q_=T(np.stack([xx_/H*1.3+2,yy_/H*1.3,xx_*0],-1)).reshape(-1,3)
n1_=fbm(q_,5).reshape(H,W).cpu().numpy()
n2_=fbm(q_*.7+7,4).reshape(H,W).cpu().numpy()
CIE=(np.clip((n1_-.40)*2.4,0,1)**1.5)[...,None]*np.array([.42,.12,.26])*.42+(np.clip((n2_-.42)*2.4,0,1)**1.5)[...,None]*np.array([.36,.26,.06])*.34+np.array([.045,.016,.012])
for _ in range(1100):
    a_,b_=int(r_.random()*W),int(r_.random()*H)
    v_=r_.random()**5*.8+.06
    CIE[b_,a_]+=v_*np.array([1,.94,.86])
s5=lambda a,b,x:(lambda t:t*t*t*(t*(6*t-15)+10))(min(1,max(0,(x-a)/(b-a))))

def camino(t):
    # 16 s: ojo de frente -> se abre el bloque -> los 12 meses -> el hilo -> vuelve al ojo
    g=s5(1.2,6,t)-s5(11,15.2,t)
    ab=s5(3.5,7,t)-s5(10.6,14,t)
    return dict(yaw=(.80+.22*s5(5,12,t))*g,pit=(.30-.12*s5(5,12,t))*g,dis=1.72*(1-g)+(8.3-.8*s5(6,11,t))*g,cx=0,cy=-.02*g,cz=(Z0+AB*ab*5.5)*(1-g)+.62*g,ab=ab,ojo_a=1.,hil=s5(5.2,10.4,t),hg=1-s5(11.2,12.8,t))

if __name__=='__main__':
    if len(sys.argv)>2:
        F=[cuadro(**camino(t)) for t in(0,2.6,4.2,7.5,9.8,13.4)]
        cv2.imwrite(S+'/blo-prueba.jpg',np.vstack([np.hstack(F[:3]),np.hstack(F[3:])])*255)
        sys.exit()
    e=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -c:v libx264 -crf 17 -bf 0 -x264-params keyint=2000:min-keyint=2000:scenecut=0:mbtree=0 -pix_fmt yuv420p {S}/bloque.mp4',stdin=subprocess.PIPE)
    for q in range(480):
        e.stdin.write((cuadro(**camino(q/30))*255).astype(np.uint8).tobytes())
    e.stdin.close()
    e.wait()
    print('ok')
