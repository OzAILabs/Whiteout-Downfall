from action import *
import moderngl as gl
from pathlib import Path
class Storm:
    def __init__(self,ctx):
        self.ctx=ctx
        src=Path('weather.glsl').read_text()
        s=lambda mode:src.replace('#version 430','#version 430\n#define '+mode)
        self.pr=ctx.program(vertex_shader=s('VERT'),fragment_shader=s('FRAG'))
        self.stream=ctx.buffer(reserve=48*60000,dynamic=True)
        self.vao=ctx.vertex_array(self.pr,[(self.stream,'4f 4f 4f /i','pt','rgba','props')])
        rng=np.random.default_rng(1956)
        self.snow=[]
        for n,radius in [(3300,14),(11800,73)]:
            p=rng.uniform(-radius,radius,(n,3));v=rng.normal((2.68,.41,-1.72),(.93,.16,.45),(n,3))
            st=np.zeros((n,12),'f4')
            st[:,3]=st[:,8]=rng.uniform(.011,.044,n)*(radius/37)**.64
            st[:,4:7]=[1.57,1.92,2.43]
            st[:,11]=rng.uniform(-2,2,n)
            self.snow.append((p,v,st,radius,rng.uniform(.26,.94,n)))
        self.mist=rng.uniform([0,-72,.48,5,.028,0],[160,72,2.81,21,.18,6.28],(155,6))
        self.puff=rng.normal(size=(36,3))
        self.spd=norm(rng.normal(size=(100,3)))*rng.uniform(3.,29.,(100,1))
        self.sizes=rng.uniform(.081,.46,(100,1))
        self.sides=norm(rng.normal(size=(100,3)))
        self.debris=np.array([box(1,1,.45,1),box(2,1,1.15,1),disc(.52,.55,s=1,n=12),box(2,2,.61,1),box(1,2,.42,0),disc(.42,.47,n=10)])
        self.tube=disc(.125,1.,n=12)
        self.core=disc(.069,1.,n=8)
    def puff_at(self,p,size,col,alpha=1.,kind=1,age=0.,rot=0.,h=None):
        self.fx.append((*p,size,*col,alpha,h if h!=None else size,kind,age,rot))
    def burst_at(self,batch,lights,dt,p,k,kind,seed):
        stop=[1.26,.91,3.62,2.87][kind]
        if dt>=stop or dt<0.:return
        rnd=np.random.default_rng(seed+1674)
        spray=self.puff_at
        # local spheres rolling back from each impact
        if kind==0:
            for j in range(14):
                a=j*2*pi/14+.28*dt
                rad=k*(2.35+5.*dt)
                q=p+V(cos(a)*rad,sin(a)*rad,.21+dt*rnd.uniform(.6,2.2)*k)
                w=k*rnd.uniform(1.32,2.76)*(1.+dt*.76)
                spray(q,w,(.93,1.26,1.58),.58*(1-dt/stop),2,dt,.18*cos(j),w*.63)
        else:
            power=math.exp(-6.2*dt)
            if dt<.81:
                l=481. if kind>1 else 166.
                lights.append((*(p+k*Z*1.41),l*k*k*power))
                spray(p+Z*k,k*(9.+4.*dt),(11.,3.66,.67),power,1)
                spray(p+Z*k,k*(18.+5.*dt),(9.,2.24,.42),power,1,0,0,k*1.5)
            if kind>1:
                for j in range(16):
                    v=self.puff[j]
                    age=dt-(j%7)*.026
                    if age<=0:continue
                    s=1.-math.exp(-age*5.)
                    q=p+k*(v*V(1.89,1.89,1.74)*s+V(1.83*age**1.46,0,1.34*s+age*(4.71+v[2]*.48)))
                    if kind==3:q+=V(-5.*dt,-dt,0)
                    w=k*(1.65+.52*(j%4)+age*1.04)*s
                    heat=(1.21-j*.020)*max(0.,1.-age*(1.4 if kind==3 else 1.61))-.133*age
                    alpha=.78*(1-float(e(age,.32,stop-.38)))
                    spray(q,w,(.52,.55,.61),alpha,3,heat,j*1.77+.31*age,w*1.21)
            if kind==1 or (kind==2 and dt<1.55):
                for j in range(7):
                    v=self.puff[j]
                    q=p+(v*dt*4.15+Z*dt*3.11)*k
                    w=k*(1.38+dt*1.66)
                    a=.56*(1.-float(e(dt,.18,1.4 if kind==2 else .67)))
                    if kind==1:
                        spray(q,w,(.51,.53,.67),a,3,.26-dt,j*1.378)
                    else:
                        spray(q,w*1.92,(1.03,1.34,1.69),a,2,dt,j*1.33,w*.84)
        # ejected bricks and trans-orange embers
        if dt>=1.75 or k<.12:return
        n=[30,54,72,100][kind]
        v=np.roll(self.spd,seed,axis=0)[:n].copy()
        if kind in (0,2):v[:,2]=abs(v[:,2])+.67
        if kind==0:v*=.51
        ang=self.sides[:n]
        q=p+(v*dt-Z*15*dt*dt)*k
        size=self.sizes[:n].copy()*k*(.59 if kind==0 else 1.)
        hot=kind!=0
        color=np.zeros((n,4))
        color[:,:3]=ice if kind!=3 else steel
        if hot:
            color[:int(n*.62),:3]=fire
            color[:int(n*.62),3]=max(0.,24*(1.-dt/.89))
            size[:int(n*.62)]*=.43
        r=rotations(ang,v[:,0]*.8*dt)*size[:,:,None]
        mask=q[:,2]>.17
        ids=self.debris[np.arange(n)%6]
        batch.append((ids[mask],q[mask],r[mask],color[mask]))
        if hot and dt<.61:
            v=v[:30]*k
            sp=q[:30]+v*.44*dt
            vel=norm(v)
            sp=sp-Z*4*dt**2
            rots=np.stack([norm(np.cross(vel,Y))*.72,norm(np.cross(vel,X))*.72,v*rnd.uniform(.042,.165,(30,1))*(.9-dt)],axis=2)
            ok=sp[:,2]>.24
            batch.append((np.full(sum(ok),self.core),sp[ok],rots[ok],np.tile([1.,.41,.062,11.*(1-dt/.67)],(sum(ok),1))))
    def prepare(self,batch,lights,t):
        self.fx=[]
        for j,(at,p,k,kind) in enumerate(bursts):
            if 0<=t-at<3.69:self.burst_at(batch,lights,t-at,p,k,kind,j)
        for j,(at,p,q,dur,kind) in enumerate(rays):
            if not 0<=t-at<dur+.051:continue
            f=(t-at)/dur
            a=mix(p,q,max(0.,f-.247));b=mix(p,q,min(f,1.))
            if f>1.24:continue
            direction=norm(q-p)
            x=norm(np.cross(direction,Z));y=np.cross(direction,x)
            w=[1.96,1.12,1.34][kind]
            r=np.stack([x*w,y*w,direction*max(.1,np.linalg.norm(b-a))],axis=1)
            col=[(1.,.008,.012),(1.,.099,.008),(.038,1.,.21)][kind]
            core=[(1.,.22,.178),(1.,.24,.08),(.25,1.,.49)][kind]
            batch.append((np.array([self.tube,self.core]),np.stack([(a+b)*.5,(a+b)*.5]),np.stack([r,r]),np.array([(*col,38.),(*core,69.)])))
            for v in (a,(a+b)*.5,b):self.puff_at(v,1.55*w,col,1.,1)
            flash=math.exp(-(t-at)*23.)
            self.puff_at(p,w*3.2,core,9.*flash,1)
            self.puff_at(p,w*5.4,core,5*flash,1,0,0,.55*w)
            lights.append((*p,47.*w*flash))
            lights.append((*b,17.*w))
        if 21.5<=t<TURN:
            for path in (runner,wing):
                pos,m=pose(path,t)
                k=.61
                for s in (-1,1):
                    p=pos+m@V(-6.91,6.4*s,-.61)*k
                    self.puff_at(p,1.31,(.062,.52,1.),1.89,1)
                    self.puff_at(p-m[:,0]*.87,.81,(.084,.46,1.),.93,1)
    def draw(self,r,t,vp,eye,fw,rt,u):
        st=[]
        for p,v,w,radius,a in self.snow:
            diff=(p+v*t-eye+radius)%(2*radius)-radius
            z=diff@fw
            mask=(z>1.)&(z<radius)&(np.abs(diff@rt)<z+.21)&(np.abs(diff@u)<z*.5+.19)
            wn=w[mask]
            wn[:,:3]=eye+diff[mask]
            wn[:,7]=a[mask]*np.maximum(0.,1.-np.linalg.norm(diff[mask],axis=1)/radius)*float(e(t+LEAD,.18,1.13))
            st.append(wn)
        for j,(x,y,z,w,a,h) in enumerate(self.mist):
            pos=V((x+t*4.7-eye[0]+80)%160+eye[0]-80,y,z)
            if (pos-eye)@fw<4:continue
            self.puff_at(pos,w,(.97,1.28,1.62),a*(1.-abs(pos[0]-eye[0])/80),2,t+h,.047*cos(h),w*.11)
        if self.fx:
            fx=np.array(self.fx,dtype='f4')
            depth=(fx[:,:3]-eye)@fw
            fx=fx[np.argsort(-depth)]
            st.insert(0,fx)
        data=np.concatenate(st)
        self.stream.write(data)
        pr=self.pr
        pr['vp'].write(vp.T.astype('f4').tobytes())
        pr['rt']=tuple(rt);pr['up']=tuple(u)
        pr['now']=float(t);pr['size']=r.sz
        r.lut.use(0);pr['lut']=0;r.zbuf.use(1);pr['depth']=1
        self.ctx.enable_only(gl.BLEND)
        self.ctx.blend_func=gl.ONE,gl.ONE_MINUS_SRC_ALPHA,gl.ZERO,gl.ONE
        self.vao.render(mode=gl.TRIANGLE_STRIP,vertices=4,instances=len(data))
