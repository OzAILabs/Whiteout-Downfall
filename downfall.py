"""Cables, interrupted gait, falling rig, two strafing runs and physical debris."""
from staging import *
from math import pi
TURN=43.5
THROW=(44.07,44.28)
CLASP=(44.64,44.83)
DROP=49.36
BREAKS=[TURN,44.96,45.57,48.51,50.13,55.46,57.51,62.08]
HULL=V(58.3,-37.94,7.59)
SPOT=V(64.,-63.,.36)
def turn_clock(t):
    return -pi*.5+1.718*(t-44.90)
def orbit(t,i):
    theta=turn_clock(t)+i*pi
    p=V(27.*cos(theta),21.9*sin(theta),9.87+2.59*sin(2.*theta+.82+i*pi))
    if t>49.43:
        a=turn_clock(49.43)+i*pi
        v=t-49.43
        p=V(27*cos(a),21.9*sin(a),9.87+2.59*sin(2*a+.82+i*pi))+V(-38.*sin(a),27.*cos(a),11.5)*v
        p+=V(0.,4.*(-1)**i,7)*v**2
    return p+X*drive(slow(t))
def sweep(t,i):
    # Both craft stay on the same side of the camera axis for the pass.
    u=t-59.39-.47*i
    p=HULL+V(22.6*u,-9.7-11.6*i+4.8*sin(1.51*u),12.25+3.*i+1.61*sin(1.78*u))
    p+=V(3.25,-1.29,1.77)*max(u,0.)**2
    p+=V(0,0,5.5)*e(u,-.32,-1.67)
    return p
def ship(t,i):
    path=orbit if t<54 else sweep
    p=path(t,i)
    d=path(t+.002,i)-path(t-.002,i)
    bank=-.54+.22*sin(t*4.77+i*1.3) if t<54 else -.14*(-1)**i+.38*sin(t*3.2+i)+.27*e(t,59.5,61.4)
    return p,axes(d)@rx(bank)
def reel(t,i):
    p,r=ship(t,i)
    return p+r@V(-4.47,0.,1.28)
def mount():
    k=Kit()
    k.b((-5.87,0,2.14),2.,2.1,.62,ink,1)
    for j in (-1,1):
        k.b((-6.34,j*.95,2.29),1.57,.39,1.31,steel)
        k.d((-6.4,j*1.18,2.43),.56,.28,amber,rx(pi/2),hole=.22)
    for j in range(6):k.d((-6.57,(j-2.5)*.284,2.51),.65,.29,dark if j%2 else black,rx(pi/2))
    k.d((-7.02,0,2.14),.42,.54,gun,ry(-pi/2),hole=.25)
    return k.pack()
def anchor():
    k=Kit()
    k.d((.56,0,0),.42,1.55,dark,ry(pi/2))
    k.d((-.25,0,0),.66,.38,ink,ry(pi/2))
    k.d((-.54,0,0),.52,.32,hazard,ry(pi/2),r2=.73)
    k.d((-.97,0,0),.35,.62,gun,ry(pi/2))
    for j in [-1,1]:
        k.b((-.44,j*.54,0),1.07,.29,.66,slate,0,rz(j*.52))
        k.d((-.79,j*.62,0),.15,.65,amber,glow=1.34)
    k.d((-1.21,0,0),.26,.32,amber,ry(pi/2),glow=1.8)
    return k.pack()

LEVELS=np.array([[7.6,12.38,10.4,7.28,12.16,7.51,10.0],[7.42,12.5,9.88,10.17,12.47,7.6,10.21]])
SIDE=np.array([[2,0,3,1,2,0,3],[3,1,2,0,3,1,2]])
def guides(t,i):
    # Sling contacts at varying height follow the actual lower-leg matrices.
    m,p=skeleton(t)
    A,B=fall_frame(t)
    z=LEVELS[i]
    ids=SIDE[i]
    bones=2+ids*3
    v=np.column_stack((np.array(legs)[ids],np.zeros(7)))
    q=((m[bones]@v[...,None])[...,0]+p[bones]-B)@A
    up=m[bones,:,2]@A
    points=q+(z-q[:,2])[:,None]*up/up[:,2:3]
    return points,A,B
def track(t,i):
    points,A,B=guides(t,i)
    ph=-pi*.5+i*pi
    age=t-LOCK
    r=2.43+.21*i+.65*(1.-e(t,48.33,49.53))
    r+=.19*sin(max(0,age)*34)*math.exp(-6*max(0,age))
    z=LEVELS[i]
    # Rounded corners and straight spans over the four shins. Keep the free
    # part of each line tangent to its last guide as the craft continues to bank.
    knots=[points[0]+r*V(cos(ph),sin(ph),0)]
    for j in range(1,7):
        ang=ph+(j-1)*pi*.5
        for k in range(7 if j<6 else 1):
            a=ang+k*pi/12
            knots.append(points[j]+r*V(cos(a),sin(a),0))
    pts=np.array(knots)
    if t>=DROP+.22:
        return pts@A.T+B,None
    shipend=reel(t,i)
    claw=pts[0]
    if t<CLASP[i]:
        f=sat((t-THROW[i])/(CLASP[i]-THROW[i]))
        origin=reel(THROW[i],i)
        q=mix(origin,claw,f)+V(-.42,0,1.64)*sin(f*pi)
        return np.stack((q,shipend)),q
    pa=turn_clock(t)-ph+i*pi-.185
    edge=pts[1:,:2]-pts[:-1,:2]; delta=shipend[:2]-pts[:-1,:2]
    clear=(edge[:,0]*delta[:,1]-edge[:,1]*delta[:,0])<=0
    theta=np.arctan2(-edge[:,0],edge[:,1])-ph
    theta=np.unwrap(theta)
    theta-=math.floor((theta[0]+pi)/math.tau)*math.tau
    ix=np.flatnonzero(clear & (theta>pa-2.74))
    last=int(ix[0]) if len(ix) else len(pts)-1
    if t>DROP:
        f=e(t,DROP,DROP+.22)
        shipend=mix(shipend,pts[-1],f)+Z*1.92*sin(pi*f)
    return np.vstack((pts[:last+1],shipend)),claw
def cable_path(t,i):
    guide,_=track(t,i)
    # Sample every straight run so its sag, traveling wave and release are continuous.
    pts=[]
    for j,(a,b) in enumerate(zip(guide,guide[1:])):
        dist=np.linalg.norm(b-a)
        n=max(1,int(math.ceil(dist/.62)))
        u=np.linspace(0,1,n,endpoint=False)
        g=a+(b-a)*u[:,None]
        if n>1 and t<50.16:
            pull=1.-e(t,48.84,49.56)
            amp=(.84*pull+.67*math.exp(-7.*abs(t-49.57)))*min(dist*.08,1.37)
            g[:,2]+=np.sin(pi*u)*amp*(-.71+.36*np.sin(12*u-17.1*t))
        pts.append(g)
    pts.append(guide[-1:])
    return np.concatenate(pts)
def attach(kit,p,m):
    return kit.ids,p+kit.pos@m.T,m@kit.rot,kit.col
def ring_geometry(batch,points,t,i,rod,band,skip=False):
    a,b=points[:-1],points[1:]
    d=b-a
    length=np.linalg.norm(d,axis=1)
    mask=length>.037
    if not np.any(mask):return
    a,b,d,length=a[mask],b[mask],d[mask],length[mask]
    n=d/length[:,None]
    x=norm(np.cross(n,np.where(np.abs(n[:,2:3])>.9,Y,Z)))
    y=np.cross(n,x)
    # Gunmetal sheathing with metallic ferrules and amber insulators.
    ids=np.full(len(a),rod)
    rot=np.stack((x,y,n*(length[:,None]+.068)),axis=2)
    shade=np.tile((*black,0.),(len(a),1));shade[:,:3]*=1.5 if i==0 else 1.9
    batch.append((ids,(a+b)*.5,rot,shade))
    interval=2.51
    samples=np.arange(.74,sum(length)-.05,interval)
    if len(samples):
        edges=np.r_[0,np.cumsum(length)]
        fix=np.searchsorted(edges,samples)-1
        p=a[fix]+n[fix]*(samples-edges[fix])[:,None]
        c=np.tile((*steel,0.),(len(fix),1))
        c[::2]=(*hazard,.62) if i==0 else (*amber,.44)
        R=np.stack((x[fix],y[fix],n[fix]),axis=2)
        batch.append((np.full(len(p),band),p,R,c))
def spindles():
    return disc(.224,1.,n=12),disc(.263,.39,n=16)
def cable_batch(batch,lights,t,rig):
    for i in [0,1]:
        if t<=THROW[i]:continue
        pts=cable_path(min(t,RUPTURE+.14),i)
        if t>RUPTURE+.14:
            u=t-RUPTURE-.14
            # Broken leads collapse into the snow in segments.
            if u>1.22:return
            phase=np.arange(len(pts))*.37+i
            pts[:,0]+=np.sin(phase)*u*6
            pts[:,1]+=np.cos(phase)*u*4
            pts[:,2]=np.maximum(.41,pts[:,2]+np.sin(phase)*u*4-21*u*u)
        ring_geometry(batch,pts,t,i,*rig.spindles)
        q=pts[0]
        if t<CLASP[i]:
            ori=axes(q-pts[-1])
            lights.append((*q,7.))
        else:
            ori=fall_frame(t)[0]@rz(.5*pi+i*pi)
        batch.append(attach(rig.claw,q,ori))
        for at,pt in ((THROW[i],reel(THROW[i],i)),(CLASP[i],q),(DROP+.21,pts[-1])):
            if 0.<t-at<.22:
                k=math.exp(-20*(t-at))
                rig.storm.puff_at(pt,3.82,(1.,.45,.11),k*7.)
                lights.append((*pt,k*43.))

def scene_extras(r,batch,lights,t):
    if t<52.34 or 55.48<=t<62.11:
        for i,k in enumerate([r.red,r.gold]):
            p,m=ship(t,i);m*=.61
            batch.append(attach(k,p,m))
            batch.append(attach(r.winch,p,m))
            for s in [-1,1]:
                pt=p+m@V(-6.89,6.44*s,-.61)
                r.storm.puff_at(pt,1.42,(.066,.59,1.),1.97)
    cable_batch(batch,lights,t,r)
    r.damage.powder(t,r.storm,batch)
    r.damage.embers(t,r.storm,lights)

def finale_camera(t):
    # Shot changes hold the direction of the orbit and the falling body.
    x=drive(slow(t));roll=0.;iris=.19;focus=None
    if t<44.96:
        u=(t-TURN)/1.46
        ship0,_=ship(t,0)
        hit=guides(t,0)[0][0]+V(0,-2.75,0)
        reel0=reel(t,0)
        aim=mix(reel0,hit,.076+.398*e(t,44.07,44.59))
        eye=ship0+V(-8.-10*u,10.*(1.-u)+7.56,4.39+3.36*u)
        fov=59.+3*u;roll=.085-.156*u
        focus=np.linalg.norm(eye-aim)
    elif t<45.57:
        u=(t-TURN)/(45.57-TURN)
        ship0,_=ship(t,0)
        hit=guides(t,0)[0][0]+V(0,-2.75,0)
        k=.33+.18*e(t,44.33,45.42)
        aim=mix(ship0,hit,k)+V(-1.28,0,.21)
        eye=ship0+V(-13.4+12*u,-13.2-14.*u,4.+3.71*u)
        fov=64+9*u
        roll=-.086+.11*u
        focus=np.linalg.norm(eye-aim)-1.69
    elif t<48.51:
        u=(t-45.57)/2.94
        eye=V(x,0,0)+rz(.72-1.33*u)@V(21,-53.-8.*u,30.-14.*u)
        aim=V(x+1.8,0,11.13)
        fov=67.-7.*u;roll=.086*cos(u*pi)
    elif t<50.13:
        u=(t-48.51)/1.62
        eye=V(x+20-18*u,-34.+7.*u,6.+4*u)
        aim=V(x+3.,-4.,9.22)
        fov=61.-1.*u;iris=.38
    elif t<55.46:
        u=(t-50.13)/5.33
        a=e(t,51.04,53.78)
        b=e(t,53.69,55.96)
        eye=V(56.,0.,0.)+rz(.41*u)@V(60.-6.9*b,-72.+6.*b,5.37+10.11*a-6.14*b)
        aim=V(61.9+u,-1.-20.25*a,20.-10.65*e(t,52.31,53.78))
        fov=62.+3.8*a-11.1*b
        roll=-.035*math.sin(pi*u)
    elif t<57.51:
        u=(t-55.46)/2.05
        eye=V(101.+u*4.,-46.-10.*u,4.3+5.18*u)
        aim=V(77.-8.*u,-32.36,7.65+u)
        fov=55.+8*u;iris=.47
    elif t<62.08:
        u=(t-57.51)/4.57
        eye=V(85.+17*u,-101.+11.*u,20.1-14.*u)
        aim=V(52+14.*u,-33.4,12.78+3.8*e(t,59.38,60.75))
        fov=64.+12.*e(t,59.36,60.58)
        roll=-.045+u*.094
    else:
        u=(t-62.08)/2.92
        eye=SPOT+V(4.26-2.3*u,-9.62+.46*u,2.39-.75*u)
        aim=SPOT+V(-.25,0,.11+1.84*(1.-e(t,62.19,62.58))+.64*sin(pi*e(t,62.49,62.94)))
        fov=55.-9.*u;iris=1.96
    return eye,aim,fov,roll,iris,focus
