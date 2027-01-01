# Paso 1 de la vuelta de 360: borra letreros siguiendolos con el movimiento. v360/*.bin -> recorrido/v5/limpio360.npy (sin tocar v360)
import numpy as np,cv2
from concurrent.futures import ThreadPoolExecutor as TP
D='web/v6seg/v360/'
n=600
yy,xx=np.mgrid[0:360,0:640]
vi=np.clip(1.3-np.hypot((xx-320)/350,(yy-180)/215)**2.4,0,1)*.95+.02
ve=np.maximum(vi,.22)[:,:,None].astype(np.float32)
R=lambda j:np.clip(np.fromfile(D+f'{j:03d}.bin',np.uint8).reshape(360,640,4)[::-1][:,:,:3]/ve,0,255).astype(np.uint8)
with TP(4) as ex:
    A=np.array(list(ex.map(R,range(n))))
G=[cv2.cvtColor(a,6) for a in A]

def mv(j):
    a,b=G[j][30:340,60:580],G[j+1][30:340,60:580]
    p=cv2.goodFeaturesToTrack(a,250,.01,9)
    if p is None:
        return 0.,0.
    q,s,_=cv2.calcOpticalFlowPyrLK(a,b,p,None,winSize=(35,35),maxLevel=4)
    r,s2,_=cv2.calcOpticalFlowPyrLK(b,a,q,None,winSize=(35,35),maxLevel=4)
    o=(s[:,0]==1)&(s2[:,0]==1)&(np.abs(r-p).max((1,2))<2)
    return tuple(np.median((q-p)[o,0],0).tolist()) if o.sum()>8 else (np.nan,np.nan)

with TP(4) as ex:
    M=np.array(list(ex.map(mv,range(n-1))))
for k in (0,1):
    m=np.isnan(M[:,k])
    M[m,k]=np.interp(np.flatnonzero(m),np.flatnonzero(~m),M[~m,k])
np.save('recorrido/v5/paso360.npy',np.r_[M,M[-1:]])
C=np.r_[np.zeros((1,2)),np.cumsum(M,0)]
# cuadro de referencia, x0,x1,y0,y1, desde, hasta, tipo
CA=[(360,95,312,188,258,336,402,'osc'),(390,245,318,238,322,366,420,'osc'),(320,300,470,284,360,286,348,'osc'),(335,-560,560,0,146,276,392,'pared')]

def lim(j):
    a=A[j].astype(np.float32)/255
    for r,x0,x1,y0,y1,d,h,t in CA:
        if not d<=j<=h:
            continue
        ox,oy=C[j]-C[r]
        if t=='osc':
            x,X,y,Y=[int(round(z)) for z in (x0+ox,x1+ox,y0+oy,y1+oy)]
            X,Y=min(X,640),min(Y,360)
            x,y=max(x,0),max(y,0)
            if X-x<6 or Y-y<20:
                continue
            z=a[y:Y,x:X]
            u=cv2.copyMakeBorder(z,24,24,0,0,cv2.BORDER_REFLECT)
            c=cv2.morphologyEx(u,cv2.MORPH_CLOSE,np.ones((37,1),np.uint8))[24:-24]
            c=cv2.GaussianBlur(c,(0,0),3)
            m=np.zeros(z.shape[:2],np.float32)
            m[6:-6 if Y<360 else None,(5 if x>0 else 0):(-5 if X<640 else None)]=1
            m=cv2.GaussianBlur(m,(0,0),2.5)[:,:,None]
            a[y:Y,x:X]=z*(1-m)+c*m
        else:
            # pared rosa: lo azul y la franja roja se rellenan con el color de la pared de al lado
            Y=int(np.clip(y1+oy,40,200))
            R_,G_,B_=a[...,0],a[...,1],a[...,2]
            pared=((R_-B_>.16)&(R_-G_>.10)&(R_>.35)).astype(np.uint8)
            pared[Y+60:]=0
            pared=cv2.morphologyEx(pared,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
            ll=cv2.connectedComponentsWithStats(pared)
            ok=[k for k in range(1,ll[0]) if ll[2][k,4]>2500]
            if not ok:
                continue
            pared=np.isin(ll[1],ok).astype(np.uint8)
            zona=np.zeros((360,640),np.uint8)
            iz=int(max(0,117+C[j][0]-C[345][0]))
            de=int(min(640,540+C[j][0]-C[320][0]))  # orillas reales de la pared
            if de-iz<8:
                continue
            zona[(0 if j>318 else 34):Y,iz:de]=1
            azul=(B_>R_*.80)&(zona>0)
            franja=(G_<R_*.42)&(zona>0)
            vieja=cv2.morphologyEx(np.pad(pared,70,mode='edge'),cv2.MORPH_CLOSE,np.ones((61,61),np.uint8))[70:-70,70:-70]&zona
            mala=cv2.dilate((azul|franja).astype(np.uint8),np.ones((17,17),np.uint8))&zona
            bu=((pared>0)&(mala==0)&(zona>0)).astype(np.float32)[:,:,None]
            if bu.sum()<150:
                continue
            re=0
            wt=0
            for s_,p_ in ((14,1.),(40,.02),(110,.0004)):
                re=re+p_*cv2.GaussianBlur(a*bu,(0,0),s_)
                wt=wt+p_*cv2.GaussianBlur(bu,(0,0),s_).reshape(360,640,1)
            m=cv2.GaussianBlur(mala.astype(np.float32),(0,0),3)[:,:,None]*cv2.GaussianBlur(zona.astype(np.float32),(0,0),1)[:,:,None]
            a=a*(1-m)+re/np.maximum(wt,1e-7)*m
    return (np.clip(a,0,1)*255).astype(np.uint8)

with TP(4) as ex:
    for j,z in zip(range(n),ex.map(lim,range(n))):
        A[j]=z
np.save('recorrido/v5/limpio360.npy',A)
L=[282,290,300,310,320,326,330,338,345,350,360,366,372,380,386,392,398,404,410,414]
T=[cv2.putText(A[j][:,:,::-1].copy(),str(j),(8,30),0,1,(0,255,255),2) for j in L]
cv2.imwrite('recorrido/v5/limpio360.jpg',np.vstack([np.hstack(T[i:i+4]) for i in range(0,20,4)]))
