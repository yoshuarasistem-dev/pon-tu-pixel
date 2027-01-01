# Puesto de comida sin manos ni bolsas -> v6seg/m1 (mesa) o m2 (puesto completo). Cuadros amarrados a uno de referencia: no tiembla. python hornea_mesa.py m1|m2
import cv2,numpy as np,subprocess,os,sys
A='C:/PROYECTO/camara/caminata-1.mp4'
w,h,W,H=1080,1920,640,360
k=sys.argv[1]
# inicio, dura, (x,y,ancho) al empezar y al acabar en pixeles de la referencia, zonas a borrar (letras)
C={'m1':(133.12,.72,(560,1290,900),(560,1270,760),[(850,1130,1080,1330)]),'m2':(110.93,.27,(545,1130,1050),(575,1120,700),[(60,600,420,960)])}
t0,du,c0,c1,Z=C[k]
r=subprocess.run(['ffmpeg','-v','error','-ss',str(t0),'-t',str(du),'-i',A,'-an','-r','30','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
F=np.frombuffer(r,np.uint8).reshape(-1,h,w,3)
n=len(F)
re=n//2
G=[cv2.cvtColor(f,6) for f in F]
p=cv2.goodFeaturesToTrack(G[re][700:],900,.008,12)+np.float32([0,700])
M=[None]*n
M[re]=np.eye(3)
for paso in (1,-1):
    pts=p.copy()
    ok=np.ones(len(p),bool)
    pr=G[re]
    i=re+paso
    while 0<=i<n:
        q,st,_=cv2.calcOpticalFlowPyrLK(pr,G[i],pts,None,winSize=(41,41),maxLevel=5)
        ok&=st[:,0]==1
        pts=q
        pr=G[i]
        a,_=cv2.findHomography(q[ok],p[ok],cv2.RANSAC,4.0)
        M[i]=a
        i+=paso
PR=np.zeros((h,w),np.float32)
[cv2.fillPoly(PR,[np.array(q,np.int32)],1) for q in ([(557,1066),(585,1061),(600,1056),(616,1056),(630,1060),(654,1064),(655,1150),(653,1180),(561,1166)],[(430,1134),(515,1130),(520,1142),(547,1143),(580,1175),(655,1183),(652,1212),(700,1222),(704,1262),(610,1281),(540,1255),(470,1225),(432,1195)])]
PR=cv2.GaussianBlur(PR,(0,0),2.2) if k=='m2' else PR*0  # olla y trastes conservan su color
I=[]
for i in range(n):
    f=cv2.warpPerspective(F[i],M[i],(w,h),flags=cv2.INTER_CUBIC,borderMode=1)
    for x0,y0,x1,y1 in Z:
        m=np.zeros((h,w),np.float32)
        m[y0:y1,x0:x1]=1
        m=cv2.GaussianBlur(m,(0,0),14)[:,:,None]
        f=(f*(1-m)+cv2.GaussianBlur(f,(0,0),26)*m).astype(np.uint8)
    I.append(f.astype(np.float32)/255)
print(k,n,'cuadros; residuo',round(float(np.mean([np.abs(cv2.cvtColor(a,6)-cv2.cvtColor(b,6))[1000:1500,200:900].mean() for a,b in zip(I,I[1:])])),4))
yy,xx=np.mgrid[0:H,0:W]
vi=np.clip(1.3-np.hypot((xx-320)/350,(yy-180)/215)**2.4,0,1)[:,:,None]*.95+.02
T=[]
os.makedirs(f'web/v6seg/{k}',exist_ok=True)
me=None
for j in range(56):
    q=j/55*(n-1.001)
    i=int(q)
    v=q-i
    a=I[i]*(1-v)+I[i+1]*v
    u=j/55
    cx,cy,an=[c0[z]+(c1[z]-c0[z])*u for z in range(3)]
    s=W/an
    a=cv2.warpAffine(a,np.array([[s,0,320-cx*s],[0,s,180-cy*s]]),(W,H),flags=cv2.INTER_AREA,borderMode=1)
    pr=cv2.warpAffine(PR,np.array([[s,0,320-cx*s],[0,s,180-cy*s]]),(W,H),flags=cv2.INTER_AREA)[:,:,None]
    me=me or a.mean()
    a=a*me/a.mean()
    a=np.clip(a,0,1)
    l=a.mean(2,keepdims=True)
    sa=a.max(2,keepdims=True)-a.min(2,keepdims=True)
    so=np.clip((l-.50)/.25,0,1)*np.clip((.26-sa)/.14,0,1)
    so=cv2.GaussianBlur(so.astype(np.float32),(0,0),1.2)[:,:,None]*(1-pr)
    a=a*(1+.10*pr)
    a=a*(1-so)+so*np.clip(.30+.62*(l-.5),0,.60)*np.array([.52,.84,1.18])  # lo blanco quemado se vuelve sol de la manana;a=np.clip(a+.7*(a-cv2.GaussianBlur(a,(0,0),2.2)),0,1);l=a.mean(2,keepdims=True);a=np.clip(l+(a-l)*1.85,0,1)**1.2*np.array([.92,.97,1.06]);a*=np.minimum(1,.80/np.maximum(a.max(2,keepdims=True),.01));a=np.clip(a*vi,0,1)
    (np.dstack([a[:,:,::-1],.35+.25*yy/H])*255).astype(np.uint8)[::-1].tofile(f'web/v6seg/{k}/{j:02d}.bin')
    if j in(0,27,55):
        T.append((a*255).astype(np.uint8))
cv2.imwrite(f'recorrido/v5/x_{k}.jpg',np.hstack(T))
