# Destellos con el criterio de WCAG 2.3.1, por zonas: python mide_destellos.py VIDEO [DESDE HASTA]
# Un destello = la luz sube y baja (o al reves) 10% o mas, con el lado oscuro bajo 0.80. Limite: 3 por segundo en 1/4 de un campo de 341x256 (de 1024x768).
# Tambien rojo saturado. Es una revision tecnica propia: no es un certificado ni un consejo medico.
import cv2,sys,numpy as np
v=cv2.VideoCapture(sys.argv[1])
F=v.get(5)
a=float(sys.argv[2]) if len(sys.argv)>2 else 0
b=float(sys.argv[3]) if len(sys.argv)>3 else 1e9
v.set(1,int(a*F))
W,H=64,36
lut=np.array([(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4) for c in np.arange(256)/255],np.float32)

def nuevo(n):
    return dict(e=np.full((H,W),np.nan,np.float32),d=np.zeros((H,W),np.int8),t=[])

def paso(s,x,um,ok):
    # e = ultimo extremo; d = sentido. Cuenta un cambio cuando se mueve um desde el extremo contrario
    if np.isnan(s['e'][0,0]):
        s['e']=x.copy()
        return np.zeros((H,W),bool)
    df=x-s['e']
    sube=(df>=um)&(s['d']<=0)&ok(s['e'],x)
    baja=(-df>=um)&(s['d']>=0)&ok(x,s['e'])
    c=sube|baja
    s['d'][sube]=1
    s['d'][baja]=-1
    s['e']=np.where(c|((s['d']==1)&(x>s['e']))|((s['d']==-1)&(x<s['e'])),x,s['e'])
    return c

L,R=nuevo(0),nuevo(0)
cl,cr=[],[]
i=0
peor=dict(luz=(0,0,0),rojo=(0,0,0))
kx,ky=int(W*341/1024),int(H*256/768)
box=lambda m:cv2.blur(m.astype(np.float32),(kx,ky),borderType=cv2.BORDER_CONSTANT).max()
n=int(F)
serie=[]
while i<(b-a)*F:
    ok_,f=v.read()
    if not ok_:
        break
    q=cv2.resize(lut[f],(W,H),interpolation=cv2.INTER_AREA)
    B,G,Ro=q[...,0],q[...,1],q[...,2]
    y=.2126*Ro+.7152*G+.0722*B
    c1=paso(L,y,.10,lambda o,m:np.minimum(o,m)<.80)
    s=Ro+G+B+1e-6
    sat=(Ro/s>=.8)
    r=np.where(sat,np.clip(Ro-G-B,0,1)*320,0).astype(np.float32)
    c2=paso(R,r,20,lambda o,m:True)
    cl.append(c1)
    cr.append(c2)
    cl=cl[-n:]
    cr=cr[-n:]
    for k,c in(('luz',cl),('rojo',cr)):
        t=np.sum(c,0)  # cambios en el ultimo segundo; 2 cambios = 1 destello
        nivel=0
        for z in range(1,9):
            if box(t>=z)>=.25:
                nivel=z
        if k=='luz':
            serie.append(nivel)
        if nivel>peor[k][0]:
            peor[k]=(nivel,round(a+i/F,2),round(float(box(t>=nivel)),2))
    i+=1
mal=0
for k,(z,t,p) in peor.items():
    print(f'{k}: lo mas fuerte son {z} cambios en 1 s ({z//2} destellos) en {t}s')
    mal|=z>6
if i<24:
    mal=1
    print('OJO: el video no trae cuadros')
print('limite: 6 cambios (3 destellos).','NO PASA' if mal else 'PASA',f'({i} cuadros)')
