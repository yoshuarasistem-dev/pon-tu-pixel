# Perritos (p1) y calandria (c1) -> v6seg. Centros por keyframes, estabilizado con el fondo. python hornea_v6.py p1|c1
import cv2,numpy as np,sys,os,subprocess
A='C:/PROYECTO/camara/caminata-1.mp4'
k=sys.argv[1]
w,h,W,H=1080,1920,640,360
C={'p1':(256.18,.78,[(0,.70,.352,.52),(.32,.605,.367,.51),(.57,.60,.396,.50),(.78,.582,.374,.50)]),'c1':(430.45,1.7,[(0,.20,.478,.52),(.55,.25,.493,.55),(1.05,.31,.50,.60),(1.55,.375,.507,.70),(1.7,.37,.508,.74)])}
t0,du,K=C[k]
r=subprocess.run(['ffmpeg','-v','error','-ss',str(t0),'-t',str(du),'-i',A,'-an','-r','30','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
F=np.frombuffer(r,np.uint8).reshape(-1,h,w,3)
n=len(F)
t=np.arange(n)/30
Kt=np.array(K)
cx,cy,an=[np.interp(t,Kt[:,0],Kt[:,i]) for i in (1,2,3)]
P=np.c_[cx*w,cy*h]
G=[cv2.resize(cv2.cvtColor(f,6),(540,960)) for f in F]
a=np.zeros(2)
Q=[a]
for u,v in zip(G,G[1:]):
    p=cv2.goodFeaturesToTrack(u,500,.01,10)
    q,st,_=cv2.calcOpticalFlowPyrLK(u,v,p,None,winSize=(31,31),maxLevel=4)
    o=st[:,0]==1
    a=a+np.median((q-p)[o,0],0)*2
    Q.append(a)
Q=np.array(Q)
x=np.arange(n)
g=np.exp(-((x[:,None]-x[None])/7.)**2/2)
g/=g.sum(1,keepdims=True)
P=g@(P-Q)+Q
an=g@an*w  # sigue al fondo sin temblor y al sujeto despacio
P[:,0]=np.clip(P[:,0],an/2-(60 if k=='c1' else 0),w-an/2)
yy,xx=np.mgrid[0:H,0:W]
vi=np.clip(1.3-np.hypot((xx-320)/350,(yy-180)/215)**2.4,0,1)[:,:,None]*.95+.02
I=[]
for i in range(n):
    s=W/an[i]
    I.append(cv2.warpAffine(F[i],np.array([[s,0,320-P[i,0]*s],[0,s,180-P[i,1]*s]]),(W,H),flags=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC,borderMode=1).astype(np.float32)/255)
D=cv2.DISOpticalFlow_create(2)
J=[cv2.cvtColor((a*255).astype(np.uint8),6) for a in I]
FL={}
X=xx.astype(np.float32)
Y=yy.astype(np.float32)
me=np.mean([a.mean() for a in I])
T=[]
os.makedirs(f'web/v6seg/{k}',exist_ok=True)
for j in range(56):
    q=j/55*(n-1.001)
    i=int(q)
    u=q-i
    if i not in FL:
        FL[i]=(D.calc(J[i],J[i+1],None),D.calc(J[i+1],J[i],None))
    f,b=FL[i]
    a=cv2.remap(I[i],X-f[...,0]*u,Y-f[...,1]*u,1,borderMode=1)*(1-u)+cv2.remap(I[i+1],X-b[...,0]*(1-u),Y-b[...,1]*(1-u),1,borderMode=1)*u
    a=a*me/a.mean()
    a=np.clip(a+.8*(a-cv2.GaussianBlur(a,(0,0),2.2)),0,1)
    l=a.mean(2,keepdims=True)
    a=np.clip(l+(a-l)*1.75,0,1)**1.45*np.array([.88,.97,1.08])
    a*=np.minimum(1,.80/np.maximum(a.max(2,keepdims=True),.01))
    a=np.clip(a*vi,0,1)
    a=a*np.clip((xx-26)/30,0,1)[:,:,None] if k=='p1' else a
    (np.dstack([a[:,:,::-1],.35+.25*yy/H])*255).astype(np.uint8)[::-1].tofile(f'web/v6seg/{k}/{j:02d}.bin')
    if j%11==0:
        T.append((a*255).astype(np.uint8))
cv2.imwrite(f'recorrido/v5/w_{k}.jpg',np.hstack(T))
print(k,n)
