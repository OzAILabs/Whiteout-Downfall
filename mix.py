"""Whiteout | synchronized effects and final mix."""
from soundstage import *
from action import (bursts,rays,camera,runner,wing,bandit,BREAK)
from staging import walker,buildtimes
def locate(t,p):
    eye,aim,fov,_,_,_=camera(t)
    fw=aim-eye;fw/=np.linalg.norm(fw)
    rt=np.cross(fw,[0.,0.,1.]);rt/=np.linalg.norm(rt)
    delta=p-eye;d=np.linalg.norm(delta)
    return np.clip((delta@rt)/max(3.,delta@fw)*1.16,-.84,.84),min(1.,(26./max(d,.1))**.67)

def snaplock(bus,at,pitch,vol,pan=0,subtle=False):
    # Paired transients, short ABS resonances, muted low body
    t=tt(.089)
    z=noise(t,1600,11400)
    s=1.7*z*np.exp(-t*421)+.67*noise(t,410,5160)*np.exp(-t*283)
    for f,d,a in [(960,288,.48),(1730,349,.61),(3130,373,.83),(3977,361,.42),(5529,488,.24)]:
        s+=a*np.sin((f*pitch)*TAU*t*uni(.93,1.09)+.15)*np.exp(-d*t)
    f=uni(130,236)*pitch
    s+=.32*np.sin(TAU*f*t)*np.exp(-t*102)
    s=np.tanh(s)
    bus.add(at-.0076,s*.49,vol,pan)
    bus.add(at,s,vol,pan)
    if not subtle:
        low=osc(63+76*np.exp(-43*t))*np.exp(-28*t)
        bus.add(at-.002,low,vol*.45,pan*.48)
        bus.add(at+.0176,s*.17,vol,pan)
def swoop(bus,at,dur,vol,pan=0,up=False):
    t=tt(dur)
    u=t/dur
    bend=(.18+.87*(u if up else 1.-u)**1.57)
    deep=noise(t,80,530)
    mid=noise(t,430,2430)
    wind=noise(t,2400,12000)
    a=(.51*deep+mid*bend*.19+wind*bend*.142)
    a+=osc(165*bend+38)*.43
    env=np.sin(pi*u)**1.07
    bus.add(at-dur*.64,a*env,vol,pan*(1.-1.9*u))
def rumble(bus,at,vol,pan=0,dur=1.74):
    t=tt(dur);x=t/dur
    hit=osc(32+26*np.exp(-14*t)+119*np.exp(-101*t))
    r=noise(t,25,123)*.48+noise(t,130,209)*.14
    s=(hit*.91+r)*np.exp(-x*4.7)
    bus.add(at,np.tanh(s)*ramp(t,0,.003)*ramp(x,1,.91),vol,pan*.45)
def impact(bus,at,vol,pan,main=False):
    # Vary the shock and fluttering debris separately
    d=2.31 if main else 1.46
    t=tt(d)
    rumble(bus,at+.006,vol*.96,pan,d)
    for j in range(2):
        sub=noise(t,53,224)*.69+noise(t,224,780)*.26
        hi=noise(t,930,5610)*.29+noise(t,3800,12600)*.16
        env=np.exp(-t*(3.77 if main else 6.62))+.28*np.exp(-t*23.)
        crackle=np.abs(noise(t,11,94))
        a=.56*sub+hi*(.19+np.exp(-17.*t))
        a=np.tanh(a*1.74)*(.72+.49*crackle)*env
        bus.add(at+uni(.001,.016),a*ramp(t,0,.002),vol*.63,pan*.61+(-1)**j*.32)
    for i in range(9 if main else 6):
        snaplock(bus,at+uni(.041,.73),uni(.43,1.08),vol*uni(.12,.27),uni(-.94,.94),True)
def foot(bus,at,vol,pan):
    rumble(bus,at,vol,pan,1.92)
    t=tt(1.02)
    gravel=noise(t,115,858)*.43+noise(t,1903,4821)*.19
    s=np.tanh(gravel)*np.exp(-t*6.42)*(.92+.49*noise(t,17,132))
    for r in (79,133,218,354,521):
        s+=np.sin(TAU*r*t)*.2*np.exp(-t*uni(8,21))
    bus.add(at,s*ramp(t,0,.003),vol*.81,pan)
    for j in range(5):
        snaplock(bus,at+uni(.004,.134),uni(.27,.57),vol*uni(.18,.44),pan)
def servo(bus,at,d,vol,pan):
    t=tt(d);u=t/d
    motor=uni(88,133)*(1.+.12*np.sin(u*3.8))*(.46+.54*ramp(u,0,.17)*ramp(u,1,.63))
    motor+=1.8*np.sin(t*47.84)
    p=np.cumsum(motor)*TAU/FS
    r=.28*np.sin(2*p+.41*np.sin(.25*p))+.23*np.sin(5.03*p)+.18*np.sin(8.02*p)+.07*np.sin(11.*p)
    air=noise(t,2771,8670)*.11+noise(t,423,1670)*.145
    jet=ramp(u,.31,.73)
    env=ramp(u,.0,.16)*ramp(u,1.,.86)
    s=(r+air*(1+jet)+.43*np.sin(.56*p))*(.77+.14*np.sin(p*.36))*env
    bus.add(at,s,vol,pan)
    snaplock(bus,at+.016,.29,vol*.88,pan)
    snaplock(bus,at+d-.1,.44,vol*.71,pan)
def zap(bus,at,type,vol,pan,pan2):
    # Swept FM and a sharp hollow snap, different registers per squadron
    t=tt(.44)
    a=[.54,1.4,1.04][type]*uni(.91,1.11)
    pitch=a*(274.+1296.*np.exp(-t*[18.5,13.,14.1][type])+1290.*np.exp(-t*64))
    p=np.cumsum(pitch)*TAU/FS
    x=1.06*np.sin(p+.31*np.sin(.538*p))+.31*np.sin(2.01*p)
    x+=.25*np.sin(.504*p+.45*np.sin(p*2.05))+.25*np.sin(p*1.028)
    x+=.29*noise(t,540,9600)*np.exp(-t*68.)
    if type==0:
        x+=1.21*osc(73+112*np.exp(-24*t))+.79*np.sin(p*1.21+.83*np.sin(.47*p))
        x+=noise(t,441,3200)*.51*np.exp(-22*t)
    if type==2:x+=.66*np.sin(1.79*p+1.67*np.sin(p*.31))
    if type==1:x*=.88
    s=np.tanh(x*1.14)*np.exp(-t*([8.19,12.1,8.9][type]))*ramp(t,0,.0017)
    bus.add(at,s,vol,pan+(pan2-pan)*ramp(t,.012,.21))
    bus.add(at+.128,s,vol*.24,-pan*.81)
    bus.add(at+.237,s,vol*.091,pan*.32)
def jet(bus,at,d,vol,sign,dark=False):
    t=tt(d);u=t/d;x=u-.48
    env=(.053/(.053+x*x))**1.57*ramp(u,0,.16)*ramp(u,1.,.86)
    change=np.tanh(-x*8.)
    f0=uni(96,123)*(1.44+.49*change+.21*np.sin(u*3.77))
    if dark:f0*=.81
    p=TAU*np.cumsum(f0+np.sin(t*18.4)*2.1)/FS
    s=noise(t,51,244)*.36+noise(t,310,2010)*.158+noise(t,2300,6510)*.113
    if dark:
        v=np.sin(p*3.1+np.sin(p*.521)*2.11)+.7*np.sin(p*4.1+np.sin(p*1.026))+.23*np.sin(p*8.19)
        s+=.63*np.tanh(v)*(.89+.24*np.sin(.117*p))
    else:
        s+=.33*np.sin(p)+.127*np.sin(p*3.05)+.094*np.sin(p*5.64)+.061*np.sin(p*9.99)
    s+=.19*np.sin(p*.5)
    bus.add(at-.48*d,env*s,vol,-sign*change*.93)
def write_foley():
    w=walker()
    at,_,off,*_=buildtimes(w)
    air=Bus();click=Bus();sfx=Bus();low=Bus()
    t=tt(END)
    for s in (-1,1):
        wind=noise(t,68,273)*.51+noise(t,361,1051)*.183+noise(t,1384,5908)*.103
        amp=.81+.26*np.cos(.97*t+1.35*s)+.14*noise(t,0,.43)
        air.add(0,wind*amp,.063,s*.9)
    # Flutter and mechanism
    swoop(air,.79,1.72,.145,-.96)
    for i in np.argsort(at):
        moment=at[i]
        pan=np.clip(w.pos[i,0]/19.,-.67,.67)+uni(-.28,.28)
        gain=(.87 if moment<4.25 else .396 if moment<5.39 else .204 if moment<7.03 else .092 if moment<15.5 else .076 if moment<20.84 else .227)
        if moment>24.51:gain=.79
        if w.bones[i]==2 and w.order[i]==2.5:gain=.38
        pitch=uni(.79,1.22)*(.86 if i<11 else 1.)
        # Break up perfectly periodic rattles in the dense passage.
        snaplock(click,moment+uni(-.005,.005),pitch,gain*uni(.67,1.12),pan,moment>5.74 and moment<24.53)
        if i<12 or i%32==0 or moment>24.5:
            v=.193 if i<7 else .061 if moment<21. else .086
            swoop(air,moment-.131,uni(.2,.38),v,np.sign(off[i,0])*.89)
    for a in [1.49,4.56,7.05,9.51,11.53,13.39,15.5,18.67,20.88,24.77]:
        rumble(low,a,.42 if a<7 else .51,.0,.83)
    for a in [5.29,6.96,8.28,10.81,11.61,12.53,13.26,14.41,15.7,16.37,17.99,18.77,19.67,20.35,21.12,22.84,23.06,24.19]:
        swoop(air,a,.63,.216,uni(-.99,.99),True)
    servo(sfx,11.88,1.36,.17,.37)
    servo(sfx,17.73,.89,.151,-.23)
    for bus in (air,click,sfx,low):bus.shift=8
    servo(sfx,14.68,.78,.21,-.39)
    t=tt(1.16)
    a=osc(93+192*ramp(t,0,.34)+481*ramp(t,.16,.38)+52*ramp(t,.37,.68))
    a+=.5*osc(202+1298*ramp(t,0,.38))+noise(t,1100,6100)*.43
    sfx.add(16.9,a*ramp(t,0,.24)*np.exp(-5*np.maximum(0,t-.34)),.21)
    for i,f in enumerate([1370,2055,2740]):
        sfx.add(17.25,np.sin(t*f*TAU)*np.exp(-t*9.)*ramp(t,0,.007),.11/(i+1),.16)
    impact(low,17.28,.72,0)
    servo(sfx,17.49,1.06,.51,-.19)
    servo(sfx,18.62,1.42,.43,.28)
    for j,(a,p,k,kind) in enumerate(bursts):
        if a>END or a<18. or (53.6<a<53.83 and kind==0):continue
        pan,near=locate(a,p)
        if kind==0:
            gain=1.06 if a<21.5 else .47*near
            foot(low,a,gain,pan)
            if a<21.5 or (29.<a<34.):
                servo(sfx,a-.9,.91,gain*.41,pan)
        elif kind==1:
            impact(sfx,a,.43*k*near,pan)
            snaplock(click,a,.62,.58*near,pan)
            t=tt(.41)
            sfx.add(a,osc(2350*np.exp(-t*4)+338)*ramp(t,0,.003)*np.exp(-t*11),.088*near,pan)
        else:
            gain=(1.09 if kind==3 else .79)*k*(.55+near*.45)
            if a>59.4:gain*=.67
            impact(low,a,gain,pan,k>1.5 or kind==3)
    for a,p,b,d,kind in rays:
        pan,near=locate(a,p)
        pan2,_=locate(a+d,b)
        v=[.66,.35,.42][kind]*(.66+.34*near)
        zap(sfx,a,kind,v*(.72 if a>57.5 else 1.),pan,pan2)
    for i,(a,d,v,s) in enumerate([(21.55,1.67,.56,1),(22.62,2.4,.38,-1),(23.96,1.35,.39,-1),(24.58,1.62,.49,1),(26.9,1.36,.41,-1),(27.73,1.3,.49,-1),(28.13,1.17,.76,1),(30.08,1.51,.38,1),(31.06,1.71,.65,-1),(31.86,1.14,.59,1),(32.99,1.67,.49,-1),(34.05,2.22,.41,1),(35.97,2.15,.46,-1),(36.71,1.18,.56,1),(37.53,1.48,.42,1),(39.91,1.56,.39,1),(41.95,2.04,.61,-1)]):
        jet(sfx,a,d,v*1.27,s,i in [1,4,11,12,14])
    # Doppler roar of the pursuer as it banks into frame
    for at,side,length in [(21.34,-1,1.46),(32.97,1,1.76),(36.62,-1,1.16)]:
        t=tt(length)
        u=t/length
        ph=np.cumsum(141+36*np.sin(4.24*u)+6*np.sin(t*11.5))*TAU/FS
        howl=np.sin(2.04*ph+2.1*np.sin(1.42*ph))+.56*np.sin(3.19*ph)+.46*np.sin(ph*.493)
        air.add(at,np.tanh(howl+noise(t,415,879)*.61)*np.sin(pi*u)**1.77,.28,side*(1.-u*1.8))
    for a in [30.91,31.68,38.21,38.81]:
        swoop(air,a,.56,.39,uni(-.93,.93))
    t=tt(1.7)
    air.add(37.964,np.sin(TAU*2198*t)*ramp(t,0,.09)*np.exp(-2.33*t),.06)
    rumble(low,42.98,1.01,0)
    # Two small reels accelerate, catch, circle and draw taut.
    for j,side in enumerate([1.,-1.]):
        at=44.07+.21*j
        snaplock(click,at,.51,.83,.53*side)
        swoop(air,at+.18,.46,.269,side*.91)
        u=tt(.76)
        f=902+681*np.exp(-9.4*u)+.86*np.sin(22*u)
        a=osc(f)*.236+noise(u,2100,12800)*.213+noise(u,430,1150)*.31
        sfx.add(at,a*np.exp(-3.93*u)*ramp(u,0,.01),.48,side*(.68-1.53*u))
        u=tt(4.69)
        f=91+48*np.sin(3.24*u)+29*np.cos(u*1.7)+j*8
        ph=TAU*np.cumsum(f)/FS
        a=.23*np.sin(ph*3.23)+noise(u,2144,7900)*(.23+.31*np.cos(ph))
        sfx.add(at+.48,a*ramp(u,0,.22)*ramp(u,4.67,4.5),.157,side*np.cos(1.71*u)*.88)
    for at,vol,side in [(44.65,.38,-.66),(44.84,.29,.61),(48.66,.44,.28),(49.35,.36,-.18),(49.58,.74,.21)]:
        t=tt(1.27)
        ring=sum(a*osc((f+f*.23*np.exp(-9*t))*(1.+.016*np.sin(37*t))) for a,f in [(.36,206),(.27,461),(.22,695),(.24,957),(.15,1490)])
        sfx.add(at,ring*np.exp(-5.6*t)*ramp(t,0,.002),vol,side)
        snaplock(click,at,.56,vol,side)
    for at,d,g,s in [(43.93,1.38,.57,-1),(45.34,1.33,.55,-1),(46.79,1.53,.45,1),(47.51,1.22,.47,1),(48.86,1.17,.62,1),(50.44,1.79,.37,-1),(65.56-8,1.46,.29,1),(59.62,2.13,.63,1),(60.36,1.67,.71,1)]:
        jet(sfx,at,d,g,s)
    # Alternating failed servo strokes and the long metallic roll
    servo(sfx,49.62,.46,.42,.38)
    servo(sfx,50.14,.71,.51,.16)
    foot(low,50.91,.81,.15)
    servo(sfx,51.1,.84,.38,-.35)
    t=tt(3.34)
    q=TAU*np.cumsum(67.8-10.7*t+1.05*np.sin(17*t))/FS
    voice=(.72*np.sin(q*2.+.5*np.sin(.26*q))+.39*np.sin(q*4.1)+.28*np.sin(q*6.17)+.35*np.sin(q*10.45))
    bend=(.5+.32*np.sin(12*t)+.21*np.cos(23*t))
    sfx.add(50.49,(np.tanh(voice)*bend+.276*noise(t,120,632))*ramp(t,0,1.45)*ramp(t,3.22,3.1),.49,-.45*t/3)
    swoop(air,53.49,1.84,.5,-.43,True)
    # Panel strikes travel across the snow. Keep a low tail after the high crack.
    impact(low,53.64,1.23,.07,True)
    rumble(low,53.67,1.11,-.09,2.91)
    foot(low,53.85,.63,.44)
    foot(low,54.18,.56,-.29)
    for j in range(41):
        snaplock(click,53.64+uni(.0,.96),uni(.21,.82),uni(.09,.42),uni(-.81,.81),True)
    t=tt(2.72)
    air.add(53.67,(.41*noise(t,680,5600)+.38*noise(t,130,392))*np.exp(-t*1.62)*ramp(t,0,.06),.32)
    for at in (54.43,56.18,56.31,58.27):
        t=tt(.136)
        sfx.add(at,(np.sin(842*t*TAU)+noise(t,390,7240))*ramp(t,0,.006)*np.exp(-t*33.),.122,-.16)
    rumble(low,59.51,1.02,.12,2.93)
    for i in range(183):
        a=59.64+uni(0.,2.61)
        snaplock(click,a,uni(.39,1.17),uni(.062,.25),uni(-.94,.94),True)
    t=tt(4.6)
    air.add(60.34,noise(t,380,3020)*(.32+noise(t,4,31)**2*.12)*ramp(t,0,.55),.102)
    swoop(air,62.4,.49,.281,-.22)
    for at,v in [(62.49,.71),(62.93,.45),(63.14,.71)]:
        snaplock(click,at,.88,v,.01)
    # Short space for the plastic clicks and longer alpine reflections for the flybys
    click.hall(.244,.68,.007)
    sfx.hall(.26,1.93,.029)
    low.hall(.169,1.69,.028)
    effects=Bus()
    effects.a[:]=.91*click.a+.85*sfx.a+.86*air.a+.91*low.a
    effects.save('Effects')
def mixdown():
    dry,_=sf.read('look/Orchestra.wav',dtype='float32')
    fx,_=sf.read('look/Effects.wav',dtype='float32')
    t=tt(END)
    env=lambda x,d:np.sqrt(np.maximum(0,ndimage.uniform_filter1d(np.mean(x*x,axis=1),int(d*FS),mode='reflect')))
    for label,a in [('Score',dry),('FX',fx)]:
        print(label,'RMS',np.std(a.reshape(END,-1),axis=1).round(2))
    # Sub-bass management, air shelf, subtle ducking to emphasize large synchronized hits
    music=filt(dry,29,'high')
    music+=.097*filt(music,3441,'high')
    fx=filt(fx,27,'high')
    fx+=.058*filt(fx,2801,'high')
    dyn=env(fx,.116)
    m_gain=.616-.109*ramp(dyn,.141,.48)
    m_gain*=1.-.24*ramp(t,24.51,24.79)*ramp(t,25.25,25.2)
    effects_gain=.67+.27*ramp(t,7.,4.)
    w=music*m_gain[:,None]+fx*effects_gain[:,None]
    summed=w.copy()
    # Stereo-linked slow bus and peak control
    rms=env(w,.231)
    w*=((.195/np.maximum(rms,.192))**.53)[:,None]
    peak=ndimage.maximum_filter1d(np.max(np.abs(w),axis=1),int(FS*.044))
    gain=ndimage.uniform_filter1d(np.minimum(1.,1.07/np.maximum(.001,peak)),int(FS*.034))
    w*=gain[:,None]
    w=np.tanh(w*1.105)*.925
    w*=(.77+.23*ramp(t,4.5,25.21))[:,None]
    envelopes=(ramp(t,0,.14)*ramp(t,END-.032,END-.93))[:,None]
    w*=envelopes
    # Print both stems through the shared gain envelope, including master saturation.
    scale=np.divide(w,summed,out=np.zeros_like(w),where=np.abs(summed)>1e-12)
    music_stem=scale*music*m_gain[:,None]
    fx_stem=w-music_stem
    for name,samples in [('Music',music_stem),('Effects',fx_stem)]:
        if np.max(np.abs(samples))>=1.:raise RuntimeError('Stem overrange: '+name)
        sf.write('look/'+name+'-stem.flac',samples,FS,subtype='PCM_24')
    sf.write('look/Final-mix.wav',w,FS,subtype='PCM_24')
    sf.write('look/Score.wav',np.tanh(.81*music)*envelopes*.904,FS,subtype='PCM_24')
    print('Final RMS',np.std(w.reshape(END,-1),axis=1).round(2),'peak',round(np.abs(w).max(),3))
if __name__=='__main__':
    import sys
    if '--balance' not in sys.argv:write_foley()
    mixdown()
