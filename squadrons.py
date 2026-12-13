"""Two brick-built squadrons. A flight transform faces along +X."""
from staging import *
green=paint('39ff71')
engine=paint('45ceff')
window=paint('173042')
def speeder(stripe=hazard):
    a=Kit(12);b,d=a.b,a.d
    # Spine, nose, armour and twin sloped windscreens
    b((.13,0,-.65),11.8,4.,1.1,gun,bottom=(.43,1.18,.43,.43))
    b((.15,0,0),12,4.24,.72,pearl,1)
    b((4.46,0,.61),3.52,4.1,.74,ice,0,top=(.0,1.17,.12,.12))
    b((5.88,0,.16),.54,4.11,.38,stripe)
    b((4.23,0,1.06),2.,2.,.32,stripe,1)
    b((-.91,0,.59),7.47,4.18,.67,gun)
    b((-.88,0,1.64),7.5,3.91,1.81,window,0,top=(1.68,2.53,.61,.61))
    b((-1.29,0,2.68),3.29,2.75,.27,steel)
    b((-1.21,0,2.89),2,2,.24,gun,1)
    for s in [-1,1]:
        a.rod((2.92,s*1.92,.75),(.27,s*1.38,2.68),.142,slate)
        a.rod((-4.65,s*1.95,.73),(-2.91,s*1.37,2.69),.15,slate)
        a.rod((-.96,s*1.97,.69),(-.96,s*1.33,2.69),.143,steel)
        b((-5.36,s*1.08,1.11),1.52,2.,1.38,pearl,1,top=(.27,.23,.0,.0))
        # Angled wings. Orange band continues over stepped wedge plates.
        a.frame((0,2.01*s,0),rx(-s*.181))
        for j in range(6):
            span=[11,10,9,8,7,5][j]
            x=-5.63+span/2
            y=s*(j+.5)
            b((x,y,0),span,1,.64,slate if j==3 else ice,1 if j in (1,3,5) else 0)
            b((-1.87,y,.451),1.5,1,.32,stripe,1 if j%3==0 else 0)
            if j<5:b((x+span*.5-1.,y,.42),2.,1,.29,ice,1 if j%2 else 0,top=(0,.47,0,0))
            b((-4.0,y,.39),2.13,1,.29,gun if j%2 else ash,1)
            b((-3.39,y,-.48),1.61,1,.38,stripe,0)
        # Twin heat exchanger banks at the rear
        b((-5.54,s*1.78,.65),1.08,3.48,2.0,dark)
        for k in range(7):
            b((-5.87,s*(.31+k*.45),.73),1,.25,2.12,gun)
        b((-4.93,s*2.06,1.71),1.5,3.5,.4,stripe,1)
        d((-2.37,s*2.01,.91),1.14,3.74,steel,ry(pi/2))
        d((-4.54,s*2.01,.91),1.06,1.47,gun,ry(pi/2))
        d((-.7,s*2.01,.91),1.19,1.86,ice,ry(pi/2),r2=.8)
        d((.44,s*2.01,.91),.78,.77,stripe,ry(pi/2))
        for i in range(3):
            d((-3.7+i*.61,s*2.01,.91),1.17,.26,ash,ry(pi/2))
        a.rod((.64,s*2.01,.91),(7.2,s*2.01,.91),.31,steel)
        d((6.74,s*2.01,.91),.49,1.82,gun,ry(pi/2),hole=.26,n=16)
        d((7.53,s*2.01,.91),.56,.39,ink,ry(pi/2),hole=.32,n=16)
        b((-5.81,s*4.45,.03),1.28,2.21,1.52,slate,0,top=(.24,.13,.22,.22))
        d((-6.41,s*4.45,.09),.83,.76,dark,ry(-pi/2),r2=.72,hole=.54)
        d((-6.64,s*4.45,.09),.55,.22,engine,ry(-pi/2),glow=10)
        b((-4.02,s*5.06,.71),2.57,1.46,.42,pearl,1,ry(.21))
        b((-4.9,s*5.06,1.04),.7,1.44,.47,stripe,0,ry(.21))
        b((-.81,s*5.74,0),2,1.,.38,stripe,1)
    a.frame()
    b((-5.87,0,0),1.35,4.63,2.73,ink)
    for k in range(10):
        b((-6.48, -2.07+k*.46,0),1.11,.24,2.81,gun)
    b((-5.39,0,1.63),1.3,3.2,.46,steel,1)
    b((-5.36,0,2.),1,2,.41,ink,1)
    return a.pack()

def fighter():
    a=Kit(66);b,d=a.b,a.d
    # Spherical cockpit in concentric layers
    d((0,0,0),2.81,2.11,slate,ry(pi/2),n=16)
    for s in [-1,1]:
        d((s*1.28,0,0),2.81,.83,steel,ry(s*pi/2),r2=2.25,n=16)
        d((s*1.95,0,0),2.24,.68,gun,ry(s*pi/2),r2=1.89,n=16)
        d((s*2.26,0,0),1.92,.41,slate,ry(s*pi/2),hole=1.63,n=16)
        d((s*2.37,0,0),1.63,.21,black,ry(s*pi/2),n=16)
        b((1.77,s*.87,-1.64),1.52,1,.73,gun)
        d((2.57,s*.87,-1.64),.34,.28,green,ry(pi/2),glow=3.9)
        b((0,s*3.66,.0),1.83,4.6,1.55,gun,1)
        for l in range(3):
            d((0,s*(2.26+1.37*l),0),1.68,.91,steel,rx(-s*pi/2),r2=1.31,n=12)
        d((0,s*5.62,0),2.09,1.04,slate,rx(-s*pi/2),r2=2.51,s=1,n=12)
        # Hexagonal wing panels, recessed tiles and radial spokes
        for j in range(-3,4):
            w=[5.2,7.4,9.58,11.64,9.58,7.4,5.2][j+3]
            b((0,s*6.01,j*2.),w,.55,2.,black,0,top=(1.02 if j>0 else 0,1.02 if j>0 else 0,0,0),bottom=(1.02 if j<0 else 0,1.02 if j<0 else 0,0,0))
            a.tile((0,s*6.27,j*2.),w-1.79,1.86,ink if j%2 else black,1 if j%2 else 0,.25,s)
        corners=[V(x,s*6.13,z) for x,z in [(5.97,0),(2.56,6.95),(-2.56,6.95),(-5.97,0),(-2.56,-6.95),(2.56,-6.95)]]
        for j,p in enumerate(corners):
            q=corners[(j+1)%6]
            b((p+q)*.5,np.linalg.norm(q-p)+.15,.86,.55,steel,0,ry(-math.atan2(q[2]-p[2],q[0]-p[0])))
            for v in [-1,1]:
                b((p[0]*.5,s*6.12+v*.38,p[2]*.5),np.linalg.norm(p[[0,2]]),.43,.41,gun,0,ry(-math.atan2(p[2],p[0])))
            d(p,.39,1.23,slate,rx(pi/2),hole=.19,n=12)
        d((0,s*6.61,0),1.74,.43,gun,rx(-s*pi/2),s=1,n=12)
        d((0,s*6.86,0),1.16,.34,steel,rx(-s*pi/2),hole=.6,n=12)
        d((-2.51,s*.87,0),.43,.21,red,ry(-pi/2),glow=7.)
    d((2.59,0,0),.93,.29,gun,ry(pi/2),hole=.69,n=8)
    for j in range(8):
        v=V(0,cos(pi/8+j*pi/4),sin(pi/8+j*pi/4))
        a.rod(V(2.62,0,0)+v*.84,V(2.47,0,0)+v*1.75,.106,steel,n=10)
    d((0,0,2.52),1.54,.68,gun,r2=1.16,s=1,n=16)
    return a.pack()
