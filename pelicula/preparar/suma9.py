# Sonido de la historia 9: entrada 2026 + historia 8 (8.0 a 414.0 s) + cierre 2027 + el sonido real de su caminata, bajito.
import numpy as np,subprocess,wave,sys
sys.path.insert(0,'C:/PROYECTO/motor')
import anio_wav as M
F=44100
A='C:/PROYECTO/camara/caminata-1.mp4'
S='C:/PROYECTO/motor/partes/v9/'
INI,H0,H1,FIN=11,8.0,414.0,64
D=INI+H1-H0+FIN
n=int(D*F)
# segundo de la historia 8, dura, segundo de la caminata
R=[(79,10,56),(88,10,326),(97,10,712),(106,10,702),(115,9,100),(124,12,250),(135,10,427),(144,21,483),(164,10,417),(173,10,289),(182,10,805),(218,10,684),(227,10,66)]
C9=[(27.6,3.0,252),(30.0,3.0,430)]  # en el cierre: perritos y calandria dentro del numero

def real(s,d):
    r=subprocess.run(['ffmpeg','-v','error','-ss',str(s),'-t',str(d),'-i',A,'-vn','-af',f'aresample=44100,aformat=channel_layouts=stereo,highpass=f=170,lowpass=f=7500,afftdn=nr=8,dynaudnorm=f=400:g=9:p=0.5:m=8,volume=0.38,afade=t=in:d=1.6,afade=t=out:st={d-1.6}:d=1.6','-f','f32le','-ac','2','-ar','44100','-'],capture_output=True).stdout
    return np.frombuffer(r,np.float32).reshape(-1,2).T.astype(float)

if __name__=='__main__':
    o=np.zeros((2,n+8*F))
    def pon(x,t):
        i=int(round(t*F))
        o[:,i:i+x.shape[1]]+=x[:,:o.shape[1]-i]
    w=wave.open('C:/PROYECTO/motor/partes/v8/sonido.wav')
    h=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).T/32768.
    h=h[:,int(H0*F):int((H1+1.4)*F)].copy()
    x=np.arange(h.shape[1])/F
    h*=np.clip(x/.25,0,1)*np.clip((x[-1]-x)/1.2,0,1)
    pon(h,INI)
    e=M.entrada()
    c=M.cierre()
    pon(e,0)
    pon(c*.80,INI+H1-H0)
    for t,d,s in R:
        pon(real(s,d),INI+t-H0)
    for t,d,s in C9:
        pon(real(s,d)*1.1,INI+H1-H0+t)
    o=o[:,:n]
    p=np.abs(o).max()
    y=np.where(np.abs(o)>.6,np.sign(o)*(.6+.32*np.tanh((np.abs(o)-.6)/.32)),o)
    f=wave.open(S+'sonido.wav','wb')
    f.setnchannels(2)
    f.setsampwidth(2)
    f.setframerate(F)
    f.writeframes((y.T*32000).astype('<i2').tobytes())
    f.close()
    print('dura',D,'pico antes %.2f'%p)
    for a in list(range(0,12,4))+[15,60,120,200,300,380]+list(range(417,481,4)):
        q=y[:,a*F:(a+4)*F]
        print(a,'%.1f dB'%(20*np.log10(np.sqrt((q**2).mean())+1e-9)),end=' | ')
