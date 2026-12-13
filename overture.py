"""The Last Transport. Original prelude in D, 48 kHz stereo."""
import os
from soundstage import *
from mix import snaplock, swoop, rumble

def main():
    os.chdir(Path(__file__).resolve().parent)
    Path('look').mkdir(exist_ok=True)
    brass,strings,sky,bass,drums,foley=[Bus() for _ in range(6)]
    def chord(at,d,notes,g=1.,style='ten'):
        sub(bass,at,notes[0],d,.37*g)
        note(brass,at+.02,notes[0]+12,d,.11*g,'low',.21,style,.67)
        for j,p in enumerate(notes[1:]):
            side=[.45,-.39,.12,-.56][j]
            note(strings,at+.01*j,p,d,.093*g,'bow',side,style,.65)
            note(sky,at,p,d,.062*g,'air',-side,'air',.66)
    def tune(start,seq,g=1.,hi=True):
        for offset,p,length in seq:
            t=start+offset;level=g*(1. if length>.37 else .84)
            art='marc' if length<.75 else 'ten'
            note(brass,t,p,length,.224*level,'horn',-.21,art,.94)
            note(brass,t+.012,p-12,length,.128*level,'low',.32,art,.82)
            if hi:note(strings,t+.015,p+12,length,.111*level,'bow',-.24,art,.88)
    def hit(at,g):
        drum(drums,at,46,.71*g,0,True)
        drum(drums,at+.012,81,.39*g,-.37,True)
        drum(drums,at+.031,116,.24*g,.43,True)
    def motion(at,seq,g=1.,pace=.25):
        for j,p in enumerate(seq):
            k=at+j*pace+uni(-.004,.004)
            a=(.142 if j%4==0 else .099)*g
            note(strings,k,p,pace*.72,a,'bow',-.41,'dot',.82)
            if j%2==0:note(strings,k+.009,p-12,pace*.78,a*.76,'bow',.44,'dot',.71)
    # Gathering gold plates and four rising calls.
    rumble(foley,.031,.44,dur=2.02)
    swoop(foley,1.12,1.69,.243,-.78,True)
    swoop(foley,1.66,1.34,.18,.95)
    for j in range(73):
        at=uni(.68,1.99)
        snaplock(foley,at,uni(.68,1.42),uni(.069,.214),uni(-.95,.95),True)
    snaplock(foley,2.,.48,.81)
    splash(drums,1.99,.21,1.49,True)
    for j,p in enumerate([45,50,52,54,57,61,62,66,69,73]):
        note(strings,.47+.151*j,p,.165,.084+.008*j,'bow',-.48+.1*j,'dot',.95)
        drum(drums,.47+.151*j,95+4*j,.106+.021*j,.26)
    note(brass,.28,45,1.57,.171,'low',.31,'swell',.94)
    for at,d,c in [(2,1.91,[26,45,54,57,62]),(4,.92,[23,47,54,59,62]),
                   (5,.91,[19,43,50,55,59]),(6,1.84,[21,45,52,57,61])]:
        chord(at,d,c,1.07)
        hit(at,1.19)
    fanfare=[(0,66,.67),(.75,62,.21),(1,69,.68),(1.75,71,.22),(2,74,.89),
             (3,71,.42),(3.5,67,.36),(4,69,1.34),(5.5,64,.28)]
    tune(2.,fanfare,1.03)
    for a in (2.,4.,6.):splash(drums,a,.173,1.85)
    for j,p in enumerate([74,78,81,86,90]):
        mallet(sky,2.17+.24*j,p,.069,-.69+.31*j)
    swoop(foley,4.69,1.65,.19,-.45)
    for j in range(10):snap(drums,6.69+.125*j,.052+.021*j,uni(-.56,.56))
    # Crossing the pass. A string ostinato passes from cello to violin.
    for j,c in enumerate([[26,45,54,57,62],[24,43,52,55,60],[23,47,54,59,62],[19,43,50,55,59],[21,45,52,57,61]]):
        at=8+2*j
        chord(at,1.93,c,.93)
        motion(at,[c[k] for k in [1,2,3,4,1,3,2,3]],1.07)
        hit(at,.77)
        drum(drums,at+.77,79,.286,.32)
        drum(drums,at+1.52,86,.317,-.33)
        if j%2==0:splash(drums,at,.094,1.41)
    tune(8,[(0,62,1.22),(1.49,66,.37),(2,67,.89),(3,64,.41),(3.5,60,.42),(4,59,1.43),
            (5.51,62,.44),(6,67,1.2),(7.26,66,.25),(7.57,62,.38),(8,64,1.67)],.82)
    for j,p in enumerate([74,78,81,78,76,79,84,79]):
        mallet(sky,8.+.5*j,p,.07,uni(-.69,.69))
    # The machine stirs under the snow.
    for j,c in enumerate([[26,45,50,53,62],[27,46,51,55,62],[21,45,49,52,58]]):
        at=18+2*j
        chord(at,1.89,c,.91)
        hit(at,.99)
        for k in range(3):
            a=at+[0,.75,1.5][k]
            note(brass,a,c[0]+12,.32,.186,'low',.29,'marc',.98)
            note(brass,a+.014,c[1],.33,.143,'horn',-.35,'marc',.91)
            drum(drums,a,61+12*k,.48,-.25)
        motion(at,[c[k] for k in [1,1,2,3,1,1,4,3]],.97)
        note(strings,at,c[-1]+12,1.86,.093,'bow',-.51,'swell',.83)
    splash(drums,23.94,.175,1.56,True)
    for j in range(7):drum(drums,23.1+j*.125,84+8*j,.152+j*.039,uni(-.31,.31))
    # Two rescue pilots. Bring the fanfare back with a wider string section.
    for j,c in enumerate([[26,45,54,57,62],[23,47,54,59,62],[19,43,50,55,59],[21,45,52,57,61]]):
        at=24+2*j
        chord(at,1.95,c,1.04)
        hit(at,1.01)
        if j%2==0:splash(drums,at,.146,2.34)
        motion(at,[c[k]+12 for k in [1,2,3,2,4,3,2,3]],1.06)
        snap(drums,at+.5,.169,.05);snap(drums,at+1.5,.204,-.15)
    tune(24,fanfare[:6]+[(3.5,66,.46),(4,67,.74),(4.75,71,.22),(5,74,.87),(6,73,1.21),(7.47,69,.41)],.94)
    # A suspended chord while the last words disappear. Dawn breaks over Kestra.
    chord(32,2.19,[26,45,50,57,64],.78)
    hit(32,.77)
    for j,m in enumerate([81,74,69,62]):mallet(sky,32+.64*j,m,.111,-.57+.34*j)
    for m in [45,50,57,62,66]:note(sky,33.43,m,3.86,.071,'air',uni(-.61,.61),'swell',.41)
    note(strings,34.81,74,2.71,.132,'bow',.4,'swell',.7)
    splash(drums,37.43,.152,2.23,True)
    chord(37.45,2.68,[26,45,54,57,62],1.04)
    chord(40.19,1.38,[22,46,53,57,62],.79)
    chord(41.62,1.82,[26,45,50,53,62],.57)
    hit(37.45,1.08);splash(drums,37.45,.128,2.34)
    tune(37.45,[(0,62,1.2),(1.31,66,.46),(1.83,69,.81),(2.77,65,1.27),(4.17,62,1.28)],.79)
    rumble(foley,40.76,.394,dur=3.65)
    swoop(foley,43.44,2.56,.37,.53)
    for side in [-.86,.86]:
        t=tt(4.04)
        wind=noise(t,92,447)*.49+noise(t,990,6400)*.14
        foley.add(41.69,wind*ramp(t,0,1.95)*ramp(t,4.01,2.17),.204,side)
    for bus,amount,decay in [(brass,.419,3.42),(strings,.398,2.98),(sky,.479,3.57),(drums,.277,2.31),(foley,.221,1.47)]:
        bus.hall(amount,decay)
    length=46*FS
    music=(.91*brass.a+.92*strings.a+.79*sky.a+.85*drums.a+.91*bass.a)[:length]
    music=filt(music,28,'high')
    fx=filt(foley.a[:length],31,'high')
    v=music*.711+fx*.777
    rms=np.sqrt(np.maximum(0.,ndimage.uniform_filter1d((v*v).mean(axis=1),int(FS*.359))))
    g=(.183/np.maximum(.176,rms))**.6
    t=tt(46)
    fade=ramp(t,0,.13)*ramp(t,45.97,43.71)
    out=.895*np.tanh(v*1.13*g[:,None])*fade[:,None]
    solo=.895*np.tanh(music*.81*g[:,None])*fade[:,None]
    sf.write('look/Overture.flac',out,FS,subtype='PCM_24')
    sf.write('look/Last-Transport.flac',solo,FS,subtype='PCM_24')
    print('Overture ready',np.std(out.reshape(46,-1),axis=1).round(2))
if __name__=='__main__':main()
