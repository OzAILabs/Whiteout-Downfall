from bricks import *
import cv2
from functools import lru_cache
import time
SUN=norm(V(-.79,.44,.422))
END=73.
LEAD=8.
def mountains():
    r=np.random.default_rng(103); count=851
    a=np.linspace(-550,550,count,dtype=np.float32)
    x,y=np.meshgrid(a,a); v=np.hypot(x,y)
    def interp(k):return cv2.resize(r.uniform(-1,1,(k,k)).astype('f'),(count,count),interpolation=cv2.INTER_CUBIC)
    def ridge(k):return 1.-abs(interp(k))
    z=20.*interp(12)+40.*ridge(19)+13*ridge(41)+6*ridge(80)+4*ridge(163)+1.65*ridge(326)+.63*interp(740)
    z=np.maximum(z,9+8*interp(21))
    border=v+31*interp(19)+np.minimum(0.,abs(y)-62.)
    h=z*e(border,129,255)*.79+(.42+ridge(24)*2.97+2.4*interp(51)+.5*interp(111)+4.*ridge(11))*e(v,64,146)
    h*=e(abs(y)+np.maximum(0.,abs(x)-161.)*.72,23,61)
    h+=e(v,26,86)*(.43*interp(64)+.29*interp(111)+.22*interp(181))
    h+=e(v,70,170)*(.11*np.floor(interp(531)*5.))
    h*=e(np.hypot(x-64.,y+64.),17.,32.)
    h-=.137
    slopey,slopex=np.gradient(h,a[1]-a[0])
    vert=np.stack((x,y,h,-slopex,-slopey,np.ones_like(x)),axis=2).astype('f')
    ii=np.arange(count*count,dtype='i4').reshape(count,count)[:-1,:-1].ravel()
    idx=ii[:,None]+np.array([0,1,count,count,1,count+1],dtype='i4')
    return vert,idx
def icefield():
    a=Kit(78)
    r=a.rng
    # drifts of white and light blue plates graduating into the ice plain
    for j in range(-25,26):
        y=j*4
        x=-157+r.randint(-4,5)
        while x<161:
            w=r.choice([4,6,8,8,10,12])
            u=x+w*.5;x+=w
            l=math.hypot(u,y)
            if l>156 or (l>95 and abs(y)>36): continue
            h=r.choice([.0,.0,0.,.0,.035,.038,.047,.072])
            if l>27 and r.random()<.14:h+=.165
            c=tint(ice,r.uniform(.91,1.09))
            a.b((u,y,h-.25),w,4,.5,c,0,glow=-.7)
            if r.random()<(.61 if l<31 else .28):
                w1=r.choice([2,2,4,4,4])
                a.b((u+r.randint(0,w-w1)-(w-w1)*.5,y+r.choice([-1,1]),h-.11),w1,2,.22,c,1,glow=-.7)
    # ice shelves and boulders, in strata
    for j in range(118):
        ang=r.uniform(0,pi*2);dist=r.uniform(40,138)
        p=V(cos(ang),sin(ang),0)*dist
        if abs(p[1])<58 or dist<88 or abs(p[0])<19:continue
        tall=r.randint(1,4) if dist<75 else r.randint(2,6)
        for k in range(tall):
            for g in range(4):
                w=r.choice([4,6,8,10])
                loc=p+V(4*(g%2)-2,5*(g//2)-2.5,k*1.16-.41)
                a.b(loc,w,5,1.19,tint(ice,r.uniform(.86,1.06)),int(k==tall-1 and g==1),top=(0,1 if k%3==1 else 0,1,0),glow=-.7)
    return a.pack()

def buildtimes(w):
    r=np.random.default_rng(93)
    n=len(w.ids)
    k=w.bones;z=w.pos[:,2]
    # Construction uses film seconds. The other story beats use action time.
    at=np.zeros(n);x,y=w.pos[:,:2].T
    def stage(selector,lo,hi,keys):
        ix=np.flatnonzero(selector)
        ix=ix[np.argsort(keys[ix],kind='stable')]
        at[ix]=np.linspace(lo,hi,len(ix))
    phase=w.order
    lead=(phase==1)&(k==1)
    stage(lead,4.26,7.08,np.arange(n))
    at[:7]=[1.49,2.46,3.08,3.54,3.88,4.16,4.56]
    at[7:131]=np.interp(np.arange(7,131),[7,30,31,43,76,108,130],[4.71,5.32,5.36,5.89,6.32,6.68,7.02])
    stage((phase==1)&~lead,6.83,9.35,z*1.73+x*.075+r.random(n)*1.94)
    stage(phase==2,9.18,11.62,z+abs(y)*.32+r.random(n)*1.73)
    stage((phase==2.5)&(k!=2),11.31,13.04,abs(y)+r.random(n)*2)
    stage((phase==2.5)&(k==2),11.52,13.47,np.abs(y+5)*2.8-y*.127+r.random(n)*.12)
    stage(phase==3,13.24,14.79,z+1.47*r.random(n))
    stage(phase==3.5,14.62,15.53,np.abs(y)+.78*r.random(n))
    stage(phase==4,15.36,16.43,z+3.*r.random(n))
    stage(phase==4.5,16.31,18.16,z+1.61*r.random(n)+.51*np.sin(x))
    stage(phase==5,18.57,20.94,z+.11*x+np.abs(y)*.39+1.63*r.random(n))
    stage(phase==6,20.88,21.72,x)
    stage(phase==7,21.55,24.44,x+.31*abs(y)+r.uniform(-.74,.74,n))
    stage(phase==8,24.53,24.78,x+y)
    arrive=at
    span=r.uniform(.59,1.33,n)*np.interp(arrive,[1,5,7,13,17,22,24],[1.5,1,.68,.76,.65,.86,1])
    span[:6]=[1.73,1.34,1.21,1.15,1.12,1.04]
    a=r.uniform(0,6.283,n)
    radius=r.uniform(24,69,n)
    off=np.stack((np.cos(a)*radius,np.sin(a)*radius,r.uniform(-.15,.88,n)*radius),axis=1)
    off[:6]=[[-7,-2.6,5.7],[14,6,5],[-9,-7,3],[0,14,6],[-15,4,7],[14,-4,8]]
    off[1:6]*=.78
    off[6:131]*=.62
    # A radial approach for azimuthal parts and an axial approach for the hinge.
    tune=lead & (np.arange(n)>=7) & (np.hypot(x-8,y+5)>1.32)
    off[tune,:2]=norm(w.pos[tune,:2]-[8,-5])*r.uniform(11,19,(sum(tune),1))
    off[tune,2]=r.uniform(2.,8.,sum(tune))
    close=(phase==2.5)&(k==2)
    off[close]=r.uniform([-4,-16,.21],[5,-7,5],(sum(close),3))
    off[close & (y>-5),1]*=-1
    case=(phase==5)&(abs(y)>3)
    off[case,1]=np.sign(y[case])*r.uniform(15.,34.,sum(case))
    off[case,2]=r.uniform(8.,24.,sum(case))
    span[phase==5]*=.72
    span[close]*=.71
    off[:,2]=np.maximum(off[:,2],-w.pos[:,2]+6.)
    spin=norm(r.normal(size=(n,3)))
    spin[:3]=norm(V((.35,-.46,1),(-.5,.3,.9),(.2,.44,.7)))
    angle=r.uniform(2.3,8.4,n);angle[:4]=[3.55,3.7,5.8,4.8]
    arc=np.stack((off[:,1],-off[:,0],np.abs(off[:,1])*.3+7.),axis=1)*r.uniform(.12,.63,(n,1))
    arc[close]*=.21; angle[close]*=.26
    return arrive,span,off,arc,spin,angle
def rotations(axis,ang):
    ca=np.cos(ang)[:,None,None];sa=np.sin(ang)[:,None,None]
    x,y,z=axis.T;zero=np.zeros_like(x)
    cross=np.stack([zero,-z,y,z,zero,-x,-y,x,zero],axis=1).reshape(-1,3,3)
    return ca*I+(1.-ca)*axis[:,:,None]*axis[:,None,:]+sa*cross
def animate_build(w,t):
    at,span,off,arc,spin,angle=w.anim
    ids=np.where(at-span<=t)[0]
    p=w.pos[ids];r=w.rot[ids];color=w.col[ids]
    sel=at[ids]>t
    frac=(at[ids][sel]-t)/span[ids][sel]
    travel=frac**1.69
    p[sel]+=off[ids][sel]*travel[:,None]+arc[ids][sel]*np.sin(travel[:,None]*pi)
    p[sel,2]+=np.sin(sat(frac*2.7)*pi/2)*1.26
    r[sel]=rotations(spin[ids][sel],angle[ids][sel]*ease(frac))@r[sel]
    color[color[:,3]==-1]=(*crimson,0.)
    return w.ids[ids],p,r,color
def drive(t):
    dt=max(0.,t-18.55)
    return max(0.,dt-.54*(1.-math.exp(-dt/.54)))*1.86
def legpos(t,i):
    # Stay planted during stance, rotate knee forward through the swing.
    dt=max(0.,t-18.55)
    phase=[0,2.4,3.6,1.2][i]
    if dt<=phase:return 0.,0.
    j=math.floor((dt-phase)/4.8)
    u=(dt-phase-4.8*j)/1.50
    a=0. if j==0 else (j*4.8+phase-1.43)*1.86
    x=mix(a,((j+1)*4.8+phase-1.43)*1.86,float(ease(u)))
    return x,2.68*float(sat(sin(pi*min(1.,u))))**1.38
LOCK=49.51
SLAM=53.64
RUPTURE=59.47
def slow(t):
    u=min(.94,max(0.,t-48.36))
    return min(t,48.36)+u-u*u/1.88
def lean(t):
    u=float(sat((t-50.26)/(SLAM-50.26)))
    age=max(0,t-SLAM)
    recoil=abs(sin(age*5.7))*.145*math.exp(-age*3.7)
    return 1.655*(.078*u+.922*u**2.86)-.028*math.sin(pi*u*3)-recoil
def fall_frame(t):
    # Tip around the outside edge of the near feet. The hull takes the last load.
    u=lean(t)
    pivot=V(56.,-9.1,0.)
    R=rz(-.077*e(t,51.35,53.8))@rx(u)
    age=max(t-SLAM,0.)
    skid=1.-math.exp(-age*4.5)
    P=pivot-R@pivot+V(.83*skid,-1.15*skid,.26*abs(sin(age*6))*math.exp(-age*2.5))
    return R,P
@lru_cache(maxsize=64)
def skeleton(t):
    clock=t
    t=slow(clock) if t>48.36 else t
    lock=e(clock,49.21,49.67)
    jam=e(clock,49.5,50.04)-.33*e(clock,50.04,50.53)
    attempt=e(clock,50.07,50.59)-e(clock,50.62,50.91)
    drop=e(clock,50.78,52.99)
    hit=max(clock-SLAM,0.)
    jolt=sin(19.*hit)*math.exp(-4.1*hit)
    strain=sin(37*clock)*e(clock,49.42,49.51)*e(clock,51.2,50.9)
    M=np.tile(I,(14,1,1));P=np.zeros((14,3))
    gait=float(e(t,18.45,19.86))
    wave=(t-18.55)*2*pi/4.8
    foot=.5+.5*cos(4*wave-1.57)
    root=V(drive(t),.31*sin(wave)*gait,-(.26+.21*foot)*gait-.15*float(e(t,17.5,18.2)))
    root+=V(1.63*jam+.19*attempt+2.14*drop+.46*jolt,0.,-.85*jam-.42*attempt-3.89*drop-.071*strain)
    M[0]=rx(.018*sin(wave)*gait+.022*attempt)@ry(.012*cos(2*wave)*gait+.076*jam+.082*drop+.019*strain+.036*jolt)
    P[0]=root+hip*Z-M[0]@(hip*Z)
    for i,(x,y) in enumerate(legs):
        off,lift=legpos(t,i)
        b=i*3+1
        if clock>49.15:
            off+=(-1. if x>0 else 1.)*(1.19*lock+.78*drop)+.068*strain
            lift*=1.-lock
            if i==0:lift+=1.35*attempt
        P[b]=V(off,0,lift)
        # two-link inverse kinematics in the sagittal plane
        ax=x+off;az=ankle+lift
        px=x+root[0];pz=hip+root[2]
        if clock>49.2:px,_,pz=M[0]@V(x,y,hip)+P[0]
        dx=px-ax;dz=pz-az;length=math.hypot(dx,dz)
        a=knee-ankle;c=hip-knee
        cosq=min(1,(a*a+length*length-c*c)/(2*a*length))
        lower=math.atan2(dx,dz)+math.acos(cosq)
        jx=ax+a*sin(lower);jz=az+a*cos(lower)
        upper=math.atan2(px-jx,pz-jz)
        M[b+1]=ry(lower);M[b+2]=ry(upper)
        P[b+1]=V(ax,y,az)-M[b+1]@V(x,y,ankle)
        P[b+2]=V(jx,y,jz)-M[b+2]@V(x,y,knee)
    head=V(16,0,31.3)
    yaw=-.41*e(t,17.38,18.81)+.21*e(t,19,21)+.24*sin(t*1.27)*e(t,20,23)-.37*e(t,27.2,28.78)+.33*e(t,29,31)
    pitch=-.143*e(t,17.31,18.1)+.25*e(t,18.26,20.15)+.063*sin(t*2.67)*gait+.095*e(t,24.58,26.4)
    yaw=mix(yaw,-.53,e(clock,49.29,50.33))
    yaw=mix(yaw,-.215,e(clock,50.83,53.08))+.042*jolt
    pitch=mix(pitch,.47,e(clock,49.38,50.33))-.36*e(clock,50.41,51.02)+.17*drop+.11*jolt
    M[13]=M[0]@rz(yaw)@ry(pitch)
    P[13]=M[0]@head+P[0]-M[13]@head
    if clock>50.26:
        A,B=fall_frame(clock)
        P=P@A.T+B
        M=A@M
    return M,P
def headpt(t,v=(25.8,0,31.72)):
    m,p=skeleton(t);return m[-1]@v+p[-1]
def power(t):
    u=e(t,17.11,17.31)*(1.+3*math.exp(-((t-17.32)/.075)**2))
    for lo,hi in [(49.51,49.64),(53.66,53.97),(54.39,54.71),(56.19,56.29),(58.26,58.55),(59.22,59.38)]:
        if lo<t<hi:u*=.036
    return float(u*(1.-e(t,59.73,59.91)))
def stride(w,t):
    m,p=skeleton(t)
    c=w.col.copy()
    awake=power(t)
    c[c[:,3]==-1]=(*red,awake*10.)
    return w.ids,(m[w.bones]@w.pos[...,None])[...,0]+p[w.bones],m[w.bones]@w.rot,c

def camera(t):
    x=drive(t); iris=.19;roll=0;focus=None
    construction=t<12.94
    t=t+LEAD if construction else (14.5+(t-12.94)*2.3/3.86 if t<16.8 else t)
    if t<4.19:
        u=e(t,0,3.4)
        p=V(8,-6,0)
        eye=p+rz(.87*u-.47)@V(5.,-7.-2*t,2.72+.45*t+.43*t*t)
        d=max(0,(1.49-t)/1.73)**1.69
        aim=p+V(-5.73*d,-.6*d, .75+7.91*d+1.19*sat((1.57-t)*1.8))
        fov=52.-6.*u;iris=1.62
    elif t<7.12:
        u=(t-4.19)/2.93
        eye=V(8,-5,0)+rz(.77-1.58*u)@V(6.,-11.-u*u*6.,9.14-5.3*u)
        aim=V(8,-5.21,1.28+1.34*u)
        fov=55+1*u;iris=.93
    elif t<9.5:
        u=(t-7.12)/2.38
        eye=rz(.91-u*.57)@V(9,-35.-11*u,6.4+2.8*u)
        aim=V(4-4*u,-2.+u,2.9+u)
        fov=59.;iris=.29
    elif t<11.44:
        u=(t-9.5)/1.94
        eye=rz(-.34+.55*u)@V(26,-38.-u*5,4.2+3*u)
        aim=V(1.8,0,4.4+5.77*u)
        fov=56.+2.*u
    elif t<13.53:
        u=(t-11.44)/2.09
        eye=V(8,-5,14.65)+rz(-.47*u)@V(10.6,-11.54-u*1.4,2.57-4.13*u)
        aim=V(8.,-6.5,14.43+.29*u)
        fov=51.-6*u;iris=1.31
        focus=np.linalg.norm(eye-aim)-.68
    elif not construction and t<18.5:
        u=(t-14.5)/4.
        eye=V(20,0,31)+rz(1.04*u-.45)@V(20.-5*u,-19.+4*u,6.-10.*u)
        aim=V(16+6*e(u,0,.61),-1.-2*e(u,.72,.97),31.1+.79*e(u,.72,.92))
        fov=54.-10*e(u,.31,.69)+7*e(u,.72,1.);iris=.88
        focus=np.linalg.norm(eye-aim)-3*e(u,.26,.62)
    elif t<15.50:
        u=(t-13.53)/1.97
        eye=rz(-.17+.52*u)@V(19.,-44.-u*7,6.+8.*u)
        aim=V(1.73,0,10.54+8.95*u)
        fov=62.
    elif t<16.72 and construction:
        u=(t-15.5)/1.22
        eye=rz(-.6+.56*u)@V(9.,-37.,19.+u*12.)
        aim=V(0,0,24.9+2.1*u);fov=59.;iris=.39
    elif t<18.64 and construction:
        u=(t-16.72)/1.92
        eye=V(-14+25*u,-24.72-u*2.03,32.5+4*u)
        aim=V(-6+11*u,-3.4,29.36+3.12*u)
        fov=58.+u*5;iris=.78
    elif t<20.94 and construction:
        u=(t-18.64)/2.3
        eye=rz(-.82+1.37*u)@V(9.,-43.-6.*u,30.+16.*u)
        aim=V(.42,0,28.1+6.55*u);fov=57.;iris=.45
    elif t<21.5:
        u=(t-18.5)/3
        eye=V(x,0,0)+rz(-.51*u)@V(67+4*u,-58.-7*u,6.3-3*u)
        aim=V(x+5,0,20.2);fov=66.-4*u
    else:
        eye=V(x+59,-65.,7.7)
        aim=V(x+5,0,19);fov=54
    return eye,aim,fov,roll,iris,focus
