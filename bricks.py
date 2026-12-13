"""Physical construction system. One world unit = one stud pitch. Z is up."""
import math, random, numpy as np
from math import sin, cos, pi, radians, sqrt
from functools import lru_cache
from collections import defaultdict
V=lambda *a:np.array(a,dtype=float)
X,Y,Z=np.eye(3)
I=np.eye(3)
def norm(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1.e-9)
def rx(a):return np.array(((1,0,0),(0,cos(a),-sin(a)),(0,sin(a),cos(a))))
def ry(a):return np.array(((cos(a),0,sin(a)),(0,1,0),(-sin(a),0,cos(a))))
def rz(a):return np.array(((cos(a),-sin(a),0),(sin(a),cos(a),0),(0,0,1)))
def axes(n,up=Z):
    n=norm(n)
    y=norm(np.cross(up,n))
    return np.array([n,y,np.cross(n,y)]).T
def mix(a,b,t):return a+(b-a)*t
def sat(x):return np.clip(x,0,1)
def ease(x):
    x=sat(x)
    return x*x*(3.-2.*x)
def e(t,a,b):return ease((t-a)/(b-a))

# Colors are linear reflectances of the ABS.
def paint(code):
    return tuple((int(code[i:i+2],16)/255)**2.2 for i in [0,2,4])
ice,pearl,ash,slate,steel,gun,dark,ink,black,rust,hazard,amber,navy,glass,crimson,red,cyan,fire=[
    paint(s) for s in 'ecf5ff d7dee4 bac1c7 a4aeb6 88939f 626c79 414855 262c36 141721 9f3924 f55a14 ffa225 233f57 2c5266 6b1019 ff1825 62dfff ff8426'.split()]
def tint(c,a):return tuple(k*a for k in c)
meshlib=[]
def mesh(vertices):
    meshlib.append(np.array(vertices,dtype='f4').reshape(-1,7))
    return len(meshlib)-1

# Surface of revolution. Normals at the lips give each molded piece a soft highlight.
@lru_cache(None)
def theta(n):
    return [(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(n+1)]
def lathe(out,x,y,profile,n=20):
    rings=[]
    for r,z,nr,nz,ao in profile:
        rings.append([(x+r*a,y+r*b,z,a*nr,b*nr,nz,ao) for a,b in theta(n)])
    for j,(p,q) in enumerate(zip(rings,rings[1:])):
        if profile[j][:2]==profile[j+1][:2]:continue
        for i in range(n):
            if profile[j][0]>0:out.extend((p[i],p[i+1],q[i]))
            if profile[j+1][0]>0:out.extend((q[i],p[i+1],q[i+1]))
def stud(out,x,y,z,n=12):
    lathe(out,x,y,[(.30,z-.01,1,0,.48),(.299,z+.143,1,0,1),(.284,z+.177,.72,.70,1),(.255,z+.19,0,1,1),(0,z+.19,0,1,.975)],n)

def rect(w,d,b):
    x=w/2;y=d/2
    return [(-x+b,-y),(x-b,-y),(x,-y+b),(x,y-b),(x-b,y),(-x+b,y),(-x,y-b),(-x,-y+b)]
def hull(out,lo,hi,z0,z1,b):
    # Bevel along all edges and round the corners using interpolated normals.
    def inset(p):
        a=np.roll(p,1,axis=0)-p
        c=np.roll(p,-1,axis=0)-p
        return p+norm(norm(a)+norm(c))*b*1.13
    lo,hi=np.array(lo),np.array(hi)
    q=[inset(lo),mix(lo,hi,b/(z1-z0)),mix(lo,hi,1.-b/(z1-z0)),inset(hi)]
    levels=[z0,z0+b,z1-b,z1]
    pts=[np.column_stack((p,np.full(len(p),z))) for p,z in zip(q,levels)]
    n=len(lo)
    for idx,normal in [(0,(0,0,-1)),(3,(0,0,1))]:
        f=[(*p,*normal,1) for p in pts[idx]]
        for i in range(1,n-1):
            out.extend((f[0],f[i],f[i+1]) if idx else (f[0],f[i+1],f[i]))
    for i in range(n):
        j=(i+1)%n
        normal=norm(np.cross(pts[1][j]-pts[1][i],pts[2][i]-pts[1][i]))
        for l in range(3):
            na=(-Z if l==0 else normal);nb=(Z if l==2 else normal)
            a,d=[(*pts[l][k],*na,1) for k in (i,j)]
            b1,c=[(*pts[l+1][k],*nb,1) for k in (i,j)]
            out.extend((a,d,c,a,c,b1))
@lru_cache(None)
def box(w,d,h,s=0,top=(),bottom=(),fine=False):
    out=[]
    b=min(.049,w*.13,d*.13,h*.21)
    x0,x1,y0,y1=top or (0,0,0,0)
    u0,u1,v0,v1=bottom or (0,0,0,0)
    lo=np.array(rect(w-.035-u0-u1,d-.035-v0-v1,b))+[(u0-u1)/2,(v0-v1)/2]
    hi=np.array(rect(w-.035-x0-x1,d-.035-y0-y1,b))+[(x0-x1)/2,(y0-y1)/2]
    hull(out,lo,hi,-h/2+.012,h/2-.012,b)
    if s:
        for i in range(int(w+.03)):
            for j in range(int(d+.03)):
                if i<x0-.05 or w-i<.94+x1 or j<y0-.05 or d-j<.94+y1:continue
                if s==2 and (i+j)%2 or s==3 and (0<i<w-1 or 0<j<d-1):continue
                stud(out,i-(int(w+.03)-1)*.5,j-(int(d+.03)-1)*.5,h*.5-.012,28 if fine else 12)
    if fine:
        for i in range(1,int(w)):
            for j in range(1,int(d)):
                a=-h*.5
                lathe(out,i-w/2,j-d/2,[(.314,a, -1,0,.25),(.314,a-.10,-1,0,.6),(.4,a-.10,0,-1,1),(.4,a,1,0,.65)])
    return mesh(out)
@lru_cache(None)
def disc(r,h,r2=None,hole=0,s=0,n=32):
    out=[]
    if r2==None:r2=r
    b=min(r*.28,r2*.28,.056,h*.21,(min(r,r2)-hole)*.4)
    a=-h/2+.008;t=-a
    nr,_,nz=norm(V(t-a,0,r-r2))
    prof=[(hole+b if hole else 0,a,0,-1,1),(r-b,a,0,-1,1),(r,a+b,nr,nz,1),(r2,t-b,nr,nz,1),(r2-b,t,0,1,1),(hole+b if hole else 0,t,0,1,1)]
    if hole:prof+=[(hole,t-b,-1,0,.6),(hole,a+b,-1,0,.38),prof[0]]
    lathe(out,0,0,prof,n)
    if s:
        k=int(r2)
        for i in range(-k,k):
            for j in range(-k,k):
                l=math.hypot(i+.5,j+.5)
                if hole+.29<l<r2-.24:stud(out,i+.5,j+.5,t)
        if k==0:stud(out,0,0,t)
    return mesh(out)

class Kit:
    def __init__(self,seed=1):
        self.data=[]; self.bone=0; self.R=I; self.P=V(0,0,0);self.phase=0;self.rng=random.Random(seed)
    def frame(self,p=(0,0,0),r=I):
        self.P=np.asarray(p);self.R=r
    def part(self,m,p,c,r=I,glow=0):
        self.data.append((m,self.P+self.R@p,self.R@r,(*c,glow),self.bone,self.phase))
    def b(self,p,w,d,h,c,s=0,r=I,top=(),bottom=(),glow=0,fine=False):
        self.part(box(w,d,h,s,top,bottom,fine),p,c,r,glow)
    def d(self,p,radius,h,c,r=I,r2=None,hole=0,s=0,glow=0,n=32):
        self.part(disc(radius,h,r2,hole,s,n),p,c,r,glow)
    def rod(self,a,b,radius,c,glow=0,n=16):
        a=np.array(a);b=np.array(b);u=b-a
        z=norm(u);x=norm(np.cross(z,Y if abs(z[1])<.95 else X))
        self.d((a+b)*.5,radius,np.linalg.norm(u),c,np.stack([x,np.cross(z,x),z],1),glow=glow,n=n)
    def tile(self,p,w,h,c,s=0,t=.38,side=-1,rot=0):
        # Side facing panel with local y along vertical.
        self.b(p,w,h,t,c,s,rx(-side*pi/2)@rz(rot))
    def g(self):return self.rng.choices((ash,slate,pearl,steel),weights=(48,29,11,12))[0]
    def pack(self):
        ids,p,r,c,b,f=zip(*self.data)
        self.ids=np.array(ids);self.pos=np.array(p);self.rot=np.array(r);self.col=np.array(c);self.bones=np.array(b);self.order=np.array(f)
        return self

# Warm-up plate and concentric bases.
hip=24.8
knee=14.65
ankle=4.15
legs=[(8,-5),( -8,5),(-8,-5),(8,5)]
def walker():
    a=Kit(38); b,d,tile,g=a.b,a.d,a.tile,a.g
    for index,(x,y) in enumerate(legs):
        side=1 if y>0 else -1
        a.bone=index*3+1
        a.frame((x,y,0))
        # toe pads and foot foundation
        a.phase=1
        for i,(u,v,w,l) in enumerate([(0,-1,4,2),(0,1,4,2),(0,-2.5,4,1),(0,2.5,4,1),(-2.5,0,1,4),(2.5,0,1,4)]):
            b((u,v,.29),w,l,.68,slate if i==0 else gun if i%2 else steel,1,fine=True)
        d((0,0,.78),3.52,.4,dark,r2=3.48,s=1)
        d((0,0,1.21),2.28,.5,gun,r2=2.2,s=1)
        for j in range(12):
            a.frame((x,y,0),rz(j*pi/6))
            b((2.72,0,1.21),1.43,1.32,.51,g(),1,top=(0,.08,.08,.08))
            b((3.41,0,1.19),.71,.31,.18,steel,0,ry(pi/2))
        a.frame((x,y,0))
        d((0,0,1.62),3.38,.38,gun,r2=3.19)
        d((0,0,2.04),2.35,.56,steel,r2=1.9,s=1)
        for j in range(12):
            a.frame((x,y,0),rz(j*pi/6))
            b((2.66,0,2.06),1.19,1.39,.57,ash if j%4 else slate,0,top=(0,.77,.13,.13))
        a.frame((x,y,0))
        for k in range(8):
            rr=rz(k*pi/4);a.frame(V(x,y,0),rr)
            b((3.54,0,.35),1.22,1.52,.63,steel if k%2 else gun,0,top=(0,.47,.14,.14))
            b((3.14,0,1.1),.77,1.02,1.27,g(),0,top=(0,.19,0,0))
            b((3.45,0,1.16),1,.86,.21,dark,0,ry(pi/2))
            d((3.62,0,1.13),.34,.23,steel,ry(pi/2),hole=.17,n=12)
            b((3.82,0,.46),.54,.91,.28,ash)
            for l in [-1,1]:d((3.26,l*.52,.71),.17,.17,ink,rx(pi/2),n=12)
        a.frame((x,y,0))
        d((0,0,2.6),1.98,.71,gun,r2=1.58);d((0,0,3.21),1.47,.73,dark,s=1)
        d((0,0,4.03),1.44,2.67,gun,rx(pi/2))
        for k in [-1,1]:
            for l in [-1,1]:
                p=V(k*2.44,l*1.34,1.86);q=V(k*1.1,l*1.34,4.58)
                a.rod(p,q,.29,ink);a.rod(p,mix(p,q,.53),.45,steel)
                a.rod(mix(p,q,.52),mix(p,q,.61),.47,dark)
                a.rod(mix(p,q,.66),mix(p,q,.71),.333,rust)
                d(q,.42,.54,gun,rx(pi/2),hole=.193,n=12)
                d(p,.51,.69,ash,rx(pi/2),hole=.22)
            b((k*1.4,0,4.02),1.09,2.96,2.04,slate,0,top=(.25,.25,0,0))
        # Struts
        for j,(z0,z1) in enumerate([(ankle,knee),(knee,hip)]):
            a.bone=index*3+j+2
            a.phase=j+2
            z=(z1+z0)*.5
            h=z1-z0
            w=2.74 if j==0 else 3.1
            for m in range(5):
                zz=z0+h*(m+.5)/5
                b((0,0,zz),w,1.99,(h-.18)/5,gun if m%2 else dark,1)
                for k in [-1,1]:
                    d((0,k*1.03,zz),.68,.35,steel,rx(pi/2),hole=.32,n=12)
                    d((0,k*1.18,zz),.305,.4,navy if m%2 else ink,rx(pi/2),n=12)
            for k in [-1,1]:
                for l in [-1,1]:
                    b((k*(w*.5+.1),0,z+l*(h-2.4)*.25),.44,2.22,(h-2.4)*.5,steel if k<0 else slate)
                for m in range(3):
                    b((k*(w*.5+.319),.34,z-1.16+m*1.16),1,1,.185,gun,1,ry(k*pi/2))
                a.rod((k*(w*.5+.4),-.54,z-2.46),(k*(w*.5+.4),-.54,z+2.46),.184,gun)
                a.rod((k*(w*.5+.4),-.54,z-2.52),(k*(w*.5+.4),-.54,z-.24),.243,slate)
                for m in [-1,1]:
                    b((0,k*1.05,z+m*h*.195),w,.47,h*.39,g())
                    tile((-.18,k*1.37,z+m*h*.18),2,h*.36,g(),m==1,.33,k)
                tile((.63,k*1.57,z-.75),.4,4.06,steel,0,.14,k)
                for v in [-1,1]:
                    tile((0,k*1.42,z+v*(h*.5-1.48)),w+.36,.92,slate,0,.42,k)
                d((-.55,k*1.58,z-1.12),.4,.23,gun,rx(pi/2),hole=.17,n=16)
                for m in range(3):
                    tile((-.39,k*1.615,z-2.64+.285*m),1.44,.19,gun if m!=2 or j else steel,0,.167,k)
                for l in [-1,1]:
                    tile((1.19,k*1.48,z+l*1.86),.33,2.95,ash,0,.25,k)
                    d((1.19,k*1.62,z+l*1.86),.163,.14,dark,rx(pi/2),n=10)
            a.rod((-1.72,0,z0+1.22),(-1.72,0,z1-1.24),.21,gun)
            for k in [-1,1]:
                b((0,0,z+k*(h*.5-1.53)),w+1,2.54,.55,g(),1)
            # Outer joint rings and alternating socket types
            for iz in ([0,1] if j==0 else [1]):
                zz=z1 if iz else z0
                r=[1.69,1.95,2.35][j+iz]
                a.phase=2.5 if j==0 and iz==1 else (3.5 if j else 2)
                d((0,0,zz),r,3.1,gun,rx(pi/2))
                for k in [-1,1]:
                    if j+iz:
                        for ix in range(16):
                            phi=ix*pi/8.
                            b((cos(phi)*(r+.069),k*1.4,zz+sin(phi)*(r+.069)),.36,.6,.37,dark if ix%2 else steel,0,ry(-phi))
                    for off,rr,dp,c,ri in [(1.62,1,.33,dark,0),(1.87,.96,.34,ash,.76),(2.05,.72,.24,steel,0),(2.19,.65,.18,g(),.25),(2.31,.32,.17,gun,.15)]:
                        d((0,k*off,zz),rr*r,dp,c,rx(-k*pi/2),hole=ri*r)
                    if j+iz:
                        for m in [-1,1]:
                            ang=.71*(-1)**index
                            d((cos(ang)*m*.97,k*2.558,zz+sin(ang)*m*.97),.231,.178,gun,rx(pi/2),hole=.105,n=12)
                        d((0,k*2.56,zz),.218,.15,rust if iz and j==0 else steel,rx(pi/2),n=8)
                    if j+iz:
                        tile((0,k*2.38,zz),r*1.55,.65,slate,0,.25,k,.71*(-1)**index)
                        d((0,k*2.51,zz),.51,.21,dark,rx(pi/2),hole=.23,n=16)
                        for ang in (0,pi/2,pi,pi*1.5):
                            d((cos(ang)*r*.841,k*2.05,zz+sin(ang)*r*.841),.185,.14,gun,rx(pi/2),n=12)
    a.frame();a.bone=0;a.phase=4
    # Chassis, ribbed motion units and underbody.
    for k in range(6):
        b((-10.+4*k,0,24.21),4.,5.9,1.62,ink,1)
        for side in [-1,1]:
            b((-10.+4*k,side*2.07,25.6),4.,4.14,1.6,gun,1,bottom=(0,0,.46,.46))
            b((-10.+4*k,side*1.92,26.51),4,4,.34,slate if k%3 else ash,1)
            for j in [-1,1]:
                d((-10.+4*k+j,side*3.21,24.56),.63,.5,steel,rx(pi/2),hole=.34,n=16)
    for k in (-1,1):
        d((8*k,0,hip),2.11,8.4,dark,rx(pi/2))
        for j in range(7):
            d((8*k,-3.6+j*1.2,hip),2.21,.4,steel,rx(pi/2))
        d((0,k*2.4,23.8),1.35,10,gun,ry(pi/2))
        for j in range(8):
            d((-4.2+1.2*j,k*2.4,23.8),1.44,.34,dark,ry(pi/2))
        b((0,k*4.13,25.3),10,1.1,2.17,slate,0,bottom=(1,1,.3,0))
        for l in range(6):
            b((-3.75+1.5*l,k*4.73,25.45),1.17,.31,1.48,gun,0,ry(.28))
    # Studded internal decks, open framing, cable rails and four suspended power banks
    a.phase=4.5
    for i in (-1,1):
        for j in range(6):
            x=-10+j*4
            b((x,i*2,27.2),4,4,.96,gun if j%2 else steel,1)
            b((x,i*1.72,33.65),4,3.42,.5,dark,1)
            b((x,i*1.48,37.63),4,3,.5,gun,1)
            for z in [28.16,32.92,37.06]:
                a.tile((x,i*3.75,z),4,1,slate if z>30 else gun,1,.45,i)
            for k in [-1,1]:
                for z in [30.61,35.39]:
                    b((x+k,i*2.48,z),1.32,1.43,2.57,steel if z<32 else dark,1)
                    a.tile((x+k,i*3.261,z),1,2,ink,0,.32,i)
                    for h in [-1,1]:
                        a.tile((x+k,i*3.46,z+h*.38),.84,.35,navy if h==1 else gun,0,.1,i)
            for k in [-1,1]:
                b((x+k,0,34.98),2,2,1.91,dark,1)
        for j in range(7):
            x=-12+j*4
            b((x,i*3.67,30.72),.54,.69,4.88,slate)
            b((x,i*3.27,35.11),.56,.76,3.16,slate)
            for z in (28.44,32.8,36.91):
                d((x,i*3.94,z),.37,.36,ink,rx(pi/2),hole=.218,n=14)
        for x in [-7,7]:
            for j in range(3):
                u=x+(j-1)*1.54
                d((u,i*3.77,30.57),.651,3.82,gun)
                for z,c in [(29.01,slate),(29.42,rust),(31.64,steel),(32.22,ash)]:
                    d((u,i*3.77,z),.79,.34,c,n=16)
                d((u,i*3.77,30.56),.686,1.46,ink,n=20)
                for s in (-1,1):d((u,i*3.77,30.56+s*.55),.705,.22,amber,n=16,glow=.38)
        for x in [-2.57,2.57]:
            b((x,i*4.02,30.63),2.,.54,3.68,ash,1,ry(.52*np.sign(x)))
            for h in (-1,1):d((x+h*.71*np.sign(x),i*4.39,30.63+h*1.24),.36,.22,dark,rx(pi/2),hole=.17,n=16)
        for z in [34.62,35.26,35.9]:
            a.rod((-10.,i*3.65,z),(10.,i*3.65,z),.225,steel if z==35.26 else dark)
            for x in [-8,-4,0,4,8]:
                d((x,i*3.65,z),.298,.48,rust if x==0 else ash,ry(pi/2),n=12)
    # main carapace, layered shells narrower at the ends
    a.phase=5
    for j in range(6):
        z=27.36+j*2
        w=[24.6,26,26,25.8,25.33,23.9][j]
        dep=[9.8,10.9,10.6,10,9.26,8.2][j]
        # Outer skins slide down over the exposed frame
        for k in range(6):
            for side in [-1,1]:
                b((-w*5/12+k*w/6,side*(dep*.5-.295),z),w/6,.59,1.995,gun if j<2 else steel,0)
        for side in [-1,1]:
            b((side*(w*.5-.5),0,z),1,dep-1.18,1.99,gun if j<2 else steel,1)
    for side in (-1,1):
        a.frame((0,side*5.36,29.6),rx(side*.198))
        for i in (-1,0,1):
            x=i*8.65
            w=9.08 if i==0 else 7.85
            h=9.85 if i==0 else 8.71
            # side facing studs and clean inset tiles
            for j in range(4):
                b((x,side*.24,h*(j+.5)/4),w,.63,h/4,g(),0,top=(.91 if i==-1 and j==3 else 0,.91 if i==1 and j==3 else 0,0,0))
            for l in [-1,1]:
                tile((x+l*(w/2-1.09),side*.739,h*.5-.48),2,h-1.15,slate if l*i>0 else ash,(l==-1 and i!=0) or (l==1 and i==0),.395,side)
                if i*l!=1:tile((x+l*(w/2-.43),side*.98,h*.5-.8),.54,h-2.06,pearl,0,.16,side)
            for j in range(2):
                for k in [-1,1]:
                    tile((x,side*.76,h*.23+h*.45*j+k*h*.1125),w-4.19,h*.225,g() if j==0 else ash,j==0 and i==1,.47,side)
            if i==0:
                tile((x,side*1.04,4.1),3.8,5.31,steel,0,.13,side)
                tile((x,side*1.18,4.1),3.43,5,ash,0,.23,side)
                tile((x+.47,side*1.32,3.2),1.25,.51,dark,0,.15,side)
                tile((x-.78,side*1.32,6.1),1.3,.31,pearl,0,.15,side)
                for k in [-1,1]:
                    for j in range(3):tile((x+k*2.06,side*1.06,1.9+j*2),.26,.66,dark,0,.25,side)
            if i==-1:
                for j in range(6):tile((x-.5,side*1.05,2.2+.58*j),2.72,.33,gun,0,.3,side)
            if i==1:
                tile((x,side*1.08,5.49),2.86,1,steel,1,.21,side)
                for j in range(3):tile((x-.8+j*.64,side*1.05,6.81),.33,.8,gun if j!=1 else rust,0,.23,side)
            for k in range(3):
                tile((x+(k-1)*2,side*.74,h-.59),2,1,slate if k==2 else ash,1 if k==1 else 0,.4,side)
                if k!=1:tile((x+(k-1)*2,side*.91,.69),1.8,.33,gun,0,.21,side)
            b((x,side*.28,-.87),w,1.38,1.74,slate,0,bottom=(.37,.37,.34,.34))
            b((x,side*.04,-2.01),w-.91,1.52,.55,steel,0)
            for j in range(4):
                tile((x+(j-1.5)*1.55,side*1.,-.88),1.48,1.5,steel if j==1 else g(),j%2,.31,side)
            tile((x+1.67,side*1.2,-1.04),1.18,.32,crimson if i==1 else dark,0,.27,side)
        a.frame()
        # end caps
        for j in range(4):
            b((side*(13-.31*j),0,30+j*2),.75,9.9-j*.68,2,slate,0,top=(.17,.17,.2,.2))
            for k in [-1,1]:
                b((side*(13.44-.31*j),k*(3.65-j*.35),30+j*2),2,2,.41,g(),1,ry(side*pi/2))
        b((side*12.5,0,36.8),.57,3.88,1.32,gun)
        for k in [-1,1]:
            b((side*13.04,k*3.65,28.22),1.36,2.2,3.16,ash,0,bottom=(.42,.42,0,0))
    for i in range(-1,2):
        z=38.29 if i else 39.06
        for j in range(4):b((i*8.2,-3.+j*2,z-.4),8.,2,.91,steel,1)
        for l in range(4):
            for side in [-1,1]:b((i*8.2-3+l*2,side*2,z+.27),2,4,.68,g(),l!=2)
        for s in (-1,1):
            b((i*8.2,s*2.48,z+.82),4,2,.39,slate if i else gun,1)
        if i!=1:
            for off in (-2.,2.):
                d((i*8.2+off,0,z+.68),1.47,.51,gun,hole=.97)
                d((i*8.2+off,0,z+.81),.98,.41,steel,s=1)
        else:b((8.2,0,z+.91),4,2,.53,pearl,1)
    a.phase=6
    # Coupling and ribbed neck
    for j in range(10):
        d((13.15+j*.45,0,31.3),2.57 if j%2 else 2.23,.487,gun if j%2 else ink,ry(pi/2))
    a.bone=13
    d((17.3,0,31.3),2.52,1.65,dark,ry(pi/2))
    a.phase=7
    # command pod
    for j in range(4):
        for h in range(3):
            b((17.8+j*1.97,0,28.95+h*1.39),1.97,5.98,1.39,dark if j==0 else steel,1,bottom=(0,0,.47,.47) if h==0 else ())
            for s in (-1,1):
                d((17.8+j*1.97,s*3.11,28.95+h*1.39),.55,.51,gun,rx(pi/2),hole=.28,n=12)
    for s in (-1,1):
        for i in range(3):
            b((18.56+i*2.57,s*1.62,33.2),2.57,3.24,1.54,g(),1,top=(.44 if i==0 else 0,1.17 if i==2 else 0,.4,.4))
        b((20.7,s*1.12,34.09),4,2,.53,slate,1)
        b((21.27,s*3.32,30.67),7.69,1.11,3.07,slate,0,top=(.45,.27,.28,.28),bottom=(.68,.35,.27,.27))
        tile((22.86,s*3.97,30.5),3.36,2,ash,1,.46,s)
        for i in range(3):
            tile((23.95,s*4.21,30.21+i*.51),1.57,.29,gun if i else dark,0,.31,s)
        for y,rad,dep,c in [(3.89,2.62,.42,dark),(4.16,2.37,.39,ash),(4.38,1.98,.39,steel),(4.62,1.5,.39,gun),(4.94,.94,.42,slate)]:
            d((19.95,s*y,30.93),rad,dep,c,rx(-s*pi/2),s=y==4.38,hole=.38 if y==4.94 else 0)
        for ix in range(10):
            phi=ix*pi/5+.21
            d((19.95+cos(phi)*1.78,s*4.66,30.93+sin(phi)*1.78),.165,.22,gun,rx(pi/2),n=10)
        for ix in range(3):
            b((18.93+2*ix,s*2.48,33.94),2,1,.37,steel if ix==1 else ash,1)
        a.rod((19.64,s*5.01,30.95),(24.52,s*5.01,30.95),.31,dark)
        d((24.46,s*5.01,30.95),.51,1.35,gun,ry(pi/2),hole=.22)
        d((22.34,s*5.01,30.95),.43,.53,steel,ry(pi/2))
        b((21.46,s*1.77,28.43),5.68,2.57,1.6,slate,0,bottom=(.48,.58,.46,.46))
        for xx,rr,hh,c in [(23,.76,3.11,dark),(24.24,.81,1.38,steel),(25.85,.43,3,gun),(27.1,.62,1.44,dark),(27.84,.58,.42,steel)]:
            d((xx,s*1.63,27.91),rr,hh,c,ry(pi/2),hole=.36 if xx==27.84 else 0)
        d((28.02,s*1.63,27.91),.36,.14,crimson,ry(pi/2))
        b((24.97,s*2.92,31.34),.84,.83,2.9,steel,0,ry(-.21))
        b((25.4,s*1.9,29.81),1.47,2.37,.78,gun,1,ry(pi/2))
    b((24.92,0,30.21),1.53,6.64,2.13,ash,0,top=(.34,0,.36,.36),bottom=(.1,.49,.29,.29))
    b((25.92,0,30.),.66,2.31,1.82,steel,0,top=(0,.35,0,0))
    b((24.12,0,32.89),2.94,6.84,1.13,ash,1,top=(0,1.02,.54,.54))
    b((25.08,0,31.79),1.08,5.7,1.19,black)
    b((25.62,0,31.68),.23,5.38,.59,crimson)
    a.phase=8
    for j in [-1,0,1]:
        b((25.77,j*1.75,31.7),.2,1.74,.37,red,glow=-1.)
    return a.pack()
