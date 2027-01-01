import cv2,sys,numpy as np
S=sys.argv[1]
for n in sys.argv[2:]:
    I=cv2.imread(f'C:/PROYECTO/motor/fuentes/signos-1825/{n}.jpg')
    I=cv2.imread(f'C:/PROYECTO/motor/fuentes/signos-1825/{n}.png') if I is None else I
    k=1000/max(I.shape[:2])
    J=cv2.resize(I,None,fx=k*1.35,fy=k*1.35,interpolation=cv2.INTER_AREA)
    for g in range(0,1000,50):
        p=int(g*1.35)
        c=(0,0,255) if g%100==0 else (255,160,60)
        if p<J.shape[1]:
            J[:,p]=J[:,p]*.5+np.array(c)*.5
            (g%100==0) and cv2.putText(J,str(g),(p+2,12),0,.42,(0,0,200),1,cv2.LINE_AA)
        if p<J.shape[0]:
            J[p]=J[p]*.5+np.array(c)*.5
            (g%100==0) and cv2.putText(J,str(g),(2,p+12),0,.42,(0,0,200),1,cv2.LINE_AA)
    cv2.imwrite(f'{S}/r-{n}.jpg',J,[1,88])
    print(n,J.shape)
