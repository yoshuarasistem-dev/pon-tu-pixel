# El cierre en bucle: el ultimo cuadro (2027) se vuelve la cara de un bloque con los 12 meses; el hilo dorado los cruza; al volver, la cara es el ojo del inicio. python bloque10.py saca | prueba | filma
import sys,os,subprocess
S='C:/PROYECTO/motor/v10/bloque'
os.makedirs(S+'/blo',exist_ok=True)
O='C:/PROYECTO/motor/partes/v10/'
modo=sys.argv[1]
PA=[('a',0,262),('b',262,524),('c',524,678),('c2',678,784)]

def cuadro_de(t,f,w,h):
    k,a,_=next(p for p in PA if t<p[2] or p[0]=='c2')
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{max(0,t-a):.3f}','-i',O+(k if k in('a','c2') else k+'_ok')+('/parte.mp4' if k in('a','c2') else '.mp4'),'-frames:v','1','-vf',f'scale={w}:{h}:flags=area',f],check=True)

if modo=='saca':
    # una sola pasada por parte: brincar en el video obligaba a abrirlo desde el principio cada vez
    import glob,shutil
    from concurrent.futures import ThreadPoolExecutor as TP
    L=[(60*m+1.2+i*(58/18),f'{S}/blo/{m:02d}-{i:02d}.png',(320,180)) for m in range(12) for i in range(18)]+[(0,S+'/ojo-g.png',(1280,720)),(783.92,S+'/fin-g.png',(1280,720))]
    def parte(p):
        k,a,b=p
        f=O+(k+'/parte.mp4' if k in('a','c2') else k+'_ok.mp4')
        M=sorted((round((t-a)*24),s,w) for t,s,w in L if a<=t<b)
        d=S+'/tmp-'+k
        os.makedirs(d,exist_ok=True)
        for w in((320,180),(1280,720)):
            Q=[m for m in M if m[2]==w]
            if not Q:
                continue
            subprocess.run(['ffmpeg','-v','error','-y','-threads','3','-i',f,'-vf',"select='"+'+'.join(f'eq(n,{q[0]})' for q in Q)+f"',scale={w[0]}:{w[1]}:flags=area",'-fps_mode','passthrough',d+f'/{w[0]}-%04d.png'],check=True)
            R=sorted(glob.glob(d+f'/{w[0]}-*.png'))
            assert len(R)==len(Q),(k,len(R),len(Q))
            [shutil.move(r,q[1]) for r,q in zip(R,Q)]
        return len(M)
    with TP(4) as e:
        print(sum(e.map(parte,PA)),'cuadros sacados')
    import cv2
    for x,y in(('ojo-g','blo-ojo'),('fin-g','blo-fin')):
        cv2.imwrite(f'{S}/{y}.png',cv2.resize(cv2.imread(f'{S}/{x}.png'),(960,540),interpolation=3))
    sys.exit()
sys.argv=['bloque.py',S]+(['chico'] if modo=='prueba' else [])
sys.path.insert(0,'C:/PROYECTO/motor/diez')
import bloque as b,numpy as np,cv2,torch
le=lambda n:b.T(cv2.imread(S+'/'+n)[:,:,::-1].copy()).reshape(-1,3)/255
OJ,FI=le('blo-ojo.png'),le('blo-fin.png')
G=lambda n:cv2.resize(cv2.imread(S+'/'+n),(b.W,b.H),interpolation=3).astype(np.float32)/255
og,fg=G('ojo-g.png'),G('fin-g.png')
s5=b.s5

def camino(t):
    # 25 s
    g=s5(1.0,7,t)-s5(17.5,23.6,t)
    ab=s5(3.5,9,t)-s5(16.5,21.5,t)
    return dict(yaw=(.80+.26*s5(6,19,t))*g,pit=(.30-.14*s5(6,19,t))*g,dis=2.03*(1-g)+(8.3-1.0*s5(8,17,t))*g,cx=0,cy=-.02*g,cz=(b.Z0+b.AB*ab*5.5)*(1-g)+.62*g,ab=ab,ojo_a=1.,hil=s5(6.0,15.5,t),hg=1-s5(17.5,20,t))

def cua(t):
    k=s5(8.5,13.5,t)
    b.OC=FI*(1-k)+OJ*k
    I=b.cuadro(**camino(t))
    a=1-s5(.1,1.9,t)
    I=I*(1-a)+fg*a
    a=s5(22.9,24.75,t)
    return I*(1-a)+og*a

if modo=='prueba':
    F=[cua(t) for t in(0,1.6,4,7.5,11,15,18.5,21,23,24,24.96)]+[og]
    cv2.imwrite(S+'/prueba.jpg',np.vstack([np.hstack(F[i:i+3]) for i in range(0,12,3)])*255)
else:
    os.makedirs(O+'d',exist_ok=True)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-r','24','-i','-','-an','-c:v','h264_nvenc','-preset','p5','-tune','hq','-rc','constqp','-qp','15','-bf','0','-g','2000','-pix_fmt','yuv420p',O+'d/parte.mp4'],stdin=subprocess.PIPE)
    for i in range(600):
        p.stdin.write((cua(i/24).clip(0,1)*255).astype(np.uint8).tobytes())
        if i%12==11:
            open(O+'d/hechos.txt','w').write(str(i+1))
    p.stdin.close()
    p.wait()
    print('bloque listo',p.returncode)
