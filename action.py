from squadrons import *
from staging import camera as buildcam
from downfall import *
# Flight paths, cut on movement
def runner(t):
    if t<27.5:
        u=t-21.5
        return V(134.-18.*u,-14.+4.15*sin(u*1.72)-3.*e(u,5,6),7.48+1.27*cos(u*2.66)+1.68*e(u,4,5.8))
    if t<30:
        u=t-27.5
        return V(50.-24*u,-16.+6.22*sin(1.57*u),23.8-7*u)
    if t<33:
        u=t-30.
        return V(59.-27.7*u,-.44-1.45*(1-e(u,0,.64))+1.39*e(u,2.43,2.9),7.5+.11*cos(2.1*u)+3.45*e(u,2.,3))
    if t<36.5:
        u=t-33.
        return V(-24.1-21.*u,2.+3.66*sin(1.75*u),10.47+4.*sin(2.04*u+.37)+7.*e(u,1.94,3.25))
    if t<39.5:
        u=t-36.5
        return V(-87.1-21.*u,-4.-13*u,15.+10.*u)
    u=t-39.5
    return V(35+22.*u,-24.-1.93*u+8.*sin(u*.97),15.+8.32*sin(u*.92))
def wing(t):
    if t<27.5:
        u=t-21.5
        return runner(t)+V(12.*cos(.72*u)+7,16.9+4.78*sin(1.55*u),2.6+3.2*sin(u*2.7))
    if t<30:
        u=t-27.5
        return V(78.-34.6*u,-19.-3.27*cos(3.28*u),26.+5.*cos(2.4*u))
    if t<33:return runner(t)+V(14.,-20.,13.)
    if t<36.5:return runner(t)+V(43.,-18.+5.*(t-33),9.)
    if t<39.5:
        u=t-36.5
        return V(-55.1-23*u,-9+4.*u,22.-1.34*u+12*e(u,1.6,2.9))
    u=t-39.5
    return V(9+24.5*u,20-6.*u,9.2+5.01*sin(u*1.2))
def bandit(t):
    if t<27.5:return runner(t)+V(29-2.5*(t-21.5),-6.+6*sin(t*1.88),9.7+3.*cos(t*2.4))
    if t<33:return runner(t)+V(33,-10,7)
    if t<36.5:
        u=t-33.
        return V(-1.-22.4*u,2.+6.23*sin(1.93*u-.94),14.39+3.24*sin(2.04*u+.41)+5.5*e(u,1.94,3.25))
    u=t-36.5
    return V(-79.4-17.*u,4.*sin(2.64*u),16.+1.12*cos(2.6*u))
CUTS=[21.5,24.5,27.5,30.,33.,36.5,39.5]+BREAKS
def pose(path,t):
    pos=path(t)
    dt=.005
    delta=-dt if any(t<s<=t+dt for s in CUTS) else dt
    fw=(path(t+delta)-pos)/delta
    bank=.57*sin(t*2.18+(1 if path==wing else 0.))
    if path==bandit:bank=.49*cos(t*2.56)
    if 30<=t<33 and path==runner:bank=-.51+1.79*e(t,30.04,30.78)+.062*sin(t*5.61)-1.89*e(t,31.8,32.84)
    if 36.5<=t<39.5 and path==wing:bank=-.79*e(t,37.4,38.5)
    return pos,axes(fw)@rx(bank)
def cammain(t):
    if t>=TURN:return finale_camera(t)
    x=drive(t)
    if t<21.5:return buildcam(t)
    iris=.34;focus=None;roll=.022*sin(t*2)
    p=runner(t);b=bandit(t)
    if t<24.5:
        u=(t-21.5)/3.
        eye=p+V(-20.6+4.33*sin(u*pi),-10.23+14.6*u,.53+4.1*sin(pi*u))
        aim=p+V(2.43,1.46,.79)
        fov=64-4.*u;roll=.113*sin(u*6.11);focus=np.linalg.norm(eye-p)
    elif t<27.5:
        u=(t-24.5)/3.
        eye=p+V(17.21+3.*sin(4*u),-7.68+5.01*u,2.3+.95*cos(2.7*u))
        aim=p+V(-8.,1.6,3.91-.8*u)
        fov=80+1.*u;roll=.09*cos(u*6.11)
        iris=.115
    elif t<30.:
        u=(t-27.5)/2.5
        eye=V(x+48-11*u,-25.-13.22*u,24.+8.12*u)
        aim=V(x+24.5,-1.65,28.4-1.9*u)
        fov=55+5.*u;roll=-.04+.09*u
    elif t<33.:
        u=(t-30.)/3.
        eye=p+V(18.27,-1.39*cos(5*u),.8+1.12*cos(u*6.28))
        aim=p+V(-6.,.38,1.06)
        fov=81.+9.*sin(pi*u);roll=.155*cos(7.77*u)-.11*sin(pi*u)
        iris=.19
    elif t<36.5:
        u=(t-33.)/3.5
        eye=p+V(-21.91+4.5*sin(pi*u),9.1*sin(6*u-3.),2.1+1.6*cos(pi*u))
        aim=p+V(3.11,-1.15,1.55)
        fov=67+5.*cos(u*5.4);roll=.185*sin(u*6.72)
        iris=.138
    elif t<39.5:
        u=t-36.5
        p0=bandit(min(t,BREAK))
        f=e(t,37.95,39.5)
        eye=p0+V(-26.+u*2.+5.*f,-17.-6.*cos(u)-3.5*f,2.78+2.56*cos(1.93*u))
        aim=p0+V(1.47-5.*f,-1.75,1.+3.5*f)
        fov=62.+15.*f;roll=.085*sin(u*2.4)
        iris=.31
    else:
        u=(t-39.5)/4.5
        eye=V(x,0,0)+rz(.47*u-.28)@V(65.-12.*u,-69.+12.*u,11.-8.*u)
        aim=V(x+5,0,20.34)
        fov=63.+9.*u;roll=-.059+.079*u
        iris=.185
    return eye,aim,fov,roll,iris,focus
BREAK=37.94
# Burst list (time, origin, scale, kind); 0 powder, 1 hot sparks, 2 fire, 3 airborne
bursts=[]
rays=[]
def burst(t,p,k=1,kind=2):
    bursts.append((t,np.array(p),k,kind))
def bolt(t,a,b,dur=.29,type=0):
    rays.append((t,np.array(a),np.array(b),dur,type))
def tracer(t,path,target,dur=.29,kind=1,sign=-1):
    p,m=pose(path,t)
    muzzle=(V(7.6,sign*4.,.15)*.61 if kind==1 else V(2.7,sign*.87,-1.64)*.77)
    bolt(t,p+m@muzzle,target,dur,kind)
def salvo(t,target,dur=.29,sign=-1,boom=1.):
    a=headpt(t,(28.08,sign*1.63,27.91))
    bolt(t,a,target,dur,0)
    if boom:burst(t+dur,target,boom,2)
burst(1.49-LEAD,V(8,-6,.24),.084,0)
burst(4.56-LEAD,V(8,-5,.24),.31,0)
for i,(x,y) in enumerate(legs):
    for j in range(6):
        t=20.05+[0,2.4,3.6,1.2][i]+j*4.8
        fx,_=legpos(t,i)
        if t<48.4:burst(t,V(x+fx,y,.24),.85,0)
# entrance and flanking fire
for i,t in enumerate([21.91,22.13,22.84,23.01,23.79,24.06]):
    p=runner(t+.32)+V(0,(-1)**i*(5.+i*.47),0);p[2]=.25
    tracer(t,bandit,p,.32,2,(-1)**i)
    if i%2==1:burst(t+.32,p,1.06 if i!=3 else 1.31,2)
for t,s in [(24.73,-1),(24.95,1),(25.67,1),(26.25,-1),(26.8,1)]:
    p=runner(t+.32)+V(-3,s*8,0);p[2]=.26
    salvo(t,p,.32,s,.92 if t<26.7 else 1.29)
for t,i in [(25.05,1),(25.23,-1),(25.97,1),(26.08,-1),(26.51,1)]:
    p=V(drive(t+.26)+8,-7.1,14.72+6.*sin(t*12.))
    tracer(t,runner,p,.26,1,i);burst(t+.26,p,.51,1)
# close fire and shield hits
for t,s in [(27.8,-1),(28.02,1),(28.6,-1),(28.83,1),(29.48,-1)]:
    salvo(t,V(drive(t)+75,-51+16*sin(t*8),13+10*cos(t*6)),.35,s,0)
for t in [27.85,28.69,29.04,29.56]:
    p=headpt(t+.18,(20.34,-5,31.41+1.44*cos(t*9.)))
    bolt(t,p+V(38,-31,4.*sin(t)),p,.18,1);burst(t+.18,p,.62,1)
for t,s in [(30.02,1),(30.42,-1),(30.97,1),(31.17,-1),(31.93,1),(32.36,-1)]:
    p=runner(t+.27)+V(-10,s*6,.26);p[2]=.29
    bolt(t,runner(t)+V(19,s*9,3.),p,.27,2)
    if s==-1 or abs(t-30.97)<.1:burst(t+.27,p,.95,2)
for t,s in [(33.19,-1),(33.37,1),(34.02,1),(34.29,-1),(35.,-1),(35.25,1),(35.93,-1),(36.09,1)]:
    p=runner(t+.23)+V(-16.,s*5.9,3.*cos(t*4))
    tracer(t,bandit,p,.23,2,s)
burst(33.62,V(-33,6,0),1.74)
burst(34.92,V(-57,-9,0),1.93)
for t,s in [(36.61,1),(36.92,-1),(37.43,1),(37.74,-1)]:
    p=bandit(t+.2)+(V(0,-8.*s,2.1) if t<37 else V(0,0,0))
    tracer(t,wing,p,.2,1,s)
burst(37.63,bandit(37.63),.52,1)
burst(BREAK,bandit(BREAK),1.31,3)
burst(BREAK+.41,bandit(BREAK)+V(-4.11,-.59,1.05),.77,3)
# Final approach
burst(39.09,V(9.,5.,.1),2.07,2)
for t,s in [(39.75,1),(40.01,-1),(40.79,-1),(40.97,1),(41.63,-1)]:
    p=V(drive(t+.25)+6+4*sin(t*8.),-6.48,27.76+4.47*cos(t*9))
    bolt(t,p+V(53,-29,-15),p,.25,1);burst(t+.25,p,.68 if s==1 else .96,1)
for t,s in [(40.26,-1),(40.66,1),(41.22,-1),(41.76,1),(42.32,1),(42.83,-1),(42.98,1)]:
    p=V(drive(t)+46+13.*cos(t*6.),-38.+12.*sin(t*5),.15)
    salvo(t,p,.39,s,1.13 if t<42 else 1.48)
burst(42.41,V(23,-13,1),1.93,2)
# Two ejected lines, metal catches and the final, arrested stride.
for i,at in enumerate(CLASP):
    burst(at,track(at,i)[0][0],.46,1)
    burst(DROP+.215,track(DROP+.222,i)[0][-1],.41,1)
for at,x,y,k in [(49.63,63,5,.95),(50.89,66,-5,1.21),(51.86,50,-7,.59)]:
    burst(at,V(x,y,.43),k,0)
for i,(x,y) in enumerate([(45,-33),(59,-36),(76,-31),(65,-42),(54,-41),(72,-38),(81,-36),(44,-28),(53,-21),(64,-19)]):
    burst(SLAM+i*.019,V(x,y,.15),1.55+.71*sin(i*6.83),0)
burst(53.82,V(74,-36,3),.82,1)
burst(54.47,V(48,-28,1),.69,1)
# Strafing passes
for j,(at,i,x,y,z) in enumerate([(57.66,0,46,-41,10),(57.97,1,54,-42,13),(58.19,0,57,-40,12),
                                  (58.46,1,61,-42,11),(58.73,0,66,-39,12),(59.04,1,58,-40,12),
                                  (59.17,0,52,-43,8),(59.41,1,65,-37,13),(59.63,1,78,-36,11)]):
    pos,m=ship(at,i)
    for side in [-1,1]:
        dst=V(x+.68*side,y+side*.97,z)
        dur=.28-.064*e(at,57.79,59.5)
        bolt(at+.027*side,pos+m@V(4.52,side*2.44,.16),dst,dur,1)
    burst(at+dur,dst,.62 if j%3 else .79,1)
for at,p,k in [(59.46,(49,-37,9),1.47),(59.68,(60,-38,10),2.33),(59.96,(75,-35,8),1.29),
               (60.04,(57,-25,7),1.66),(60.29,(46,-33,4),1.72),(60.53,(69,-34,2),1.52),(61.28,(54,-35,2),1.17)]:
    burst(at,V(*p),k,2)
def camera(t):
    eye,aim,fov,roll,iris,focus=cammain(t)
    strength=0
    for at,p,k,kind in bursts:
        dt=t-at
        if dt<0 or dt>1.04 or (t<21.5 and kind!=0):continue
        amp=[.084,.097,.142,.315][kind]*k
        strength+=amp*math.exp(-6.8*dt)*min(1.,38./np.linalg.norm(eye-p))
    if 17.27<=t<18:strength+=.085*math.exp(-(t-17.27)*9.)
    if t>50.1:strength+=1.08*math.exp(-5.62*abs(t-SLAM))
    if t>53.6:strength=min(.87,strength)
    amp=strength+.008 if t>18.5 else strength
    aim=aim+V(sin(69*t+.23),cos(57*t-1.54),sin(73*t))*amp
    roll+=.013*amp*sin(96*t)
    return eye,aim,fov,roll,iris,focus
def fly(model,path,t,scale,explode=False):
    pos,rot=pose(path,t)
    m=rot*scale
    if not explode or t<=BREAK:return model.ids,pos+model.pos@m.T,m@model.rot,model.col
    p0,m0=pose(path,BREAK)
    r=np.random.default_rng(27)
    dt=t-BREAK
    v=r.normal(size=(len(model.ids),3))*[7,9,10]+model.pos*1.22+[-10,0,3.92]
    spin=norm(r.normal(size=v.shape))
    p=p0+model.pos@m0.T*scale+v*dt-Z*10*dt*dt
    active=p[:,2]>.18
    M=rotations(spin,r.uniform(-16,16,len(p))*dt)@m0@model.rot*scale
    return model.ids[active],p[active],M[active],model.col[active]
