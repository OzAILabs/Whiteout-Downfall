"""The Frozen Pass. Film times in seconds at 30 fps. Run from the repository root."""
from pathlib import Path
import os, math, sys, argparse, subprocess, time
import numpy as np, cv2, moderngl as gl
from PIL import ImageFont, ImageDraw, Image
from bricks import box,meshlib,rx,ry,rz,V,e
from staging import rotations,norm
from render import Renderer
from math import pi
DURATION=44
FPS=30
STORY=[
    ["On the ice world of KESTRA,",
     "the last Rebel transport waits",
     "for a convoy still crossing the",
     "frozen pass."],
    ["Under the snow, thousands of",
     "Imperial bricks begin to stir.",
     "At dawn they will lock together",
     "to form a single AT-AT."],
    ["Two rescue pilots turn back.",
     "For years their tow cables have",
     "lifted ships from the ice. Now",
     "they must bring down a giant...."]
]
# The logo is a stud grid. Each occupied rectangle becomes an independent mesh instance.
def headline():
    glyphs=[]
    for char,width in zip("WHITEOUT",[17,11,4,12,10,12,12,12]):
        a=np.zeros((12,width),bool)
        if char=='W':
            a[:10,:4]=a[:10,-4:]=1;a[3:11,7:10]=1
            a[9:,1:-1]=1;a[11,[1,7,8,9,-2]]=0;a[10,8]=0
        if char=='H':
            a[:,:4]=a[:,-4:]=1;a[4:8,:]=1
        if char=='I':a[:]=1
        if char=='T':
            a[:4]=1;a[:,4:8]=1

        if char=='E':
            a[:,:4]=1;a[:3]=1;a[9:]=1;a[5:7,:-1]=1
        if char in 'OU':
            a[:,:4]=a[:,-4:]=1;a[9:]=1
            if char=='O':a[:3]=1
            for i in range(2):
                a[-1-i,:2-i]=a[-1-i,width-2+i:]=0
                if char=='O':a[i,:2-i]=a[i,width-2+i:]=0
        glyphs.append(a)
    a=np.zeros((12,sum(x.shape[1] for x in glyphs)+7),bool)
    x=0
    for g in glyphs:
        a[:,x:x+g.shape[1]]=g;x+=g.shape[1]+1
    return a
SMALL={
'D':['11110','11011','11011','11011','11011','11011','11110'],
'O':['01110','11011','11011','11011','11011','11011','01110'],
'W':['1100011','1100011','1100011','1101011','1101011','1111111','0110110'],
'N':['110011','111011','111011','111111','110111','110111','110011'],
'F':['11111','11000','11000','11110','11000','11000','11000'],
'A':['01110','11011','11011','11011','11111','11011','11011'],
'L':['11000','11000','11000','11000','11000','11000','11111']}
def titleparts():
    rng=np.random.default_rng(428)
    parts=[]
    def tile(grid,scale,dy,accent):
        H,W=grid.shape
        for y,x in np.argwhere(grid):
            if not grid[y,x]:continue
            dims=[(4,2),(2,4),(3,2),(2,3),(2,2),(4,1),(1,4),(3,1),(2,1),(1,2),(1,1)]
            if rng.random()<.5:dims=[(b,a) for a,b in dims]
            for w,h in dims:
                if x+w<=W and y+h<=H and grid[y:y+h,x:x+w].all():break
            grid[y:y+h,x:x+w]=0
            parts.append((box(w,h,1.12,1,fine=True),[(x+(w-W)*.5)*scale,dy-(y+h*.5)*scale,0],scale,accent))
    tile(headline(),1,10.64,0.)
    sub=np.array([list('00'.join(SMALL[c][j] for c in "DOWNFALL")) for j in range(7)])=='1'
    tile(sub,.865,-3.74,1.)
    for s in [-1,1]:
        for j in range(3):
            parts.append((box(5,1,.86,1,fine=True),[s*(29.5+j*5),-6.78,0],1.,.85))
    return parts
def atlas(fontfile):
    # Render type at high resolution in the local plane of the crawl.
    W=4096
    lines=[]
    def font(size):return ImageFont.truetype(str(fontfile),size)
    regular=font(257)
    big=font(403)
    def line(s,y,f,frac,justify=False,stroke=4):
        words=s.split(' ')
        step=f.size*.038
        def measure(s):return sum(f.getlength(c)+step for c in s)-step
        gap=measure(' ')+step*2
        width=sum(measure(w) for w in words)
        target=W*frac
        if justify:gap=max(gap,(target-width)/(len(words)-1))
        full=width+gap*(len(words)-1)
        length=target if justify else min(full,target)
        left=0 if justify or frac==1 else (W-length)*.5
        if not justify and frac==1: length=full*min(1.,W/full)
        img=Image.new('L',(round(full)+40,round(f.size*1.26)))
        draw=ImageDraw.Draw(img)
        x=20
        for word in words:
            for c in word:
                draw.text((x,f.size*.86),c,font=f,anchor="ls",fill=255,stroke_width=stroke,stroke_fill=255)
                x+=f.getlength(c)+step
            x+=gap-step
        ink=np.asarray(img)[:,10:-10]
        lines.append((cv2.resize(ink,(round(length),ink.shape[0]),interpolation=cv2.INTER_AREA),int(left),y))
    line('Episode I',0,font(300),.53)
    line('THE FROZEN PASS',1.22,big,.95,stroke=9)
    y=3.18
    for paragraph in STORY:
        for i,words in enumerate(paragraph):
            line(words,y,regular,1.,i<len(paragraph)-1)
            y+=1
        y+=.73
    img=np.zeros((int((y+.2)*460),W),np.uint8)
    for a,x,r in lines:
        yy=int(r*460)
        img[yy:yy+len(a),x:x+a.shape[1]]=a
    return img
def typeface():
    paths=[os.environ.get('WHITEOUT_FONT',''),'C:/Windows/Fonts/framd.ttf','C:/Windows/Fonts/arialbd.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf']
    return next(Path(p) for p in paths if p and Path(p).is_file())
def program(name,stage):
    return Path(name+'.glsl').read_text().replace('#version 430','#version 430\n#define '+stage,1)
class CloudEntry(Renderer):
    def full(self,tag,tgt,tex,**options):
        if tag=='PRINT' and self.sec<1.:options['fade']=1.
        super().full(tag,tgt,tex,**options)
    def film(self,t,samples):
        self.sec=t
        frame=self.get(t,samples,.40/FPS)
        if t<.63:
            pixels=np.frombuffer(frame,np.uint8).reshape(-1,3)
            visible=e(t,-.03,.63)
            frame=np.rint(pixels*visible+np.array([246,249,252])*(1.-visible)).astype('u1').tobytes()
        return frame

class Opening:
    def __init__(self,w,h,base=False):
        self.w=w;self.h=h
        self.main=CloudEntry(w,h,5120 if w>1920 else 3072) if base else None
        c=self.c=self.main.ctx if base else gl.create_standalone_context(require=430)
        self.screen={}
        for name in ['SPACE','PRINT','ACCUM']:
            pr=c.program(vertex_shader=program('orbit','QUAD'),fragment_shader=program('orbit',name))
            self.screen[name]=(pr,c.vertex_array(pr,[]))
        f=typeface()
        a=atlas(f)
        print('Crawl',f.name,a.shape,flush=True)
        self.type=c.texture((a.shape[1],a.shape[0]),1,a.tobytes())
        self.type.repeat_x=self.type.repeat_y=False
        self.type.build_mipmaps()
        rng=np.random.default_rng(90)
        self.noise=c.texture3d((128,128,128),1,rng.integers(0,256,(128,128,128),dtype='u1'))
        self.noise.build_mipmaps()
        self.noise.repeat_x=self.noise.repeat_y=self.noise.repeat_z=True
        parts=titleparts()
        ids,p,s,accent=map(np.array,zip(*parts))
        self.order=ids.argsort()
        self.p=p;self.s=s;self.accent=accent
        n=len(ids)
        print('Title pieces',n,flush=True)
        self.delay=rng.uniform(.12,.61,n)+np.abs(p[:,0])*.005+accent*.34
        self.disp=np.column_stack([p[:,:2]*.71+rng.normal(size=(n,2))*[19,15],rng.uniform(28,98,n)])
        self.spin=norm(rng.normal(size=(n,3)))
        self.angles=rng.uniform(-5,5,n)
        self.tone=rng.uniform(.92,1.036,n)
        self.pr=c.program(vertex_shader=program('orbit','BRICK'),fragment_shader=program('orbit','PLASTIC'))
        self.V=c.buffer(np.concatenate([meshlib[k] for k in np.unique(ids)]))
        self.B=c.buffer(reserve=n*64,dynamic=True)
        counts=np.array([len(meshlib[k]) for k in np.unique(ids)])
        _,reps=np.unique(ids,return_counts=True)
        self.cmd=c.buffer(np.column_stack((counts,reps,np.cumsum(counts)-counts,np.cumsum(reps)-reps,np.zeros_like(reps))).astype('i4'))
        self.vao=c.vertex_array(self.pr,[(self.V,'3f 3f 1f','p','n','occ'),(self.B,'4f 4f 4f 4f /i','r0','r1','r2','gold')])
        def buffer(depth=False,fmt='f2'):
            tex=c.texture((w,h),4,dtype=fmt);tex.repeat_x=tex.repeat_y=False
            return c.framebuffer([tex],c.depth_renderbuffer((w,h)) if depth else None)
        self.logo=buffer(True);self.avg=buffer();self.out=buffer(False,'f1')
    def screenpass(self,name,target,textures,**kwargs):
        pr,v=self.screen[name]
        target.use()
        for j,(key,tex) in enumerate(textures.items()):
            if key in pr:tex.use(j);pr[key]=j
        for key,val in kwargs.items():
            if key in pr:pr[key]=val
        v.render(vertices=3)
    def assemble(self,t,j,samples):
        c=self.c
        self.logo.use();self.logo.clear(depth=1.)
        c.enable_only(gl.DEPTH_TEST|gl.CULL_FACE)
        x=1.-np.clip((t-self.delay)/1.05,0.,1.)
        p=self.p+self.disp*x[:,None]**2.13
        R=rotations(self.spin,self.angles*x*x*(3.-2.*x))*self.s[:,None,None]
        v=np.empty((len(x),4,4),'f4')
        v[:,:3,:3]=R;v[:,:3,3]=p
        v[:,3,:]=np.column_stack([self.tone,self.accent,1.-x,np.zeros_like(x)])
        self.B.write(v[self.order])
        self.pr['t']=float(t)
        self.pr['aspect']=self.w/self.h
        self.pr['jitter']=(((j*.754877666)%1-.5)*2/self.w,((j*.569840291)%1-.5)*2/self.h)
        self.vao.render_indirect(self.cmd)
        c.enable_only(gl.BLEND);c.blend_func=gl.ONE,gl.ONE
        self.screenpass('ACCUM',self.avg,{'tex':self.logo.color_attachments[0]},samples=float(samples))
        c.enable_only(0)
    def frame(self,t,samples=8):
        if t>=DURATION:return self.main.film(t-DURATION,samples)
        c=self.c;c.enable_only(0)
        self.avg.use();self.avg.clear()
        if t<8.4:
            for j in range(samples):self.assemble(t+((j+.5)/samples-.5)*.013,j,samples)
            self.avg.color_attachments[0].build_mipmaps()
        self.screenpass('SPACE',self.logo,dict(letters=self.type,cloud=self.noise,logo=self.avg.color_attachments[0]),t=float(t),size=(self.w,self.h))
        self.logo.color_attachments[0].build_mipmaps()
        self.screenpass('PRINT',self.out,dict(img=self.logo.color_attachments[0]),t=float(t),size=(self.w,self.h))
        return self.out.read(components=3,alignment=1)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--full',action='store_true',help='continue through the battle')
    ap.add_argument('--width',type=int,default=1260)
    ap.add_argument('--samples',type=int,default=8)
    ap.add_argument('--preview',nargs='+',type=float)
    ap.add_argument('--out',default='look/Prologue.mp4')
    args=ap.parse_args()
    Path('look').mkdir(exist_ok=True)
    w=args.width;h=round(w*9/42)*2
    a=Opening(w,h,args.full or (args.preview and max(args.preview)>=DURATION))
    if args.preview:
        for t in args.preview:
            q=np.frombuffer(a.frame(t,args.samples),np.uint8).reshape(h,w,3)[::-1,:,::-1]
            cv2.imwrite('look/sky-%05.2f.png'%t,q)
    else:
        proc=subprocess.Popen(['ffmpeg','-nostdin','-loglevel','error','-y','-f','rawvideo','-s',f'{w}x{h}','-pix_fmt','rgb24','-r','30','-i','-','-vf','vflip,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:v','libx264','-threads','10','-preset','fast','-crf','14','-movflags','+faststart',args.out],stdin=subprocess.PIPE)
        start=time.time()
        for i in range((DURATION+(73 if args.full else 0))*FPS):
            proc.stdin.write(a.frame(i/FPS,args.samples))
            if i%60==59:print((i+1)/FPS,'s',round(time.time()-start,2),flush=True)
        proc.stdin.close()
        if proc.wait():raise RuntimeError('Encoder failed')
