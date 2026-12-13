"""Per-brick motion after impact, snow displacement and the last returning plate."""
from downfall import *
class Breakup:
    def __init__(self,w):
        rng=np.random.default_rng(7552)
        self.ids,self.xyz,self.R,self.color=stride(w,RUPTURE)
        self.color[w.col[:,3]<0]=(*crimson,0.)
        u=rng.uniform;n=len(w.ids)
        self.n=n
        # Break the shell from the rear forward, then the head and the bound feet.
        delta=self.xyz-V(58.,-36,7.)
        self.times=RUPTURE+.0124*(self.xyz[:,0]-46.)+.017*np.abs(delta[:,1])+.008*np.abs(delta[:,2])+u(-.049,.127,n)
        self.times[w.bones==13]+=.052
        self.times[0]=60.17
        self.axes=norm(rng.normal(size=(n,3)))
        self.spin=u(2.7,19.1,n)*rng.choice([-1,1],n)
        self.half=np.array([np.ptp(meshlib[i][:,:3],axis=0)*.5 for i in w.ids])
        size=np.max(self.half,axis=1)
        # Faster smaller parts carry the blast beyond the heavy deck tiles.
        speed=(.51+1.07*rng.random(n)**1.52)/np.maximum(1.,size*.49)**.58
        q=norm(delta+rng.normal(size=(n,3))*[7.1,8.3,3.6])
        v=q*V(13.,12.,4.4)+rng.normal(size=(n,3))*[6.,5.,2.52]
        v[:,2]+=u(3.,22.,n)
        self.vel=v*speed[:,None]
        self.vel[:,2]=np.maximum(1.,np.minimum(self.vel[:,2],u(17.,33.,n)))
        self.vel[:,1]=np.maximum(-22.,self.vel[:,1])
        self.char=u(.083,.54,n)
        self.fire=(u(0,1,n)<.124)*(size<2.9)
        self.trails=np.flatnonzero(self.fire & (self.vel[:,2]>15.))[:38]
        self.first=.263+u(-.033,.092,n)
        self.surface=.233+np.minimum(.89,self.half.min(axis=1))*.73
        self.launch_z=self.xyz[:,2]
        self.g=32.
        self.land=(self.vel[:,2]+np.sqrt(self.vel[:,2]**2+2.*self.g*np.maximum(0,self.launch_z-self.surface)))/self.g
        self.bounce=(self.g*self.land-self.vel[:,2])*self.first
        self.tt2=self.bounce*2/self.g
        # Leave the near snowbank clear for the returning brick.
        run=self.land+.62*self.tt2+.29*.36*self.tt2+.042
        dest=self.xyz+self.vel*run[:,None]
        need=(dest[:,1]<-52.)&(np.abs(dest[:,0]-SPOT[0])<14)
        self.vel[need,1]=(-50.-self.xyz[need,1]+rng.uniform(-1.,7.,sum(need)))/run[need]
        end_rotation=rotations(self.axes,self.spin*(self.land+.58*self.tt2+.23*.36*self.tt2+.051))@self.R
        face=np.argmin(self.half/(.3+abs(end_rotation[:,2,:])),axis=1)
        up=np.take_along_axis(end_rotation,face[:,None,None],axis=2)[:,:,0]
        up*=np.sign(up[:,2,None])
        self.faceangle=np.arccos(np.clip(up[:,2],-1,1))*rng.uniform(.87,1,n)
        self.faceaxis=norm(np.cross(up,Z))
        # White brick spray caches a low mound around the struck hull.
        a=Kit(42)
        for j in range(248):
            x=u(43.,85.);y=u(-48.,-28.)
            if x>72:y=u(-40.,-33.)
            if j%3==1:x,y=u(39.,48.),u(-42.,-25.)
            if j%4==0:x,y=u(51,73),u(-28.,-13.)
            h=u(.4,1.37)
            a.b((x,y,h*.39),rng.choice([1,2,2,3,4]),rng.choice([1,2]),h,tint(ice,u(.81,1.02)),1,rz(u(-1.94,1.94))@rx(u(-.37,.31)),glow=-.7)
        self.ice=a.pack()
        self.spray=u(1.2,8.47,len(a.ids))
        self.lag=u(0,.19,len(a.ids))
        self.direction=norm(rng.normal(size=(len(a.ids),3)))
    def powder(self,t,storm,batch):
        a=self.ice
        dt=t-SLAM
        if dt<=0:return
        h=np.maximum(0,dt-self.lag)
        p=a.pos.copy()
        p[:,2]+=np.maximum(0,self.spray*h-h*h*12.)
        p[:,1]+=np.maximum(0,1.-h*1.54)**2*2.71
        r=rotations(self.direction,3.*np.maximum(0.,1.-h*1.39))@a.rot if dt<1.1 else a.rot
        show=h>0
        batch.append((a.ids[show],p[show],r[show],a.col[show]))
        if dt<1.94:
            for j in range(25):
                age=max(0,dt-.006*j)
                x=47.5+1.21*j+sin(j*1.57)*4*age
                p=V(x,-39-1.86*cos(j*1.28)-8.*age,1.1+(4.1+2.*cos(j))*age)
                size=2.+age*5.9
                storm.puff_at(p,size,(.88,1.04,1.36),.41*e(age,0,.086)*e(age,1.6,.24),2,age,j*1.3,size*.79)
    def model(self,t,storm):
        time=np.maximum(0.,t-self.times)
        u=np.minimum(time,self.land)
        v=np.clip(time-self.land,0,self.tt2)
        rest=np.maximum(0.,time-self.land-self.tt2)
        w=np.minimum(rest,self.tt2*.36)
        travel=u+.62*v+.29*w+.042*(1.-np.exp(-rest*4.5))
        p=self.xyz+self.vel*travel[:,None]
        p[:,2]=self.launch_z+self.vel[:,2]*u-16.*u*u+self.bounce*v-16.*v*v+self.bounce*.36*w-16.*w*w
        r=rotations(self.axes,self.spin*(u+.58*v+.23*w+.051*(1.-np.exp(-rest*6.))))@self.R
        r=rotations(self.faceaxis,self.faceangle*e(rest,.0,.32))@r
        # Floor support from the current orientation. Debris settles in the snow.
        height=np.sum(np.abs(r[:,2,:])*self.half,axis=1)
        p[:,2]=np.maximum(p[:,2],height*.84+.115)
        c=self.color.copy()
        c[:,:3]*=1.-(1.-self.char[:,None])*e(time,.01,.32)[:,None]
        hot=e(time,.0,.067)*e(time,1.62,.54)*self.fire
        c[:,:3]+=hot[:,None]*V(.89,.16,.021)
        c[:,3]+=hot*2.82
        # Sparks and smoky fragments curve away with the same ballistic motion.
        if t<62.42:
            for j in self.trails:
                age=time[j]
                if age<=.03 or age>1.8:continue
                k=e(age,.03,.26)*e(age,1.81,.57)
                for l in range(1,6):
                    a=age-.036*l
                    if a<0:break
                    q=self.xyz[j]+self.vel[j]*a-Z*16*a*a
                    storm.puff_at(q,.34+.144*l,(.57,.6,.69),k*(.47-.05*l),3,.7-.15*l,j*.97)
        # The very first 2x4 survives the blast and lands with the last click.
        if t>60.17:
            target=SPOT+V(-.92,1.49,.14)
            a=sat((t-60.17)/(62.49-60.17))
            b=sat((t-62.49)/.44)
            d=sat((t-62.93)/.21)
            q=mix(self.xyz[0],target,a)+Z*4*23.4*a*(1-a)
            q+=(SPOT-target)*(.72*b+.28*d)+Z*(5.2*b*(1-b)+.99*d*(1-d))
            roll=.45*(1.-b)+.15*(1.-d)
            r[0]=rz(2*pi*(a-1.)+.41*(1.-b))@rx(4*pi*(a-1.)+roll)@ry(.38*(1-d))
            q[2]=max(q[2],abs(r[0][2])@self.half[0]-.132)
            p[0]=q
            c[0]=(*tint(slate,.88),0.)
        return self.ids,p,r,c
    def embers(self,t,storm,lights):
        if t<59.8:return
        for j,(x,y,z) in enumerate([(44,-39,1.6),(54,-36,2.53),(73,-39,2.31),(61,-38,1.72),(80,-35,1.13)]):
            k=e(t,59.88,60.32)
            k*=.78+.13*cos(t*14.82-j)+.071*sin(t*27.+j)
            lights.append((x,y,z,k*173))
            for h in range(6):
                a=(t*.81+h*.164+j*.18)%1
                w=(1.82+.7*sin(h*j+1)+a*1.12)
                q=V(x+1.82*sin(h*1.1)+1.71*a,y+.77*cos(j+h),z*.72+a*6.5)
                storm.puff_at(q,w,(.42,.51,.61),k*(1-a)**.75,3,1.03-1.29*a,j*3.86+h*.73,w*1.45)
            storm.puff_at(V(x,y,z+1.1),5.22,(1.,.21,.017),k*1.43)
        if t<61.66:
            for j in range(18):
                dt=t-(59.85+.42*(j%7)/7.+.28*(j%3))
                if 0<dt<1.13:
                    p=V(44.+1.94*j+dt*1.82,-45.-5*sin(j*3.93),4.+dt*11)
                    w=(3.59+.93*cos(j*.86))*e(dt,0,.2)
                    storm.puff_at(p,w,(.66,.59,.57),.83*e(dt,1.13,.56),3,1.32-1.33*dt,j*3.1,w*1.3)
        if t>=62.08:
            for j in range(56):
                v=(t*.71+j*.0235)%1.
                q=SPOT+V(5.4*sin(j*17.167)+v*1.87,4.39+4.5*cos(4.53*j),v*(3.63+1.57*sin(j)))
                storm.puff_at(q,.091,(1.,.27,.029),sin(pi*v)*4.5,1,t,.4,.174)
