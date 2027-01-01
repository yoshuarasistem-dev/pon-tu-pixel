# Toma en HD para la 10: sigue el centro que se le pide, quita el temblor, alenta con flujo optico y deja un clip limpio a 1280x720, 24 cuadros. python toma.py NOMBRE
import cv2,numpy as np,subprocess,sys,os,math,time,torch,torch.nn.functional as Fn
torch.set_grad_enabled(False)
cv2.setNumThreads(3)
DV='cuda'
A='C:/PROYECTO/camara/caminata-1.mp4'
B='C:/PROYECTO/camara/caminata-2.mp4'
TI='C:/PROYECTO/tinta-capitulo/LUPE-CONTRA-LA-TINTA.mp4'
M='C:/PROYECTO/motor/fuentes/mar/mar-aereo.webm'
OJ='C:/PROYECTO/motor/ojo/ojo-original.mp4'
W,H=1280,720
SA='C:/PROYECTO/motor/v10/'
# archivo, inicio, dura, [(t,cx,cy,ancho 0..1)], sale en s, gama, saturacion, tono BGR, ida y vuelta, quita temblor
C=dict(
 calle=(A,58.2,3.4,[(0,.5,.40,1.),(3.4,.5,.40,.86)],12,1.12,1.4,(.96,1,1.04),0,1),
 palmera=(A,330.5,1.5,[(0,.5,.19,1.),(1.5,.5,.19,.94)],12,1.05,1.42,(1.04,.98,.94),0,1),
 casas=(A,708.4,1.5,[(0,.5,.335,1.),(1.5,.5,.335,.95)],12,1.15,1.4,(1,1,1.02),0,1),
 reja=(A,293.0,2.7,[(0,.5,.5,1.),(2.7,.5,.5,.9)],12,1.2,1.25,(1.02,1,1),0,1),
 tarde=(A,77.2,3.0,[(0,.5,.32,1.),(3.0,.5,.32,.94)],16,1.35,1.35,(.97,.96,1.06),0,1),
 tenis=(A,706.0,1.7,[(0,.475,.36,.52),(.6,.50,.40,.56),(1.7,.31,.37,.70)],12,1.15,1.35,(1,1,1),0,1),
 perritos=(A,256.2,.66,[(0,.752,.360,.478),(.66,.650,.372,.478)],14,1.3,1.45,(1.03,.98,.95),1,0),
 arbol=(A,420.95,1.15,[(0,.5,.16,1.),(1.15,.5,.16,.95)],12,1.1,1.35,(1,1,1),0,1),
 silla=(A,831.0,5.0,[(0,.655,.695,.667),(5,.655,.695,.60)],12,1.1,1.15,(1.03,1,.98),0,1),
 sol=(A,686.5,.36,[(0,.5,.5,1.),(.36,.5,.5,.94)],12,1.1,1.3,(.70,.90,1.08),1,1),
 palmas=(B,.6,3.4,[(0,.5,.235,1.),(3.4,.5,.235,.94)],12,1.1,1.42,(1.02,1,.98),0,1),
 flores=(B,8.6,1.9,[(0,.655,.372,.42),(.9,.71,.372,.42),(1.9,.825,.345,.42)],9,1.12,1.6,(1.0,1.0,1.0),0,1),
 blanco=(B,93.72,.32,[(0,.70,.525,.60),(.32,.70,.52,.60)],9,1.1,1.25,(.98,1,1.03),1,1),
 sombra=(B,95.85,.75,[(0,.72,.905,.60),(.75,.72,.905,.60)],9,1.2,1.2,(.95,1,1.06),1,1),
 puesto=(A,110.93,.27,[(0,.585,.632,.66),(.27,.575,.630,.60)],10,1.05,1.35,(1,1,1.03),1,1),
 calandria=(A,430.95,1.25,[(0,.5,.462,.98),(1.25,.5,.475,.92)],11,1.1,1.42,(1,1,1.02),0,1),
 seto=(A,465.7,1.0,[(0,.5,.54,1.),(1.0,.5,.54,.95)],12,1.12,1.42,(1.02,1,.99),0,1),
 copa=(A,495.7,.48,[(0,.46,.17,.92),(.48,.46,.17,.86)],12,1.0,1.45,(.98,1,1.02),0,1),
 cables=(A,504.2,1.2,[(0,.5,.34,1.),(1.2,.5,.34,.95)],12,1.1,1.4,(1,1,1),0,1),
 rojo=(B,242.6,.62,[(0,.5,.27,1.),(.62,.5,.27,.94)],12,1.1,1.38,(1,.99,1.02),0,1),
 mar=(M,14.0,20.0,[(0,.5,.5,.94),(20,.5,.5,.80)],20,1.08,1.22,(1.03,1.01,.98),0,0),
 ojo=(OJ,28.25,2.9,[(0,.5,.5,.74),(2.9,.5,.5,.66)],17,1.05,1.2,(1,1,1),1,0),
 lupe1=(TI,73.0,4.9,[(0,.5,.5,1.),(4.9,.5,.5,.96)],11,1.05,1.08,(1,1,1),0,0),
 lupe2=(TI,87.0,4.0,[(0,.5,.5,1.),(4.0,.5,.5,.96)],11,1.05,1.08,(1,1,1),0,0),
 lupe3=(TI,114.0,3.6,[(0,.5,.5,1.),(3.6,.5,.5,.97)],11,1.05,1.08,(1,1,1),0,0))

def sin_cartel(F):
    "el cartel del puesto (letras y retrato) se vuelve una mancha de color"
    m=np.zeros(F.shape[1:3],np.float32)
    cv2.fillPoly(m,[np.array([(110,770),(480,770),(480,1150),(110,1150)],np.int32)],1)
    m=cv2.GaussianBlur(m,(0,0),9)[...,None]
    return np.array([(q*(1-m)+cv2.GaussianBlur(q,(0,0),34)*m).astype(np.uint8) for q in F])

def sin_letrero(F):
    "el letrero rojo de la reja se tapa con la reja misma"
    R=[]
    for q in F:
        a=q.astype(np.int16)
        m=((a[...,2]-a[...,1]>105)&(a[...,2]>120)).astype(np.uint8)
        m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((41,41),np.uint8))
        k,l,e,_=cv2.connectedComponentsWithStats(m)
        o=np.zeros_like(m)
        for i in range(1,k):
            if e[i,4]>700:
                o[l==i]=1
        o=cv2.dilate(o,np.ones((17,17),np.uint8))
        R.append(cv2.inpaint(q,o,7,cv2.INPAINT_TELEA) if o.any() else q)
    return np.array(R)

n=sys.argv[1]
f,t0,du,K,sale,gam,sat,tono,vuelta,quieta=C[n]
i=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,avg_frame_rate:stream_side_data=rotation','-of','default=nw=1:nk=1',f],capture_output=True,text=True).stdout.split()
w,h=int(i[0]),int(i[1])
a,b=i[2].split('/')
fps=min(float(a)/float(b),30)
giro=len(i)>3 and abs(int(float(i[3])))==90
(w,h)=(h,w) if giro else (w,h)
ANO=w
e=min(1,2200/max(w,h))
w,h=int(w*e)//2*2,int(h*e)//2*2
t9=time.time()

def abre(vf,pix):
    # la tarjeta integrada abre el video; si no puede, lo abre el procesador
    for hw in(['-hwaccel','d3d11va','-hwaccel_device','1'],[]):
        p=subprocess.Popen(['ffmpeg','-v','error',*hw,'-ss',str(t0),'-t',str(du),'-i',f,'-an','-r',str(fps),'-vf',vf,'-f','rawvideo','-pix_fmt',pix,'-'],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
        yield p

def cuadros(vf,pix,forma):
    k=int(np.prod(forma))
    ok=0
    for p in abre(vf,pix):
        while True:
            b=p.stdout.read(k)
            if len(b)<k:
                break
            ok+=1
            yield np.frombuffer(b,np.uint8).reshape(forma)
        p.wait()
        if ok:
            return

if quieta:
    G=list(cuadros(f'scale={w//2}:{h//2}:flags=area','gray',(h//2,w//2)))
    N=len(G)
else:
    N=sum(1 for _ in cuadros('scale=64:64','gray',(64,64)))
t=np.arange(N)/fps
K=np.array(K,float)
cx,cy,an=[np.interp(t,K[:,0],K[:,j]) for j in(1,2,3)]
P=np.c_[cx*w,cy*h]
an=an*w
if quieta and N>3:
    Q=[np.zeros(2)]
    for u,v in zip(G,G[1:]):
        p=cv2.goodFeaturesToTrack(u,500,.01,10)
        q,st,_=cv2.calcOpticalFlowPyrLK(u,v,p,None,winSize=(31,31),maxLevel=4)
        o=st[:,0]==1
        Q.append(Q[-1]+np.median((q-p)[o,0],0)*2)
    Q=np.array(Q)
    x=np.arange(N)
    g=np.exp(-((x[:,None]-x[None])/8.)**2/2)
    g/=g.sum(1,keepdims=True)
    P=g@(P-Q)+Q
    an=g@an
    del G
if n=='ojo':
    # la pupila siempre al centro
    p=np.array([313.,469.])*w/ANO
    Q=[]
    def afina(g0,p):
        x,y=map(int,p)
        r=int(48*w/ANO)
        a=max(0,x-r)
        b=max(0,y-r)
        g=cv2.GaussianBlur(g0,(0,0),5*w/ANO)[b:y+r,a:x+r].astype(np.float32)
        yy,xx=np.mgrid[b:b+g.shape[0],a:a+g.shape[1]]
        q=np.clip(np.percentile(g,9)+6-g,0,None)*np.exp(-((xx-p[0])**2+(yy-p[1])**2)/(900*(w/ANO)**2))
        return np.array([(q*xx).sum(),(q*yy).sum()])/max(q.sum(),1e-3)
    for g0 in cuadros(f'scale={w}:{h}:flags=area','gray',(h,w)):
        for _ in range(4):
            p=afina(g0,p)
        Q.append(p.copy())
    Q=np.array(Q[:N])
    x=np.arange(N)
    g=np.exp(-((x[:,None]-x[None])/2.)**2/2)
    g/=g.sum(1,keepdims=True)
    P=g@Q
ah=an*H/W
P[:,0]=np.clip(P[:,0],an/2,w-an/2) if n!='perritos' else P[:,0]
P[:,1]=np.clip(P[:,1],ah/2,h-ah/2)
yy,xx=torch.meshgrid(torch.arange(H,device=DV).float(),torch.arange(W,device=DV).float(),indexing='ij')

def gs(A,sg):
    r=max(1,int(3*sg+.5))
    k=torch.exp(-torch.arange(-r,r+1,device=DV).float()**2/(2*sg*sg))
    k=k/k.sum()
    c=A.shape[0]
    A=Fn.conv2d(Fn.pad(A[None],(r,r,0,0),mode='replicate'),k.view(1,1,1,-1).expand(c,1,1,-1),groups=c)
    return Fn.conv2d(Fn.pad(A,(0,0,r,r),mode='replicate'),k.view(1,1,-1,1).expand(c,1,-1,1),groups=c)[0]

def toma_(A,X,Y,ww,hh,m='bilinear'):
    return Fn.grid_sample(A[None],torch.stack([(X+.5)/ww*2-1,(Y+.5)/hh*2-1],-1)[None],mode=m,padding_mode='border',align_corners=False)[0]

I=[]
J=[]
me=0
for j,c in enumerate(cuadros(f'scale={w}:{h}:flags=area','bgr24',(h,w,3))):
    if j>=N:
        break
    if n=='reja':
        c=sin_letrero(c[None])[0]
    elif n=='puesto':
        c=sin_cartel(c[None])[0]
    A=torch.from_numpy(c.copy()).to(DV).permute(2,0,1).float()/255
    s=W/an[j]
    A=gs(A,.42/s) if s<.77 else A
    z=toma_(A,(xx-W/2)/s+P[j,0],(yy-H/2)/s+P[j,1],w,h,'bilinear' if s<1 else 'bicubic').clamp(0,1)
    me+=float(z.mean())
    I.append((z*255).byte())
    J.append((Fn.avg_pool2d(z.mean(0)[None,None],2)[0,0]*255).byte().cpu().numpy())
N=len(I)
me/=N
D=cv2.DISOpticalFlow_create(2)
FL={}
fl=lambda z:z.float()/255
dif=[]
fo=lambda a:Fn.interpolate(torch.from_numpy(a).to(DV).permute(2,0,1)[None]*2,size=(H,W),mode='bilinear',align_corners=False)[0]
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-an','-c:v','h264_nvenc','-preset','p5','-rc','constqp','-qp','13','-bf','0','-g','24','-pix_fmt','yuv420p',SA+f'tomas/{n}.mp4'],stdin=subprocess.PIPE)
T_=int(sale*24)
R=[]
an_=None
tn=torch.tensor(tono,device=DV).float()[:,None,None]
for j in range(T_):
    u=j/(T_-1)
    u=(.5-.5*np.cos(2*np.pi*u)) if vuelta else u
    q=u*(N-1.001)
    k=int(q)
    u=float(q-k)
    if N/T_>.98:
        a=fl(I[min(int(round(q)),N-1)])
    else:
        if k not in FL:
            FL={z:FL[z] for z in FL if abs(z-k)<3}
            FL[k]=(fo(D.calc(J[k],J[k+1],None)),fo(D.calc(J[k+1],J[k],None)))
        f_,b_=FL[k]
        a=toma_(fl(I[k]),xx-f_[0]*u,yy-f_[1]*u,W,H)*(1-u)+toma_(fl(I[k+1]),xx-b_[0]*(1-u),yy-b_[1]*(1-u),W,H)*u
    a=a*(1+(me/max(float(a.mean()),.02)-1)*.6)
    a=(a+.40*(a-gs(a,1.8))).clamp(0,1)**gam*tn
    l=a.mean(0,keepdim=True)
    a=((l+(a-l)*sat-.5)*1.06+.5).clamp(0,1)
    v=float(a.mean())
    dif.append(0 if an_ is None else abs(v-an_))
    an_=v
    b=(a*255).byte().permute(1,2,0).cpu().numpy()
    p.stdin.write(b.tobytes())
    if j in(0,T_//3,2*T_//3,T_-1):
        R.append(cv2.resize(b,(480,270),interpolation=3))
p.stdin.close()
p.wait()
q=np.hstack(R)
cv2.putText(q,n,(10,30),0,1,(0,255,255),2)
cv2.imwrite(SA+f'hojas/{n}.jpg',q)
print(n,N,'cuadros ->',T_,'salto de luz maximo',round(max(dif),4),round(time.time()-t9),'s',flush=True)
