# La Tierra de la palma (historia 9, 364 a 402 s) traia el polo negro: aqui se mide donde esta el planeta en cada cuadro y se guarda en polo.pt
import subprocess,numpy as np,torch,cv2
W,H,A,B=640,360,364.,404.
p=subprocess.Popen(['ffmpeg','-v','error','-ss',str(A),'-t',str(B-A),'-i','C:/PROYECTO/salida/LA-HISTORIA-9.mp4','-an','-vf',f'fps=24,scale={W}:{H}:flags=area','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
R=[]
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3:
        break
    I=np.frombuffer(b,np.uint8).reshape(H,W,3).astype(np.float32)/255
    I=cv2.GaussianBlur(I,(0,0),1.2)
    m=((I[:,:,2]-I[:,:,0])>.035).astype(np.uint8)
    n,l,s,c=cv2.connectedComponentsWithStats(cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)))
    r=(np.nan,)*3
    if n>1:
        k=1+int(np.argmax(s[1:,4]))
        x,y,w,h,a=s[k]
        if w>12 and .8<w/h<1.25:
            r=(x+w/2,y+h/2,(w+h)/4)
    R.append(r)
R=np.array(R)
t=A+np.arange(len(R))/24
ok=~np.isnan(R[:,0])
print('cuadros',len(R),'con planeta',ok.sum(),'de %.1f a %.1f'%(t[ok][0],t[ok][-1]))
for q in range(0,len(R),36):
    print('%.1f'%t[q],np.round(R[q],1),end=' | ')
S=np.stack([np.interp(t,t[ok],R[ok,j]) for j in range(3)],1)
for j in range(3):
    m=np.array([np.median(S[max(0,i-4):i+5,j]) for i in range(len(S))])
    k=np.hanning(9)
    S[:,j]=np.convolve(np.pad(m,4,'edge'),k/k.sum(),'valid')
torch.save(dict(t0=A,ini=float(t[ok][0]),fin=float(t[ok][-1]),c=torch.tensor(S/360*2,dtype=torch.float32)),'C:/PROYECTO/motor/v10/polo.pt')
