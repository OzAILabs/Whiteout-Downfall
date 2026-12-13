import sys,cv2,numpy as np
from render import Renderer
W=480;H=206
if __name__=='__main__':
    t1,t2,step=map(float,sys.argv[1:4])
    r=Renderer(W,H,2048);frames=[]
    for t in np.arange(t1,t2-1.e-4,step):
        a=r.get_array(t,2).copy()
        cv2.putText(a,'%.2f'%t,(6,H-10),0,.57,(25,20,20),3,cv2.LINE_AA)
        cv2.putText(a,'%.2f'%t,(6,H-10),0,.57,(255,255,255),1,cv2.LINE_AA)
        frames.append(a)
    while len(frames)%3:frames.append(a)
    cv2.imwrite("look/check.jpg",np.vstack([np.hstack(frames[i:i+3]) for i in range(0,len(frames),3)]))
