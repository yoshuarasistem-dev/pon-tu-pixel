# La Tierra real girando: 11 fotos de NASA EPIC (satelite DSCOVR) del 29-dic-2026 -> web/v6seg/tierra/000..331.bin
# Cada pixel busca su latitud y longitud en las dos fotos mas cercanas. Gira de Africa a Mexico. Credito: NASA EPIC Team.
import cv2,numpy as np,json,os
from concurrent.futures import ThreadPoolExecutor as TP
D='recorrido/tierra-nasa/'
J=json.load(open(D+'datos.json'))
W,H,RA,NF=640,360,137,332
LA0,LO0,LO1=np.radians(-13),16.,-100.
r=np.radians
F=[]
for q in J:
    a=cv2.imread(D+q['image']+'.png').astype(np.float32)/255
    m=(a.max(2)>.06).astype(np.uint8)
    n,l,e,c=cv2.connectedComponentsWithStats(m)
    k=1+int(np.argmax(e[1:,4]))
    x,y,w,h=e[k,:4]
    F.append(dict(a=cv2.GaussianBlur(a,(0,0),1.6),cx=x+w/2,cy=y+h/2,rx=w/2-3,ry=h/2-3,la=r(q['centroid_coordinates']['lat']),lo=q['centroid_coordinates']['lon']))
print([(round(f['lo']),round(f['rx']),round(f['ry'])) for f in F])
SS=2
yy,xx=np.mgrid[0:H*SS,0:W*SS].astype(np.float32)
X=(xx-(W*SS-1)/2)/(RA*SS)
Y=((H*SS-1)/2-yy)/(RA*SS)
R2=X*X+Y*Y
Z=np.sqrt(np.clip(1-R2,0,1))
den=np.sqrt(R2)

def vista(lo):
    # vector en la Tierra para cada pixel
    y1=Y*np.cos(LA0)+Z*np.sin(LA0)
    z1=-Y*np.sin(LA0)+Z*np.cos(LA0)
    la=np.arcsin(np.clip(y1,-1,1))
    L=r(lo)+np.arctan2(X,z1)
    su=np.zeros(X.shape+(3,),np.float32)
    pe=np.zeros(X.shape,np.float32)
    ve=pe.copy()
    for f in F:
        d=((lo-f['lo']+180)%360)-180
        if abs(d)>58:
            continue
        dl=L-r(f['lo'])
        u=np.cos(la)*np.sin(dl)
        v=np.sin(la)*np.cos(f['la'])-np.cos(la)*np.cos(dl)*np.sin(f['la'])
        w=np.sin(la)*np.sin(f['la'])+np.cos(la)*np.cos(dl)*np.cos(f['la'])
        ve=np.maximum(ve,np.clip((w-.035)/.27,0,1)*(1 if abs(d)<34 else 0))
        g=np.clip((w-.10)/.45,0,1)**1.5*max(0,1-abs(d)/34.)**1.2+np.clip((w-.06)/.3,0,1)*1e-3
        if g.max()<=0:
            continue
        c=cv2.remap(f['a'],(f['cx']+u*f['rx']).astype(np.float32),(f['cy']-v*f['ry']).astype(np.float32),cv2.INTER_LINEAR)
        lu=1/np.clip(.42+.58*np.clip(w,0,1),.4,1)
        su+=c*(g*lu)[:,:,None]
        pe+=g
    return su/np.maximum(pe,1e-5)[:,:,None],ve*ve*(3-2*ve)*np.clip(pe/4e-4,0,1)

def haz(j):
    u=j/(NF-1)
    lo=LO0+(LO1-LO0)*u
    c,ok=vista(lo)
    c=np.clip((c-.085)/.70,0,1)
    l=c.mean(2,keepdims=True)
    c=np.clip(l+(c-l)*1.95,0,1)
    c=c**.92
    c=np.clip(c+.55*(c-cv2.GaussianBlur(c,(0,0),2.4)),0,1)
    c=.80*(1-np.exp(-c/.62))/(1-np.exp(-1/.62))
    luz=np.clip(.20+.80*Z**.55,0,1)*np.clip(1.04-.40*np.clip(X*.75-Y*.25,0,1)**1.6,0,1)  # borde suave y un poco de sombra a la derecha
    bo=cv2.GaussianBlur((R2<1).astype(np.float32),(0,0),1.0)
    c=c*(luz*ok*bo)[:,:,None]
    at=np.exp(-np.clip(den-1,0,9)/.030)*(den>=.985)*.42+np.exp(-((1-den)/.05)**2)*(den<1)*.16
    at=at*np.clip(.85-.45*X,.2,1)
    c=c+at[:,:,None]*np.array([1.,.62,.30],np.float32)  # aire azul, delgado (BGR)
    c=cv2.resize(np.clip(c,0,1).astype(np.float32),(W,H),interpolation=cv2.INTER_AREA)
    z=cv2.resize((.34+.42*Z).astype(np.float32),(W,H),interpolation=cv2.INTER_AREA)
    np.dstack([(c[:,:,::-1]*255).astype(np.uint8),(z*255).astype(np.uint8)])[::-1].tofile(f'web/v6seg/tierra/{j:03d}.bin')
    return (c*255).astype(np.uint8)

if __name__=='__main__':
    os.makedirs('web/v6seg/tierra',exist_ok=True)
    cv2.setNumThreads(1)
    import sys
    L=[0,66,132,198,265,331] if 'prueba' in sys.argv else range(NF)
    with TP(4) as ex:
        O=list(ex.map(haz,L))
    cv2.imwrite('recorrido/tierra-nasa/hoja.jpg',np.vstack([np.hstack([O[i] for i in np.linspace(0,len(O)-1,6).astype(int)][a:a+3]) for a in (0,3)]))
