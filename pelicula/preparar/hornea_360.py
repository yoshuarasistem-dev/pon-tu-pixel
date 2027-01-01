# Vuelta real de 360 en una plaza: nivelada, a velocidad pareja y sin el tramo en que regresa. -> v6seg/v360/000..599.bin
import cv2,numpy as np,subprocess,os
A='C:/PROYECTO/camara/caminata-1.mp4'
t0,t1=457.0,475.4
w,h=720,800
W,H=640,360
NF=600
r=subprocess.run(['ffmpeg','-v','error','-ss',str(t0),'-t',str(t1-t0),'-i',A,'-an','-r','30','-vf','scale=720:1280,crop=720:800:0:0','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
F=np.frombuffer(r,np.uint8).reshape(-1,h,w,3)
n=len(F)
tt=t0+np.arange(n)/30
Q=np.load('recorrido/v5/giro.npy')
S=np.load('recorrido/v5/giro2.npy')
g=lambda a,s:(lambda K:K@a)((lambda d:np.exp(-d**2/2)/np.exp(-d**2/2).sum(1,keepdims=True))((np.arange(len(a))[:,None]-np.arange(len(a))[None])/s))
X=np.interp(tt,454+(36+np.arange(len(S)))/15,S[:,0])
yq=np.interp(tt,454+np.arange(len(Q))/15,Q[:,1])*720/540
ro=np.interp(tt,454+np.arange(len(Q))/15,Q[:,2])
dy=g(yq,14)-yq
dr=ro-g(ro,14)
i0=int((463.3-t0)*30)
xc=X[i0]
i1=i0+int(np.argmax(X[i0+60:]>xc))+60
idx=np.r_[np.arange(0,i0),np.arange(i1,n)]
g1=[cv2.cvtColor(F[i][120:560],6) for i in idx]
sf=cv2.SIFT_create(900)
dx=[0.]

def paso(a,b):
    p=cv2.goodFeaturesToTrack(a,400,.01,10)
    q,st,_=cv2.calcOpticalFlowPyrLK(a,b,p,None,winSize=(41,41),maxLevel=5)
    r,s2,_=cv2.calcOpticalFlowPyrLK(b,a,q,None,winSize=(41,41),maxLevel=5)
    o=(st[:,0]==1)&(s2[:,0]==1)&(np.abs(r-p).max((1,2))<1.5)
    return float(np.median((q-p)[o,0,0])) if o.sum()>12 else np.nan

for a_,b_ in zip(g1,g1[1:]):
    dx.append(-paso(a_,b_))
dx=np.array(dx)
dx[i0]=np.nan
mal=np.isnan(dx)
dx[mal]=np.interp(np.flatnonzero(mal),np.flatnonzero(~mal),dx[~mal])
sg=np.sign(np.median(dx))
dx=dx*sg
print('paso medio',np.median(dx).round(1),'max',dx.max().round(1),'fallas',mal.sum())
xx_=np.maximum.accumulate(np.cumsum(dx))+np.arange(len(idx))*.05
print('salto',tt[i0],tt[i1],'px',xx_[0],xx_[-1])
u=np.linspace(0,1,NF)
u=u+.0*u
pos=np.interp(xx_[0]+u*(xx_[-1]-xx_[0]),xx_,np.arange(len(idx)))
pos=g(pos,5)

def cuad(k):
    i=idx[k]
    M=cv2.getRotationMatrix2D((360,530),float(np.clip(dr[i],-4,4)),1.06*W/w)
    M[:,2]+=[320-360,205-530+float(np.clip(dy[i],-55,55))*.8]
    a=cv2.warpAffine(F[i],M,(W,H),flags=cv2.INTER_AREA,borderMode=1).astype(np.float32)/255
    q=np.clip(1-abs(tt[i]-471.2)/1.75,0,1)*3
    if q>0:
        b=cv2.GaussianBlur(a,(0,0),8)
        m=np.clip((262-np.arange(H))/40,0,1)[:,None,None]*min(q,1)
        ro_=((a[:,:,2]-a[:,:,1]>.07)&(a[:,:,2]-a[:,:,0]>.09)).astype(np.uint8)
        ro_=cv2.morphologyEx(cv2.morphologyEx(ro_,cv2.MORPH_OPEN,np.ones((5,5),np.uint8)),cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(61,61)))
        c_,l_,e_,_=cv2.connectedComponentsWithStats(ro_)
        ro_=np.isin(l_,[z for z in range(1,c_) if e_[z,4]>9000]).astype(np.float32)
        m=m*cv2.GaussianBlur(ro_,(0,0),4)[:,:,None]
        a=a*(1-m)+b*m  # el letrero del taller queda sin leerse
    return a

D=cv2.DISOpticalFlow_create(1)
C={}
FL={}
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
vi=np.clip(1.3-np.hypot((xx-320)/350,(yy-180)/215)**2.4,0,1)[:,:,None]*.95+.02
os.makedirs('web/v6seg/v360',exist_ok=True)
T=[]
mm=None
gr=lambda a:cv2.cvtColor((a*255).astype(np.uint8),6)
for j,p in enumerate(pos):
    k=min(int(p),len(idx)-2)
    v=np.float32(p-k)
    for z in (k,k+1):
        if z not in C:
            C[z]=cuad(z)
    for z in [z for z in C if z<k-1]:
        del C[z]
    if k==i0-1:
        a=C[k]*(1-v)+C[k+1]*v
    else:
        if k not in FL:
            FL={k:(D.calc(gr(C[k]),gr(C[k+1]),None),D.calc(gr(C[k+1]),gr(C[k]),None))}
        f,b=FL[k]
        a=cv2.remap(C[k],xx-f[...,0]*v,yy-f[...,1]*v,1,borderMode=1)*(1-v)+cv2.remap(C[k+1],xx-b[...,0]*(1-v),yy-b[...,1]*(1-v),1,borderMode=1)*v
    a=np.clip(a+.6*(a-cv2.GaussianBlur(a,(0,0),2)),0,1)
    l=a.mean(2,keepdims=True)
    a=np.clip(l+(a-l)*1.65,0,1)**1.35*np.array([.80,.96,1.10])
    me=a.mean()
    mm=me if mm is None else mm*.97+me*.03
    a=a*(mm*.35+.17*.65)/max(me,.03)
    a*=np.minimum(1,.80/np.maximum(a.max(2,keepdims=True),.01))
    a=np.clip(a*vi,0,1)
    (np.dstack([a[:,:,::-1],.35+.25*yy/H])*255).astype(np.uint8)[::-1].tofile(f'web/v6seg/v360/{j:03d}.bin')
    if j%30==15:
        T.append((a*255).astype(np.uint8))
cv2.imwrite('recorrido/v5/w360.jpg',np.vstack([np.hstack(T[i:i+5]) for i in range(0,20,5)]))
js=int(np.searchsorted(pos,i0-.5))-1
open('recorrido/v5/js.txt','w').write(str(js))
print(n,'cuadros, union en',js)
