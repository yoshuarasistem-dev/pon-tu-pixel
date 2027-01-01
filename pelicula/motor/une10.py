# Junta LA HISTORIA 10: musica + sonido real de su caminata (ratos ya revisados, sin voces) + las cuatro partes filmadas. python une10.py sonido | video
import sys,subprocess,os
sys.path.insert(0,'C:/PROYECTO/motor')
import numpy as np
F=44100
P='C:/PROYECTO/motor/partes/v10/'
M='C:/PROYECTO/motor/v10/musica/historia10.wav'
SAL='C:/PROYECTO/salida/LA-HISTORIA-10.mp4'
D=809
# segundo de la pelicula, dura, segundo de la caminata
R=[(152,10,56),(161.5,10,326),(170.5,10,712),(246.5,8,289),(252.5,10,702),(261.5,9,100),(270.5,10,427),(279.5,21,483),(306.5,11,250),(366.5,10,417),(375.5,10,292),(384.5,10,805),(426.5,11,684),(436.5,12,66),(666.5,7,56)]
if sys.argv[1]=='sonido':
    from suma9 import real
    from concurrent.futures import ThreadPoolExecutor as TP
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',M,'-f','f32le','-ac','2','-ar',str(F),'-'],capture_output=True).stdout,np.float32).reshape(-1,2).T.copy()
    with TP(3) as e:
        Q=list(e.map(lambda r:real(r[2],r[1]).astype(np.float32),R))
    for (t,d,_),q in zip(R,Q):
        i=int(t*F)
        x[:,i:i+q.shape[1]]+=q[:,:x.shape[1]-i]*.75
    pk=np.abs(x).max()
    y=np.where(np.abs(x)>.7,np.sign(x)*(.7+.24*np.tanh((np.abs(x)-.7)/.24)),x)
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(F),'-ac','2','-i','-','-c:a','pcm_s16le',P+'sonido.wav'],input=y.astype(np.float32).T.tobytes(),check=True)
    print('dura',x.shape[1]/F,'pico antes %.2f'%pk)
    print(' '.join('%d:%.0f'%(a,20*np.log10(np.sqrt((y[:,a*F:(a+15)*F]**2).mean())+1e-9)) for a in range(0,D-14,20)))
else:
    open(P+'lista.txt','w').write(''.join(f"file '{P}{k}'\n" for k in ('a/parte.mp4','b_ok.mp4','c_ok.mp4','c2/parte.mp4','d/parte.mp4')))
    r=subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',P+'lista.txt','-i',P+'sonido.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-t',str(D),'-movflags','+faststart',SAL])
    print('junta',r.returncode,os.path.getsize(SAL)/1e6,'MB')
