# Lee el mapa de Kontur (CC BY): centro y personas de cada hexagono de 22 km -> recorrido/gente/gente.npy [lon,lat,personas]
import sqlite3,struct,numpy as np
c=sqlite3.connect('file:recorrido/gente/kontur_population_20261201_r4.gpkg?mode=ro',uri=True)
t=c.execute("select table_name,srs_id from gpkg_contents").fetchall()
print(t)
n=t[0][0]
co=[x[1:3] for x in c.execute(f'pragma table_info("{n}")')]
print(co)
ge=c.execute("select column_name from gpkg_geometry_columns").fetchone()[0]
O=[]
for g,p in c.execute(f'select "{ge}",population from "{n}"'):
    fl=g[3]
    e=[0,32,48,48,64][(fl>>1)&7]
    b=g[8+e:]
    o='<' if b[0]==1 else '>'
    ty=struct.unpack(o+'I',b[1:5])[0]
    k=9
    if ty%1000==6:
        k=9+9
    m=struct.unpack(o+'I',b[k-0:k+4])[0] if ty%1000==3 and False else None
    if ty%1000==3:
        nr=struct.unpack(o+'I',b[5:9])[0]
        np_=struct.unpack(o+'I',b[9:13])[0]
        a=np.frombuffer(b[13:13+16*np_],o+'f8').reshape(-1,2)
    else:
        np_=struct.unpack(o+'I',b[18+0:22])[0]
        a=np.frombuffer(b[22:22+16*np_],o+'f8').reshape(-1,2)
    a=a[:-1]
    x,y=a.mean(0)
    O.append((x,y,p))
O=np.array(O)
print(len(O),O[:3],O.min(0),O.max(0))
if np.abs(O[:,0]).max()>400:
    R=6378137.
    O[:,0]=np.degrees(O[:,0]/R)
    O[:,1]=np.degrees(2*np.arctan(np.exp(O[:,1]/R))-np.pi/2)
print('suma',O[:,2].sum())
np.save('recorrido/gente/gente.npy',O)
for no,lo,la in (('Guadalajara',-103.35,20.67),('CDMX',-99.13,19.43),('Tokio',139.7,35.68),('Delhi',77.2,28.6),('Pacifico',-140,0)):
    d=np.hypot((O[:,0]-lo)*np.cos(np.radians(la)),O[:,1]-la)<.6
    print(no,int(O[d,2].sum()))
