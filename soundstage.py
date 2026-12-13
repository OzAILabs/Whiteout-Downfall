"""Whiteout / original score and sound stage, 48 kHz stereo.
A virtual ensemble of detuned wavetables, modal resonators, live control curves,
band-limited wind, drum models and convolution rooms. No external samples.
"""
import numpy as np
from scipy import signal,ndimage
from pathlib import Path
from functools import lru_cache
import soundfile as sf
from math import sin,cos,pi,sqrt
import time, os
FS=48000
END=73
N=END*FS
TAU=2*np.pi
rng=np.random.default_rng(22660)
uni=rng.uniform
def ramp(t,a,b):
    x=np.clip((t-a)/(b-a),0.,1.)
    return x*x*(3.-2.*x)
def tt(d):return np.arange(round(d*FS),dtype=np.float64)/FS
def fmid(m):return 440*2**((m-69.)/12)
def filt(a,hz,kind='low',n=2):
    return signal.sosfilt(signal.butter(n,hz,kind,fs=FS,output='sos'),a,axis=0)
def norm(a):return a/(np.std(a)+1.e-9)
def noise(t,lo=0,hi=0):
    a=rng.standard_normal(len(t))
    if hi and lo:a=filt(a,(lo,hi),'band')
    elif hi:a=filt(a,hi)
    elif lo:a=filt(a,lo,'high')
    return norm(a)
def osc(freq):return np.sin(TAU/FS*np.cumsum(freq))
def panmix(a,pan):
    return np.stack((a*np.sqrt(.5-.48*pan),a*np.sqrt(.5+.48*pan)),axis=-1)
class Bus:
    shift=0
    def __init__(self):self.a=np.zeros((N,2),dtype='f4')
    def add(self,start,sig,level=1.,pan=0):
        i=round((start+self.shift)*FS)
        if i>=N or i+len(sig)<=0:return
        if sig.ndim==1:sig=panmix(sig,pan)
        s=max(0,-i);i=max(0,i);n=min(len(sig)-s,N-i)
        self.a[i:i+n]+=sig[s:s+n]*level
    def hall(self,wet=.29,rt=2.9,early=.024):
        # Independent diffuse tails and hard early reflections
        for j in range(2):
            t=tt(rt)
            ir=(noise(t,160,3200)*np.exp(-6.93*t/rt)+.7*noise(t,1900,11100)*np.exp(-14.6*t/rt)+.15*noise(t,55,420)*np.exp(-6.6*t/rt))
            ir*=ramp(t,early,early+.035)
            ir=ir/np.sqrt(ir@ir)
            for d in [.029,.051,.076,.126,.165]:
                ir[int((d+uni(-.009,.009))*FS)]+=uni(-.55,.55)
            wetin=filt(self.a[:,j]*.7+self.a[:,1-j]*.3,85,'high')
            self.a[:,j]+=wet*signal.oaconvolve(wetin.astype('f4'),ir.astype('f4'))[:N]
    def save(self,fn):
        sf.write('look/'+fn+'.wav',self.a,FS,subtype='FLOAT')
def softclip(x,drive=1):return np.tanh(x*drive)/drive

# A quiet and a loud wave table for each section and pitch, with formant shaping.
@lru_cache(None)
def waves(instrument,m):
    freq=fmid(m)
    k=np.arange(1,min(111,int(14300/freq)))
    hz=k*freq
    G=lambda center,width:np.exp(-.5*((hz-center)/width)**2)
    amp=np.ones(len(k));phase=np.zeros(len(k))
    if instrument=='horn':
        amp=(.61+1.46*G(415,271)+1.65*G(861,266)+.47*G(1900,350))/k**.625
        amp*=np.exp(-hz/2900)
        phase=np.sin(k*1.19)*.53
        dark=amp*np.exp(-hz/910.)
    if instrument=='low':
        amp=(.52+1.12*G(310,125)+1.13*G(905,288)+1.87*G(1470,339))*np.exp(-hz/2800)/k**.79
        phase=.45*np.sin(k*1.31);dark=amp*np.exp(-hz/515)
    if instrument=='saw':
        amp=(.7+.26*np.cos(k*pi))/k**.92
        dark=amp*np.exp(-hz/215.)
    if instrument=='bow':
        amp=(.93+.52*G(264,137)+.8*G(536,203)+2.24*G(2770,768)+.78*G(3700,330))*np.exp(-hz/8000)/k**.934
        amp*=.87+.38*np.cos(.0177*hz)
        phase=1.7*np.sin(k*4.54)
        dark=amp*np.exp(-hz/1620.)
    if instrument=='air':
        amp=(.48+1.7*G(716,79)+1.8*G(1075,151)+.73*G(2568,191))*np.exp(-hz/2738)/k**.695
        phase=1.6*np.sin(k*1.437)
        dark=amp*np.exp(-hz/1236.)
    def wave(a):
        spec=np.zeros(2049,dtype=complex)
        spec[k]=a*np.exp(1j*phase)
        return norm(np.fft.irfft(spec)).astype('f')
    return wave(dark),wave(amp)
def note(bus,at,m,duration,vol,inst='bow',pan=0,art='ten',dyn=.62,players=None):
    string=inst=='bow';short=art=='dot';brass=inst in ('horn','low')
    if players==None:players=(4 if short else 7) if string else 4 if brass else 5
    a,b=waves(inst,m); freq=fmid(m)
    attack=min(duration*.28,{'dot':.018,'ten':.067,'marc':.034,'swell':duration*.53,'hit':.036,'air':.31}[art])
    release={'dot':.104,'ten':.199,'marc':.153,'swell':.23,'hit':.28,'air':.64}[art]
    t=tt(duration+release)
    age=np.minimum(t/duration,1.)
    tone=np.zeros((len(t),2),np.float32)
    if short:amp=(1.-age*.76)**2+.034
    elif art=='marc':amp=.89+.26*np.exp(-12*t)-age*.38
    elif art=='swell':amp=.43+.58*age
    elif art=='hit':amp=.11+np.exp(-2.02*age)
    else:amp=.95-.13*np.sin(age*TAU)+.06*np.cos(t*13.)
    env=amp*ramp(t,0,attack)*(1-ramp(t,duration-.012,duration+release))
    bright=np.clip(dyn*(.59+.41*np.cos(2.31*age) if short or art=='hit' else .46+.54*age if art=='swell' else .83+.17*np.sin(age*pi))*ramp(t,.002,attack*1.13),.0,1.)
    for j in range(players):
        vib=(.0048 if string else .0027)*np.sin(t*uni(27,39)+uni(0,TAU))*ramp(t,.04,.26)
        wobble=.0019*np.sin(uni(5.,15.)*t+uni(0,TAU))
        shift=uni(-.009,.009) if string else uni(-.005,.005)
        bend=uni(.014,.052)*np.exp(-t*58.) if brass else uni(-.013,.024)*np.exp(-t*37.)
        phase=(np.cumsum(1.+vib+wobble+shift-bend)*(freq*4096./FS)+uni(0,4095)).astype(np.int32)&4095
        sound=a[phase]+bright*(b[phase]-a[phase])
        pp=np.clip(pan+uni(-.36,.36),-.94,.94)
        tone+=panmix(sound,pp)
    tone/=sqrt(players)
    if string or brass:
        breath=(.068 if string else .041)*noise(t,1100,6800)*(.43+.36*bright+.89*np.exp(-17*t))
        tone+=panmix(breath,pan)
    bus.add(at,tone*env[:,None],vol)
def sub(bus,at,m,duration,vol):
    t=tt(duration+.18)
    a=TAU*fmid(m)*t
    signal=np.sin(a)+.32*np.sin(a*2)+.12*np.sin(a*3.002)
    bus.add(at,ramp(t,0,.049)*signal*(1.-ramp(t,duration-.034,duration+.18)),vol)
def mallet(bus,at,m,vol,pan):
    t=tt(3.04);f=fmid(m)
    s=sum(np.sin(TAU*f*t*r)*np.exp(-t/d)*a for r,d,a in [(1.,1.01,.83),(1.998,.86,.51),(3.016,.43,.22),(4.113,.11,.26),(6.78,.32,.09)])
    s+=.26*noise(t,1500,9800)*np.exp(-t*130.)
    bus.add(at,ramp(t,0,.006)*s,vol,pan)
def drum(bus,at,f,vol,pan=0,large=False):
    t=tt(1.46 if large else .81)
    tone=osc(f*(1.+.27*np.exp(-18.*t)+1.19*np.exp(-98*t)))*np.exp(-t*(5.1 if large else 10.))
    shell=sum(osc(r*f*(1.+.1*np.exp(-31*t)))*np.exp(-t*j)*a for r,j,a in [(1.52,9,.43),(2.32,15,.31),(3.61,23,.21),(4.51,31,.17)])
    air=.46*noise(t,64,290)*np.exp(-t*12.)
    thwack=(noise(t,380,2580)*.61+noise(t,4100,11700)*.19)*np.exp(-t*66)
    bus.add(at,np.tanh(tone*1.31+shell+air+thwack)*ramp(t,0,.0017),vol,pan)
def snap(bus,at,vol,pan=0):
    t=tt(.51)
    s=.62*osc(174+157*np.exp(-77*t))*np.exp(-t*21.)
    s+=noise(t,490,9300)*np.exp(-t*17.)*.6+noise(t,800,2100)*np.exp(-t*27.)*.29
    bus.add(at,np.tanh(s*1.7)*ramp(t,0,.001),vol,pan)
def splash(bus,at,vol,dur=1.81,reverse=False):
    t=tt(dur)
    for side in [-1,1]:
        n=noise(t,5200,14800)*.57+noise(t,2100,8000)*.51+noise(t,820,1980)*.17
        a=n*ramp(t,0,.009)*np.exp(-t*(5.6/dur))
        bus.add(at-dur if reverse else at,a[::-1] if reverse else a,vol,side*.65)
def write_score():
    t0=time.time()
    strings=Bus();horns=Bus();perc=Bus();pad=Bus();bass=Bus()
    def brass(at,m,d,g,art='marc',hi=False):
        note(horns,at,m,d,g,'horn',-.16,art,.91)
        note(horns,at+.011,m-12,d,g*.69,'low',.25,art,.88)
        if hi:
            note(strings,at+.018,m+12,d,g*.55,'bow',-.27,art,.97)
            note(horns,at+.026,m+7,d,g*.31,'horn',.33,art,.62)
    def boom(at,g=1.):
        drum(perc,at,49,.72*g,0,True)
        drum(perc,at+.013,82,.41*g,-.31,True)
        drum(perc,at+.019,116,.31*g,.47,True)
    def bed(at,chord,d,g):
        sub(bass,at,chord[0],d,.38*g)
        note(pad,at,chord[0]+12,d,.136*g,'saw',.03,'ten',.29)
        for j,m in enumerate(chord[1:]):
            note(strings,at+.009*j,m,d,g*.081,'bow',[-.48,.26,-.12,.34][j%4],'ten',.49)
            note(pad,at,m,d,g*.072,'air',[-.26,.19,.47][j%3],'air',.75)
    # A single cold chord with a brittle, struck-glass motif
    bed(0,[26,45,52,62,65],4.62,.47)
    note(strings,.16,81,5.47,.025,'bow',-.56,'swell',.52)
    note(strings,1.1,70,4.1,.029,'bow',.47,'swell',.43)
    for at,m,v in [(.19,86,.106),(1.5,74,.115),(2.49,81,.078),(3.11,77,.074),(3.91,76,.062),(4.25,69,.124),(5.47,74,.063),(6.21,70,.094)]:
        mallet(pad,at,m,v,uni(-.62,.62))
    note(horns,.06,38,3.81,.084,'low',-.18,'swell',.51)
    bed(4.31,[22,41,50,57,65],3.01,.68)
    boom(4.25,.55)
    note(horns,4.36,53,2.68,.095,'horn',.31,'swell',.8)
    splash(perc,7.47,.118,2.,True)
    for i,m in enumerate([38,38,45,38,38,46,38,38,45,38,41,37]):
        note(strings,4.5+i*.25,m,.185,.112 if i%3==0 else .079,'bow',.26,'dot',.67)
    # Mechanical pulse building under the leg and shoulder assembly
    for k,chord in enumerate([[26,45,50,53,64],[22,46,50,57,65],[24,43,48,52,62],[26,45,50,53,65],
                               [22,46,50,57,65],[24,48,52,55,64],[19,43,50,58,65],[21,45,49,58,64]]):
        at=7.5+2*k
        bed(at,chord,1.94,.68+k*.035)
        boom(at,.78 if k<2 else 1.)
        drum(perc,at+.75,79,.413,-.43)
        drum(perc,at+1.5,67,.42,.26)
        snap(perc,at+1.,(.17+.023*k),-.17)
        for j in range(8):
            gain=.172 if j in (0,3,6) else .111
            m=[chord[0]+12,chord[1],chord[2],chord[0]+12,chord[1],chord[2],chord[0]+12,chord[3]][j]
            note(strings,at+j*.25+uni(-.006,.006),m,.194,gain,'bow',.27,'dot',.91)
            if k>0:
                note(strings,at+j*.25+.017,m+12,.145,gain*.69,'bow',-.45,'dot',.94)
        if k in (2,4,6,7):splash(perc,at,.126)
    for at,m,d,g in [(7.49,50,1.21,.142),(8.99,57,.42,.125),(9.52,53,.92,.142),(10.5,52,.52,.115),(11.48,55,1.28,.137),(12.98,60,.41,.124),(13.51,62,.93,.134),(14.53,57,.71,.123),(15.47,53,.78,.161),(16.46,58,.71,.149),(17.51,60,1.36,.163),(19.48,55,.64,.18),(20.22,62,.41,.172),(20.97,58,.42,.147),(21.51,57,1.21,.18),(22.96,61,.41,.194)]:
        brass(at,m,d,g,'marc',at>11.4)
    for k,m in enumerate([74,77,81,74,79,76,74,72]):
        mallet(pad,15.5+.5*k,m,.061,-.55+.16*k)
    for bus in (strings,horns,perc,pad,bass):bus.shift=8
    # Rising run and a short silence before power-up
    for i,m in enumerate([57,58,61,64,65,67,69,70,73,76,77,81]):
        note(strings,15.35+i*.108,m,.123,.096+.006*i,'bow',-.27,'dot',.93)
        drum(perc,15.27+i*.107,92+2*i,.14+i*.018,uni(-.49,.49))
    note(horns,15.38,45,1.03,.19,'low',.21,'swell',1.)
    splash(perc,16.62,.176,1.88,True)
    # Walker motif
    boom(17.27,1.3);splash(perc,17.29,.185,3.04)
    bed(17.26,[26,45,50,53,62],2.29,1.)
    bed(19.59,[27,46,51,55,62],1.79,1.)
    for m in (38,45,50):note(horns,17.26,m,1.87,.162,'low',uni(-.4,.4),'hit',.97)
    brass(18.42,57,.81,.223,'marc',True);brass(19.52,58,.77,.21,'marc',True)
    brass(20.48,55,.31,.164,'marc',True);brass(20.91,51,.31,.173)
    for i in range(8):
        drum(perc,19.91+i*.195,73+4*i,.17+.022*i,uni(-.52,.52))
    splash(perc,21.47,.19,1.5,True)
    # Chase, 150 BPM. Horn line over low bowed 8ths with upper 16ths.
    changes=[
     [26,45,50,53,62],[22,46,50,53,65],[29,48,53,57,65],[24,43,48,52,62],
     [26,45,50,53,65],[27,46,51,55,63],[19,43,50,58,65],[22,46,50,53,62],
     [24,43,48,52,64],[21,45,49,55,64]]
    for i,ch in enumerate(changes):
        at=21.5+1.6*i
        bed(at,ch,1.53,.97)
        if i%2==0:splash(perc,at,.103)
        boom(at,.99)
        drum(perc,at+.62,71,.54,-.47)
        drum(perc,at+.81,94,.35,.35)
        drum(perc,at+1.18,62,.47,.28)
        if i%2==1:
            drum(perc,at+1.4,88,.29,.48)
            drum(perc,at+1.5,118,.31,.02)
        snap(perc,at+.412,.29,.23)
        snap(perc,at+1.193,.32,-.06)
        for j in range(8):
            n=[ch[0]+12,ch[1],ch[0]+12,ch[2],ch[1],ch[0]+12,ch[2],ch[1]][j]
            x=at+j*.2+uni(-.0045,.0045);vol=.217 if j in (0,3,6) else .145
            note(strings,x,n,.158,vol,'bow',.24,'dot',.96)
            if i in (1,2,3,6,7,8,9):
                note(strings,x+.096,ch[[2,3,1,2][j%4]]+12,.087,vol*.65,'bow',-.42,'dot',.89)
            if i>3:splash(perc,x,.039,.16)
    melody=[
        (0,62,2.6),(3,69,.83),(4,65,1.75),(6,62,1.7),
        (8,60,1.32),(9.5,62,.45),(10,65,1.6),(12,64,2.61),(15,60,.87),
        (16,57,1.71),(18,62,1.78),(20,63,1.36),(21.5,67,.43),(22,63,1.51),
        (24,62,2.35),(26.5,58,.41),(27,55,.87),(28,53,1.76),(30,58,1.88),
        (32,60,1.23),(33.5,62,.39),(34,64,1.58),(36,61,2.7),(39,57,.61)]
    for beat,m,d in melody:
        brass(21.5+.4*beat,m,.4*d,.188 if d>1 else .154,'marc',True)
    for i,m in enumerate([69,70,73,76,81,82,85,88]):
        note(strings,36.93+i*.1,m,.112,.109,'bow',-.38,'dot',.98)
    splash(perc,37.92,.22,1.42,True)
    boom(37.94,1.25)
    mallet(pad,38.11,86,.113,.42)
    # Closing cadence
    bed(39.48,[22,46,50,57,65],1.41,.92)
    bed(40.97,[24,43,48,52,64],.91,.95)
    bed(41.97,[26,45,50,53,62],1.51,1.3)
    for at,m,d in [(39.48,58,.66),(40.23,65,.56),(40.96,64,.67),(41.72,57,.21),(41.98,62,1.25)]:
        brass(at,m,d,.213,'marc',True)
        boom(at,.97)
    splash(perc,42.,.19,1.71)
    note(horns,41.98,38,1.18,.209,'low',.1,'hit',.96)
    # The sling. A six-note pattern in the strings turns against the brass.
    splash(perc,43.5,.117,1.1,True)
    for k,ch in enumerate([[26,45,53,57,62],[24,43,52,55,60],[22,41,50,53,58],[21,45,49,52,58]]):
        at=43.5+k*1.6
        bed(at,ch,1.52,.85+k*.043)
        boom(at,.73+k*.066)
        for j in range(8):
            p=ch[[2,1,3,1,2,3,4,1][j]]
            note(strings,at+.2*j,p,.177,.142+.013*k,'bow',.22,'dot',.96)
            note(strings,at+.2*j+.07,p+12,.157,.091+.009*k,'bow',-.54,'dot',.89)
            if j in [0,3,6] or k==3:drum(perc,at+.2*j,83+6*j,.31,(-1)**j*.31)
        if k!=3:
            snap(perc,at+.77,.236,-.13)
            brass(at+.021,ch[4],.67,.169,'marc',True)
            brass(at+.82,ch[3],.27,.131)
            brass(at+1.22,ch[2],.28,.139)
    note(horns,48.3,57,1.08,.176,'horn',.14,'swell',1.)
    splash(perc,49.48,.16,1.36,True)
    # A low phrase buckles under the walker. Leave the snow impact exposed.
    boom(49.59,.97)
    bed(50.12,[26,45,50,53,62],1.38,.83)
    brass(50.14,50,1.29,.199,'hit',True)
    brass(50.93,53,.51,.136)
    boom(50.91,.98)
    for j,m in enumerate([50,48,46,45,44,42,41,39]):
        at=51.49+j*.24
        note(horns,at,m,.263,.132+j*.017,'low',.14,'marc',.96)
        note(strings,at,m+12,.28,.137,'bow',-.28,'marc',.95)
        if j%2==0:drum(perc,at,85.-4*j,.33+j*.031,.17)
    note(strings,51.52,81,2.,.073,'bow',-.35,'swell',.99)
    note(strings,51.66,82,1.86,.064,'bow',.35,'swell',.97)
    sub(bass,51.62,26,1.98,.37)
    splash(perc,53.59,.23,2.02,True)
    boom(53.64,1.38)
    note(pad,54.13,50,2.97,.096,'air',.17,'air',.54)
    note(strings,54.28,69,2.69,.064,'bow',-.36,'swell',.42)
    mallet(pad,55.51,81,.091,.34)
    for j in range(8):
        note(strings,55.55+j*.24,[41,45,50,52][j%4],.151,.067+.011*j,'bow',.24,'dot',.85)
        drum(perc,55.58+j*.239,118-j*4,.126+j*.03,-.4)
    splash(perc,57.52,.183,1.34,True)
    # Final pass. The opening minor third resolves to a major third.
    bed(57.49,[22,46,53,58,65],.96,.9)
    bed(58.51,[24,43,52,55,64],.97,.96)
    bed(59.47,[26,45,54,57,62],2.51,1.16)
    for j,(at,m,d) in enumerate([(57.49,58,.53),(58.23,65,.26),(58.52,64,.47),(59.04,60,.27),(59.49,62,.64),(60.23,66,.44),(60.73,69,1.08)]):
        brass(at,m,d,.211 if j>3 else .183,'marc',True)
        boom(at,.93 if j!=4 else 1.29)
    note(strings,59.51,86,2.24,.081,'bow',-.43,'ten',.84)
    splash(perc,59.47,.192,2.42)
    sub(bass,61.16,26,.77,.33)
    mallet(pad,62.29,81,.078,.19)
    mallet(pad,63.16,86,.104,-.22)
    note(pad,62.13,50,1.96,.071,'air',-.09,'air',.79)
    print('scored',round(time.time()-t0,2),flush=True)
    for bus,wet,rt in [(strings,.39,2.32),(horns,.41,2.87),(pad,.51,3.83),(perc,.25,2.17)]:
        bus.hall(wet,rt)
    music=Bus()
    music.a[:]=strings.a*.88+horns.a*.89+pad.a*.72+bass.a*.79+perc.a*.92
    t=tt(END)-8.
    music.a*=(1.-.77*ramp(t,16.51,16.79)*ramp(t,17.25,17.2)-.56*ramp(t,37.94,38.19)*ramp(t,39.55,39.38))[:,None]
    music.a*=(1.-.61*ramp(t,49.41,49.56)*ramp(t,50.19,50.06)-.49*ramp(t,53.64,53.87)*ramp(t,55.67,55.29))[:,None]
    music.save('Orchestra')
    print('orchestration incl. reverb',round(time.time()-t0,2),flush=True)
if __name__=='__main__':write_score()
