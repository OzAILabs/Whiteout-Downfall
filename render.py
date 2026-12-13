"""Whiteout | original animation renderer. Run from this folder with Python."""
from action import *
from weather import Storm
from fracture import Breakup
import moderngl as gl
from pathlib import Path
import subprocess, argparse, os,shutil, sys

def src(fn,tag):
    return Path(fn+'.glsl').read_text().replace('#version 430','#version 430\n#define '+tag,1)
def setmat(prog,key,val):
    prog[key].write(np.asarray(val.T,dtype='f4').tobytes())
def matrix(eye,fwd,right,up,near,far):
    m=np.stack((right/(right@right),up/(up@up),(near+far)/(far-near)*fwd,fwd))
    vp=np.column_stack([m,-m@eye])
    vp[2,3]-=2*far*near/(far-near)
    return vp
def halton(n,base):
    out=0.;q=1.
    while n>0:
        n,r=divmod(n,base);q/=base;out+=q*r
    return out
class Renderer:
    def __init__(self,width,height,shadow=3072):
        self.sz=width,height
        self.aspect=width/height
        self.ctx=c=gl.create_standalone_context(require=430)
        print(c.info['GL_RENDERER'],self.sz,flush=True)
        self.w=walker()
        self.w.anim=buildtimes(self.w)
        self.ice=icefield()
        self.setup_scene()
        self.ss=shadow
        v,idx=mountains()
        self.land=c.buffer(v);self.land_i=c.buffer(idx)
        self.mesh=c.buffer(np.concatenate(meshlib));self.inst=c.buffer(reserve=64*40000,dynamic=True)
        self.icmd=c.buffer(reserve=len(meshlib)*5*4,dynamic=True)
        sizes=np.array([len(x) for x in meshlib])
        self.base=np.column_stack((sizes,np.zeros_like(sizes),np.cumsum(sizes)-sizes,np.zeros_like(sizes),np.zeros_like(sizes))).astype('i4')
        self.geom=[]
        for passname in ['SHADOW','BUFFER']:
            line=[]
            for kind in ['SHAPE','LAND']:
                pr=c.program(vertex_shader=src("surface",kind),fragment_shader=src('surface',passname))
                if kind=='SHAPE':
                    vao=c.vertex_array(pr,[(self.mesh,'3f 3f 1f','p','n','occ'),(self.inst,'4f 4f 4f 4f /i','row0','row1','row2','paint')],skip_errors=True)
                else:
                    vao=c.vertex_array(pr,[(self.land,'3f 3f','p','n')],self.land_i,skip_errors=True)
                line.append((pr,vao))
            self.geom.append(line)
        self.screen={}
        for tag in ['SHADE','ADD','DOWN','PRINT']:
            pr=c.program(vertex_shader=src('surface','SCREEN'),fragment_shader=src('surface' if tag=='SHADE' else 'finish',tag))
            self.screen[tag]=(pr,c.vertex_array(pr,[]))
        self.sunmap=c.depth_texture([shadow]*2);self.sunmap.compare_func='<='
        self.sunmap.repeat_x=self.sunmap.repeat_y=False
        self.shadowbuf=c.framebuffer([],depth_attachment=self.sunmap)
        self.zbuf=c.depth_texture(self.sz);self.zbuf.compare_func=''
        self.zbuf.filter=(gl.NEAREST,gl.NEAREST);self.zbuf.repeat_x=self.zbuf.repeat_y=False
        def target(w,h,fmt='f2'):
            tex=c.texture((w,h),4,dtype=fmt);tex.repeat_x=tex.repeat_y=False
            return tex
        self.albedo=target(*self.sz);self.normals=target(*self.sz)
        self.gbuf=c.framebuffer([self.albedo,self.normals],depth_attachment=self.zbuf)
        self.frame,self.acc,self.out=[c.framebuffer([target(width,height,fmt)]) for fmt in ['f2','f2','f1']]
        self.down=[c.framebuffer([target(width//(2**k),height//(2**k))]) for k in range(1,7)]
        self.lut=c.texture((512,512),1,np.random.default_rng(83).integers(0,256,(512,512),dtype='u1'))
        self.lut.repeat_x=self.lut.repeat_y=True
        self.noise=0.
    def setup_scene(self):
        self.storm=Storm(self.ctx)
        self.winch=mount();self.claw=anchor();self.spindles=spindles()
        self.damage=Breakup(self.w)
        self.red=speeder();self.gold=speeder(amber);self.fighter=fighter()
    def assemble(self,t):
        batch=[(self.ice.ids,self.ice.pos,self.ice.rot,self.ice.col)]
        if t<16.8:batch.append(animate_build(self.w,t+LEAD))
        elif t<RUPTURE:batch.append(stride(self.w,t))
        lights=[]
        if t>17.11:
            lights.append((*headpt(t,(26.54,0,31.74)),power(t)*2.7))
        self.extra(batch,lights,t)
        if t>=RUPTURE:batch.append(self.damage.model(t,self.storm))
        ids,p,rot,col=[np.concatenate(k) for k in zip(*batch)]
        order=np.argsort(ids,kind='stable')
        values=np.empty((len(ids),4,4),np.float32);values[:,:3,:3]=rot;values[:,:3,3]=p;values[:,3,:]=col
        self.inst.write(values[order])
        cmd=self.base.copy()
        cmd[:,1]=np.bincount(ids,minlength=len(cmd));cmd[1:,3]=np.cumsum(cmd[:-1,1])
        sub=cmd[cmd[:,1]!=0];self.icmd.write(sub)
        self.ndraw=len(sub)
        self.lights=np.zeros((16,4),'f4');self.nlight=min(len(lights),16)
        if len(lights):self.lights[:self.nlight]=lights[:16]
    def extra(self,batch,lights,t):
        self.storm.prepare(batch,lights,t)
        if t>=TURN:scene_extras(self,batch,lights,t)
        elif t>=21.5:
            batch.append(fly(self.red,runner,t,.61))
            batch.append(fly(self.gold,wing,t,.61))
            if t<27.5 or 33<=t<39.5:batch.append(fly(self.fighter,bandit,t,.77,True))
    def geometry(self,index,mat):
        for j,(pr,vao) in enumerate(self.geom[index]):
            setmat(pr,'vp',mat)
            if j==0:vao.render_indirect(self.icmd,count=self.ndraw)
            elif index:vao.render()
    def full(self,tag,tgt,tex,**uniforms):
        pr,vao=self.screen[tag]
        for i,(k,v) in enumerate(tex.items()):
            v.use(i);pr[k]=i
        for key,value in uniforms.items():
            if key not in pr:continue
            if isinstance(value,np.ndarray) and value.ndim==2:
                if value.shape==(4,4):setmat(pr,key,value)
                else:pr[key].write(value)
            elif isinstance(value,np.ndarray):pr[key]=tuple(float(s) for s in value)
            else:pr[key]=value
        tgt.use()
        vao.render(vertices=3)
    def particles(self,t,vp,eye,fw,r,u):self.storm.draw(self,t,vp,eye,fw,norm(r),norm(u))
    def draw(self,t,j,samples):
        c=self.ctx
        eye,aim,fov,roll,iris,focus=camera(t)
        fw=norm(aim-eye);rt=norm(np.cross(fw,Z));u=np.cross(rt,fw)
        theta=math.tan(radians(fov/2));right=theta*(rt*cos(roll)-u*sin(roll));up=theta*(u*cos(roll)+rt*sin(roll))/self.aspect
        near=.17;far=850.
        vp=matrix(eye,fw,right,up,near,far)
        if samples>1:
            jitter=(np.array([halton(j+1,2),halton(j+1,3)])-.5)*2./self.sz
            vp[:2]+=jitter[:,None]*vp[3]
            fw=fw-right*jitter[0]-up*jitter[1]
        self.assemble(t)
        scale=25. if t<4.19-LEAD else 53. if t<9.5-LEAD or (12.94<=t<18.5) else 94.
        center=(eye+aim)*.5 if t<4.19-LEAD else aim*.78+eye*.22
        su=norm(np.cross(SUN,Z))
        sm=np.eye(4)
        sm[:3,:3]=np.stack([su*(2/scale),np.cross(su,SUN)*(2/scale),-SUN*.009])
        sm[:3,3]=-sm[:3,:3]@center
        sm[:2,3]=np.round(sm[:2,3]*self.ss/2.)*2/self.ss
        self.shadowbuf.use();self.shadowbuf.clear(depth=1)
        c.enable_only(gl.DEPTH_TEST|gl.CULL_FACE)
        self.geometry(0,sm)
        self.gbuf.use();self.gbuf.clear(depth=1)
        self.geometry(1,vp)
        c.enable_only(0)
        self.full('SHADE',self.frame,dict(albedo=self.albedo,normals=self.normals,zbuf=self.zbuf,lut=self.lut,sunmap=self.sunmap),sm=sm,shadowScale=scale/82.*3072./self.ss,eye=eye,fwd=fw,right=right,up=up,sun=SUN,time=float(t),nearZ=near,farZ=far,size=self.sz,phase=(.618*j)%1,nlight=self.nlight,lights=self.lights)
        self.particles(t,vp,eye,fw,right,up)
        c.enable_only(gl.BLEND);c.blend_func=gl.ONE,gl.ONE
        self.full('ADD',self.acc,dict(src=self.frame.color_attachments[0]),weight=1./samples)
        c.enable_only(0)
        return iris,(focus if focus!=None else np.linalg.norm(eye-aim))
    def get(self,t,samples=1,shutter=0.014):
        self.acc.use();self.acc.clear()
        for j in range(samples):
            ts=t+((j+.5)/samples-.5)*shutter
            if any(min(t,ts)<cut<=max(t,ts) for cut in [4.19,7.12,9.5,11.44,13.53,15.5,16.72,18.64,20.94]+[LEAD+x for x in CUTS+[18.5]]):ts=t
            iris,focus=self.draw(ts-LEAD,j,samples)
        textures={'src':self.acc.color_attachments[0],'lut':self.lut}
        inp=textures['src']
        for i,out in enumerate(self.down):
            self.full('DOWN',out,dict(src=inp),dx=(1.2/inp.width,1.2/inp.height))
            inp=textures['b'+str(i+1)]=out.color_attachments[0]
        self.full('PRINT',self.out,textures,size=self.sz,iris=float(iris),focal=float(focus),grain=float(t*.732%1),fade=float(e(t,0,.46)*e(t,END,END-1.12)),exposure=.688)
        return self.out.read(components=3,alignment=1)
    def get_array(self,t,samples):
        return np.frombuffer(self.get(t,samples),np.uint8).reshape(self.sz[1],self.sz[0],3)[::-1,:,::-1]
def run():
    parser=argparse.ArgumentParser()
    parser.add_argument('--width',type=int,default=960)
    parser.add_argument('--ss',type=int,default=3072)
    parser.add_argument('--samples',type=int,default=3)
    parser.add_argument('--fps',type=int,default=24)
    parser.add_argument('--start',type=float,default=0)
    parser.add_argument('--end',type=float,default=END)
    parser.add_argument('--preview',nargs='+',type=float)
    parser.add_argument('--out',default='render.mp4')
    parser.add_argument('--test',action='store_true')
    args=parser.parse_args()
    w=args.width;h=round(w*9/42)*2
    r=Renderer(w,h,args.ss);s=args.samples
    if args.preview:
        Path('look').mkdir(exist_ok=True)
        for t in args.preview:
            a=time.time()
            frame=r.get_array(t,s)
            cv2.imwrite('look/%05.2f.png'%t,frame)
            print(t,'%.3fs'%(time.time()-a),flush=True)
        return
    if args.test:
        for t in [1.3,9.2,16.,24.,34.,38.,41.]:
            a=time.time()
            for j in range(6):r.get(t+j/24.,s)
            print(t,'%.3f s per frame'%((time.time()-a)/6),flush=True)
        return
    fps=args.fps
    command=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-s',str(w)+'x'+str(h),'-pix_fmt','rgb24','-r',str(fps),'-i','-','-vf','vflip,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:v','libx264','-threads','10','-preset','fast','-crf','14','-movflags','+faststart',args.out]
    proc=subprocess.Popen(command,stdin=subprocess.PIPE)
    a=time.time()
    for i in range(round(args.start*fps),round(args.end*fps)):
        t=i/fps
        proc.stdin.write(r.get(t,s,.40/fps))
        if i%fps==fps-1:print('%.2f / %.2f   %.1fs elapsed'%(t,args.end,time.time()-a),flush=True)
    proc.stdin.close()
    if proc.wait():raise RuntimeError('FFmpeg failed')
if __name__=='__main__':run()
