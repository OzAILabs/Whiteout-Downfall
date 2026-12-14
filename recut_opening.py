"""Mix the alternate score from a local recording via feature.py --opening-music."""
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy import signal,ndimage
import subprocess

ROOT=Path(__file__).resolve().parent
D=ROOT/'look'
S=48000
N=46*S
t=np.arange(N)/S
def fade(a,b):
    x=np.clip((t-a)/(b-a),0,1)
    return x*x*(3.-2.*x)
def read(name):
    x,fs=sf.read(D/name)
    assert fs==S and x.shape[1]==2
    return x

def make_fx():
    # Recover the exact effects bus from the two synchronized, soft-limited prints.
    # Unwind the common master fade, soft clipping and the original music gain.
    a=read('Overture.flac')
    b=read('Last-Transport.flac')
    env=(.895*fade(0,.13)*fade(45.97,43.71))[:,None]
    def unclip(x):
        return np.arctanh(np.clip(x/np.maximum(.0001,env),-.99999,.99999))
    wet=unclip(a)-(.711*1.13/.81)*unclip(b)
    fx=np.tanh(wet)*env
    print('Residual during crawl (dB)',20*np.log10(np.std(fx[S*10:S*37])))
    return fx

def room(x):
    # Keep the mono center intact, widen the hall reflections only.
    rng=np.random.default_rng(356)
    stereo=np.tile(x[:,None],(1,2))
    for i in range(2):
        u=np.arange(round(S*1.7))/S
        kernel=rng.normal(size=len(u))*np.exp(-u*4.96)*np.clip((u-.023)/.048,0,1)
        kernel/=np.linalg.norm(kernel)
        kernel*=.13
        for delay,amp in zip((.021,.033,.058,.097,.124),(.044,.036,-.029,.024,-.02)):
            kernel[round((delay+rng.uniform(-.005,.005))*S)]+=amp
        v=signal.sosfilt(signal.butter(2,[170,8200],btype='bandpass',fs=S,output='sos'),x)
        stereo[:,i]+=signal.oaconvolve(v,kernel)[:len(x)]
    return stereo

def edit(a,offset,at,end):
    first=a[:N]
    second=a[round(offset*S):round(offset*S)+N]
    join=fade(at,end)*np.pi/2
    # Ride the orchestral decrescendo into the upper strings and bells.
    gain=2.15+1.7*fade(26,27.6)+1.9*fade(29,31.3)+2.0*fade(32.85,34.4)+6.8*fade(34.55,37.74)+1.5*fade(37.76,40.)
    cut=(first*np.cos(join)+second*np.sin(join))*10**(gain/20)
    return cut*fade(0,.33)*fade(45.38,41.21)

def remix(src):
    raw=subprocess.check_output(['ffmpeg','-loglevel','error','-nostdin','-i',src,
        '-map','0:a:0','-t','100','-ar',str(S),'-ac','2','-f','f32le','pipe:1'])
    a=np.frombuffer(raw,dtype='<f4').reshape(-1,2).astype(float).mean(axis=1)
    if len(a)<round(48.9*S)+N:
        raise ValueError('The opening edit requires at least 94.9 seconds of music')
    fx=make_fx()
    film=read('Final-mix.wav')
    # The passage at 1:23 in the source now starts at 0:34.10 in the film.
    music=room(edit(a,48.9,26.28,27.18))
    m=fx*(.57-.29*fade(.2,.7)+.29*fade(32,41.8)-.27*fade(42.2,43.3)+.48*fade(43.6,44.8))[:,None]+music
    out=np.zeros((117*S,2))
    out[:N]=m
    out[44*S:]+=film
    # Peak guard uses the same gain on both channels and is unity in the main film.
    mx=ndimage.maximum_filter1d(np.max(np.abs(out),axis=1),int(S*.056))
    out*=ndimage.uniform_filter1d(np.minimum(1,.823/np.maximum(.01,mx)),int(S*.051))[:,None]
    print('Peak',np.abs(out).max(),'first 48s RMS dB by second',np.round(20*np.log10(out[:48*S].reshape(48,-1).std(axis=1)),1))
    assert np.max(np.abs(out[N:]-film[2*S:]))<1e-6
    return out
