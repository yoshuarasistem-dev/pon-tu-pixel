# Balanza clasica de frente, dibujada con el estilo de los grabados de 1825 (tinta y color sobre papel). Sale a fuentes/signos-1825/libra-frente.png
import cv2,numpy as np,math
k=2
W,H=1350*k,945*k
I=np.full((H,W,3),(238,240,236),np.uint8)
oro,oro2,bro,osc=(70,190,226),(120,222,246),(40,120,176),(28,34,44)
P=lambda L:(np.array(L)*k).round().astype(np.int32)

def pol(L,c,g=3):
    cv2.fillPoly(I,[P(L)],c,cv2.LINE_AA)
    cv2.polylines(I,[P(L)],True,osc,g*k//2+1,cv2.LINE_AA)

def lin(L,g=1.2):
    cv2.polylines(I,[P(L)],False,osc,max(1,round(g*k)),cv2.LINE_AA)

def eli(x,y,a,b,c,g=3,t=(0,360)):
    if c is not None:
        cv2.ellipse(I,(int(x*k),int(y*k)),(int(a*k),int(b*k)),0,*t,c,-1,cv2.LINE_AA)
    cv2.ellipse(I,(int(x*k),int(y*k)),(int(a*k),int(b*k)),0,*t,osc,max(1,g*k//2),cv2.LINE_AA)

X=675
# base de escalones y columna torneada
for y,a,h in((842,190,26),(816,150,24),(790,104,26)):
    pol([(X-a,y+h),(X-a,y+4),(X-a+8,y),(X+a-8,y),(X+a,y+4),(X+a,y+h)],oro)
    [lin([(X+a*.25+q*9,y+5),(X+a*.25+q*9,y+h-3)]) for q in range(int(a*.75/9))]
pf=[(790,60),(770,40),(748,26),(720,34),(690,46),(660,38),(636,20),(610,16),(520,13),(430,12),(360,14),(340,26),(326,30),(312,18),(296,14),(262,14),(244,22),(228,26)]

def pr(y):
    return float(np.interp(y,[a for a,_ in pf][::-1],[b for _,b in pf][::-1]))

ys=np.arange(228,791,2)
pol([(X-pr(y),y) for y in ys]+[(X+pr(y),y) for y in ys[::-1]],oro)
for q in(.45,.62,.78,.90):
    lin([(X+pr(y)*q,y) for y in ys],1)
for y in(262,296,326,340,610,636,690,748,770):
    lin([(X-pr(y)+pr(y)*t,y+5*math.sin(t*math.pi/2)) for t in np.linspace(0,2,30)],1.4)
for q in range(26):
    y=372+q*9
    lin([(X-pr(y)*.9,y+7),(X+pr(y)*.9,y)],.9)
# brazo con volutas
u=np.linspace(-1,1,121)
ar=lambda t:250-44*math.cos(t*math.pi*.5)**1.0+26*abs(t)**3
gr=lambda t:15-7*abs(t)
bx=430
pol([(X+t*bx,ar(t)-gr(t)) for t in u]+[(X+t*bx,ar(t)+gr(t)) for t in u[::-1]],oro)
for q in(.2,.5,.75):
    lin([(X+t*bx,ar(t)+gr(t)*q) for t in u],1)
for s in(-1,1):
    for q in range(17):
        t=s*(.10+.05*q)
        lin([(X+t*bx,ar(t)-gr(t)*.7),(X+(t+.018*s)*bx,ar(t)+gr(t)*.1)],1)
    ex,ey=X+s*bx,ar(1)-6
    eli(ex,ey,27,27,oro)
    v=np.linspace(0,4.4*math.pi,90)
    lin([(ex+s*(-1)*(24-1.55*a)*math.cos(a),ey-(24-1.55*a)*math.sin(a)) for a in v],1.6)
    eli(ex,ey+34,8,9,None,3)
    # cadenas de eslabones y plato con sombreado
    pl=640
    top=(ex,ey+44)
    for dx in(-138,0,138):
        L=math.hypot(dx,pl-top[1])
        n=int(L/15)
        an=math.degrees(math.atan2(pl-top[1],dx))
        for q in range(n):
            t=(q+.5)/n
            c=(int((top[0]+dx*t)*k),int((top[1]+(pl-top[1])*t)*k))
            cv2.ellipse(I,c,(int(9.2*k),int((4.6 if q%2 else 2.4)*k)),an,0,360,oro2,-1,cv2.LINE_AA)
            cv2.ellipse(I,c,(int(9.2*k),int((4.6 if q%2 else 2.4)*k)),an,0,360,osc,max(1,k),cv2.LINE_AA)
    t=np.linspace(0,math.pi,60)
    pol([(ex-150*math.cos(a),pl+92*math.sin(a)) for a in t],oro)
    for r in np.linspace(.30,.96,13):
        lin([(ex-150*r*math.cos(a),pl+92*(1-(1-math.sin(a))*(.55+.45*r))*(.35+.65*r) if False else pl+92*r*math.sin(a)) for a in np.linspace(math.pi*(.40+.12*(1-r)),math.pi*.985,40)],.9)
    for q in np.linspace(.60,.96,12):
        lin([(ex-150*r*math.cos(math.pi*q),pl+92*r*math.sin(math.pi*q)) for r in np.linspace(.50,.97,12)],.8)
    eli(ex,pl,154,22,oro2)
    eli(ex,pl+1,140,15,bro,2)
    for q in range(30):
        a=math.pi*2*q/30
        lin([(ex+154*math.cos(a),pl+22*math.sin(a)),(ex+141*math.cos(a),pl+1+15*math.sin(a))],1)
    eli(ex,pl+98,10,10,oro)
# remate: sol con anillo
for q in range(16):
    a=2*math.pi*q/16
    pol([(X+30*math.cos(a-.10),160+30*math.sin(a-.10)),(X+(56 if q%2 else 44)*math.cos(a),160+(56 if q%2 else 44)*math.sin(a)),(X+30*math.cos(a+.10),160+30*math.sin(a+.10))],oro2,2)
eli(X,160,31,31,oro)
eli(X,160,22,22,oro2,2)
eli(X,216,16,14,oro)
[lin([(X+r*math.cos(a),160+r*math.sin(a)) for a in np.linspace(-.4,1.7,20)],1) for r in(12,15,18,26)]
cv2.imwrite('C:/PROYECTO/motor/fuentes/signos-1825/libra-frente.png',I)
