# Un punto por persona viva. Reparte 8,335,111,500 personas (ONU, 1-ene-2027) en su zona real (Kontur, CC BY) y las cuenta una por una en la tarjeta.
import numpy as np,torch,time
N=8335111500
G=np.load('recorrido/gente/gente.npy')
p=G[:,2]*N/G[:,2].sum()
n=np.floor(p).astype(np.int64)
r=N-n.sum()
n[np.argsort(-(p-n))[:r]]+=1
assert n.sum()==N
W,H=3600,1800
d='cuda'
lo=torch.tensor(G[:,0],device=d,dtype=torch.float32)
la=torch.tensor(G[:,1],device=d,dtype=torch.float32)
fin=torch.tensor(np.cumsum(n),device=d)
C=torch.zeros(W*H,dtype=torch.int64,device=d)
t=time.time()
P=60_000_000
torch.manual_seed(2027)
for a in range(0,N,P):
    k=torch.arange(a,min(a+P,N),device=d)
    z=torch.searchsorted(fin,k,right=True)
    del k  # a que zona pertenece cada persona
    q=torch.sqrt(torch.rand(len(z),device=d))*.215
    an=torch.rand(len(z),device=d)*6.2831853
    y=la[z]+q*torch.sin(an)
    x=lo[z]+q*torch.cos(an)/torch.cos(la[z]*.0174533).clamp(min=.05)
    i=((x+180)*10).floor().long()%W
    j=((y+90)*10).floor().long().clamp(0,H-1)
    C+=torch.bincount(j*W+i,minlength=W*H)
print('puntos dibujados',int(C.sum()),'segundos',round(time.time()-t,1))
assert int(C.sum())==N
c=C.cpu().numpy().reshape(H,W)
j,i=np.nonzero(c)
v=c[j,i]
print('lugares',len(v),'maximo en un lugar',v.max())
o=np.zeros(len(v),dtype=[('x','<u2'),('y','<u2'),('n','<u4')])
o['x']=i
o['y']=j
o['n']=v
o=o[np.random.default_rng(1).permutation(len(o))]
assert o['n'].astype(np.int64).sum()==N
o.tofile('web/gente.bin')
print(o.nbytes)
