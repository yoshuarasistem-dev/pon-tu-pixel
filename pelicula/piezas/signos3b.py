# De grabado a estrellas: recorta la figura, quita letras, y la vuelve puntos de luz con volumen
from nubes import *
import cv2,json,os
from signos2 import PA
F0='C:/PROYECTO/motor/fuentes/signos-1825/'

def recorta(n,g,K=1.5):
    n=n.replace('-grabado','')
    I=cv2.imread(F0+g.get('arch',n+'.jpg'))
    I=cv2.imread(F0+n+'.png') if I is None else I
    k=1350*K/max(I.shape[:2])
    I=cv2.resize(I,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)
    H,W=I.shape[:2]
    P=np.zeros((H,W),np.uint8)
    cv2.fillPoly(P,[(np.array(g['poly'])*K).astype(np.int32)],1)
    [cv2.fillPoly(P,[(np.array(a)*K).astype(np.int32)],0) for a in g.get('no',[])]
    # quitar letras y dibujitos de estrella: solo la tinta oscura dentro de cajas chicas
    gr=cv2.cvtColor(I,cv2.COLOR_BGR2GRAY)
    fo=cv2.medianBlur(gr,31)
    tin=((fo.astype(int)-gr)>16).astype(np.uint8)
    B=np.zeros_like(P)
    for x,y in ([] if g.get('tinta') else g['est']+g['ch']):
        cv2.circle(B,(int(x*K),int(y*K)),int(16*K),1,-1)
    for a,b,c,d in g['txt']:
        cv2.rectangle(B,(int(a*K)-2,int(b*K)-2),(int(c*K)+2,int(d*K)+2),1,-1)
    X=cv2.dilate(tin&B,np.ones((3,3),np.uint8))
    for a,b,c,d in g.get('tapa',[]):
        cv2.ellipse(X,(int((a+c)/2*K),int((b+d)/2*K)),(int((c-a)/2*K),int((d-b)/2*K)),0,0,360,1,-1)
    J=cv2.inpaint(I,X*255,4,cv2.INPAINT_TELEA)
    # fondo = papel conectado con la orilla del contorno
    L=cv2.cvtColor(J,cv2.COLOR_BGR2LAB).astype(np.float32)
    fuera=((P==0)|(g.get('tinta',0)==1))&(gr>190)
    m=max(int((40 if not g.get('tinta') else 10)*K),1)
    fuera[:m]=0
    fuera[-m:]=0
    fuera[:,:m]=0
    fuera[:,-m:]=0
    pa=np.median(L[fuera],0)
    d=np.sqrt((((L-pa)*np.array([.8,1.6,1.6]))**2).sum(2))
    g2=cv2.cvtColor(J,cv2.COLOR_BGR2GRAY)
    tin=((cv2.blur(g2,(41,41)).astype(int)-g2)>g.get('t',22)).astype(np.uint8)
    tin=cv2.morphologyEx(tin,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    lib=(((d<g.get('d',13))&(tin==0))|(P==0)).astype(np.uint8)
    lib=cv2.erode(lib,np.ones((3,3),np.uint8))
    q=np.zeros((H+2,W+2),np.uint8)
    q[1:-1,1:-1]=1-np.maximum(lib,(P==0))
    fl=np.zeros((H,W),np.uint8)
    im=np.zeros((H,W),np.uint8)
    for s in [(2,2)]+[(int(x*K),int(y*K)) for x,y in g['hue']]:
        if q[s[1]+1,s[0]+1]==0:
            cv2.floodFill(im,q,s,1)
    fl=cv2.dilate(im,np.ones((3,3),np.uint8))
    M=((P>0)&(fl==0)).astype(np.uint8)
    [cv2.fillPoly(M,[(np.array(a)*K).astype(np.int32)],1) for a in g.get('si',[])]
    M=cv2.morphologyEx(M,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    c,lb,st,_=cv2.connectedComponentsWithStats(M,connectivity=8)
    A=st[1:,4]
    M=np.isin(lb,[i+1 for i in range(len(A)) if A[i]>max(.02*A.max(),700*K*K)]).astype(np.uint8)
    M=cv2.morphologyEx(M,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    return J,M,pa

def figura(n,g,N=175000,NC=17000,K=1.5):
    J,M,pa=recorta(n,g,K)
    H,W=M.shape
    D2=J.astype(np.float32)/255
    gr=cv2.cvtColor(D2,cv2.COLOR_BGR2GRAY)
    luz=cv2.GaussianBlur(gr,(0,0),7*K)
    ink=np.clip((cv2.GaussianBlur(gr,(0,0),5*K)-gr)*4.2,0,1)
    ink=np.maximum(ink,np.clip((.42-gr)*2.6,0,1)*.6)
    bor=M-cv2.erode(M,np.ones((3,3),np.uint8),iterations=int(2*K))
    bor=cv2.GaussianBlur(bor.astype(np.float32),(0,0),1.1*K)
    dt=cv2.distanceTransform(M,cv2.DIST_L2,5)
    dm=np.percentile(dt[M>0],97)
    z=np.sqrt(1-(1-np.clip(dt/dm,0,1))**2)
    z=cv2.GaussianBlur(z.astype(np.float32),(0,0),9*K)*(.62*dm)+ (luz-.6)*14*K
    ys,xs=np.nonzero(M)
    cx,cy=(np.percentile(xs,.2)+np.percentile(xs,99.8))/2,(np.percentile(ys,.2)+np.percentile(ys,99.8))/2
    esc=max((np.percentile(xs,99.8)-np.percentile(xs,.2))/2.5,(np.percentile(ys,99.8)-np.percentile(ys,.2))/1.86)
    T2=lambda x,y,zz=0:((x-cx)/esc,(cy-y)/esc,zz/esc)
    i_,b_,l_=ink[ys,xs],bor[ys,xs],luz[ys,xs]
    w=T(.085+.95*i_**1.15+.55*b_+.16*np.clip(l_-.45,0,1))
    j=torch.multinomial(w,N,replacement=True,generator=G)
    X=T(xs)[j]+uni(N)
    Y=T(ys)[j]+uni(N)
    Z=T(z[ys,xs])[j]+nor(N)*1.4*K
    P=torch.stack([(X-cx)/esc,(cy-Y)/esc,Z/esc],1)
    Z=None
    ii,bb,ll=T(i_)[j],T(b_)[j],T(l_)[j]
    PA.setdefault(n,PA.get(n.split('-')[0]))
    c1,c2,c3=[T(x) for x in PA[n]]
    o=T(D2[ys,xs][:,::-1].copy())[j]
    o=o/T(cv2.cvtColor(pa.reshape(1,1,3).astype(np.float32)*np.array([100/255,1,1],np.float32)-np.array([0,128,128],np.float32),cv2.COLOR_LAB2RGB).reshape(3))
    g_=o.mean(1,keepdim=True)
    o=(g_+(o-g_)*1.9).clamp(0,1.3)
    f=fbm(P*1.7+4,3)[:,None]
    tin=mix(mix(c1,c2,sm(.35,.75,f[:,0])[:,None]),mix(c3,c1,.45),sm(.62,.30,f[:,0])[:,None]*.55)
    br=(.19+.95*ii+.42*bb+.26*(ll-.35).clamp(0,1))
    col=mix(o*o,tin,(.42+.45*ii)[:,None])
    r=uni(N,1)
    col=torch.where(r<.08,mix(col,T([.80,.90,1.]),.7),torch.where(r>.95,mix(col,T([1.,.84,.5]),.7),col))
    u=uni(N)
    gor=u>.985
    br=br*(.45+1.1*uni(N)**2)*torch.where(gor,2.6,1.)
    C=col*br[:,None]*1.35*float(np.clip((M.sum()/(esc*esc))/1.05,.25,1.))**.55
    S=(.17+.12*br.clamp(0,1.3)+.07*uni(N))*torch.where(gor,2.2,1.)
    # nebulosa de su color alrededor
    nn=int(N*.20)
    j=torch.randint(len(ys),(nn*4,),device=D,generator=G)
    h=torch.stack([(T(xs)[j]-cx)/esc,(cy-T(ys)[j])/esc,T(z[ys,xs])[j]/esc*.5],1)+nor(nn*4,3)*(.03+.26*uni(nn*4,1)**2)
    k=uni(len(h))<sm(.44,.66,fbm(h*2.2+3,4))
    h=h[k][:nn]
    PP=torch.cat([P,h])
    CC=torch.cat([C,mix(c3,c1,uni(len(h),1)*.8)*(.10+.17*uni(len(h),1)**2)])
    TT=torch.cat([S,.30+.3*uni(len(h))])
    def estr(x,y,s,m):
        zz=float(z[int(np.clip(y*K,0,H-1)),int(np.clip(x*K,0,W-1))])/esc if M[int(np.clip(y*K,0,H-1)),int(np.clip(x*K,0,W-1))] else 0
        o=T([(x*K-cx)/esc,(cy-y*K)/esc,zz+.05])
        n1,n2=int(m*.4),int(m*.34)
        n3=m-n1-n2
        a=o+nor(n1,3)*.0075*s
        th=torch.randint(4,(n2,),device=D,generator=G)*math.pi/2
        r=uni(n2)**1.7*.15*s
        b=o+torch.stack([r*th.cos(),r*th.sin(),r*0],1)+nor(n2,3)*.0015
        r3=nor(n3).abs()*.045*s
        t3=uni(n3)*6.283
        e=o+torch.stack([r3*t3.cos(),r3*t3.sin(),r3*0],1)
        return o,torch.cat([a,b,e]),torch.cat([T([2.,1.9,1.6]).expand(n1,3),T([1.7,1.5,1.15])*torch.exp(-r/(.05*s))[:,None],mix(T([1.,.9,.7]),c2,.5)*(.6*torch.exp(-r3/(.045*s)))[:,None]]),torch.cat([torch.full((n1,),.38,device=D),torch.full((n2+n3,),.26,device=D)])
    q=[]
    O=[]
    for k_,(x,y) in enumerate(g['est']):
        o,a,b,c=estr(x,y,1.2 if k_==0 else .92,NC//2//len(g['est']))
        O.append(o)
        q.append((a,b,c))
    for x,y in g['ch']:
        o,a,b,c=estr(x,y,.34,110)
        q.append((a,b,c))
    nl=NC//2
    le=np.array([float((O[a]-O[b]).norm()) for a,b in g['lin']])
    le/=le.sum()
    for (a,b),h in zip(g['lin'],le):
        k=max(30,int(nl*h))
        u=.04+.92*uni(k,1)
        q.append((O[a]*(1-u)+O[b]*u+nor(k,3)*.0020,(mix(T([1.,.95,.80]),c2,.30)*(.60+.5*uni(k,1))).expand(k,3),torch.full((k,),.23,device=D)))
    e,ce,te=[torch.cat(v) for v in zip(*q)]
    if g.get('gira'):
        k=2.5/1.86
        e,PP=[torch.stack([v[:,1],-v[:,0],v[:,2]],1)*k for v in(e,PP)]
        O=[torch.stack([v[1],-v[0],v[2]])*k for v in O]
    if g.get('rot'):
        a=math.radians(g['rot'])
        co,si=math.cos(a),math.sin(a)
        R_=lambda v:torch.stack([v[...,0]*co-v[...,1]*si,v[...,0]*si+v[...,1]*co,v[...,2]],-1)
        e,PP=R_(e),R_(PP)
        q=PP[:N]
        q=q[torch.randint(N,(60000,),device=D,generator=G)]
        lo_,hi_=torch.quantile(q[:,:2],.002,0),torch.quantile(q[:,:2],.998,0)
        k=float(min(2.5/(hi_[0]-lo_[0]),1.86/(hi_[1]-lo_[1])))
        c_=torch.cat([(lo_+hi_)/2,torch.zeros(1,device=D)])
        e,PP=(e-c_)*k,(PP-c_)*k
        O=[(R_(v)-c_)*k for v in O]
    fig=torch.cat([torch.zeros(len(PP),device=D),torch.ones(len(e),device=D)])
    PP=torch.cat([PP,e])
    CC=torch.cat([CC,ce])
    TT=torch.cat([TT,te])
    guarda('g-'+n,PP,T([0,0,1.]).expand(len(PP),3),CC,(TT/1.2).clamp(0,.49)+.5*fig)
    p='C:/PROYECTO/motor/web/nube/grabados.json'
    o=json.load(open(p)) if os.path.exists(p) else {}
    o[n]=dict(p=[[round(float(v),4) for v in x] for x in O],l=g['lin'],a=0,c=[list(PA[n][0]),list(PA[n][1]),list(PA[n][2])])
    json.dump(o,open(p,'w'))
    return PP,CC,TT
