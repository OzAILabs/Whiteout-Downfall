"""Whiteout | Downfall — Episode I. Render, mix and export the extended edition."""
import sys
import argparse
import subprocess
import os
from pathlib import Path
import numpy as np
import soundfile as sf

ROOT=Path(__file__).resolve().parent
FS=48000
OFFSET=44
def run(*args):
    subprocess.run([str(x) for x in args],check=True)

def sound(rescore=False,opening_music=None):
    base=Path('look/Final-mix.wav')
    args=['--rescore'] if rescore else []
    run(sys.executable,'whiteout.py','--audio-only',*args)
    needed=['Overture.flac','Last-Transport.flac'] if opening_music else ['Overture.flac']
    if rescore or not all((Path('look')/name).exists() for name in needed):
        run(sys.executable,'overture.py')
    if opening_music:
        from recut_opening import remix
        sf.write('look/Kestra-mix.wav',remix(opening_music),FS,subtype='PCM_24')
        return
    intro,rate=sf.read('look/Overture.flac')
    film,f=sf.read(base)
    if rate!=FS or f!=FS or len(film)!=FS*73 or len(intro)!=FS*46:
        raise ValueError('Expected 48 kHz stereo production stems with a two-second overlap')
    out=np.zeros((len(film)+OFFSET*FS,2))
    out[:len(intro)]=intro
    out[OFFSET*FS:]+=film
    peak=np.max(np.abs(out))
    if peak>.94:out*=.94/peak
    sf.write('look/Kestra-mix.wav',out,FS,subtype='PCM_24')

def chapters():
    # Version 1 cues are in original film time. Shift all seven by 44 s.
    text=Path('chapters.txt').read_text()
    data=[';FFMETADATA1','title=Whiteout | Downfall — The Frozen Pass']
    for name,a,b in [('Whiteout',0,6210),('Episode I — The Frozen Pass',6210,36130),('Kestra',36130,44000)]:
        data+=['[CHAPTER]','TIMEBASE=1/1000',f'START={a}',f'END={b}',f'title={name}']
    for line in text[text.index('[CHAPTER]'):].splitlines():
        if line.startswith(('START=','END=')):
            tag,value=line.split('=')
            line=f'{tag}={int(value)+OFFSET*1000}'
        data.append(line)
    Path('look/Kestra-chapters.txt').write_text('\n'.join(data)+'\n',encoding='utf8')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--opening-music',type=Path,metavar='FILE',
                   help='Use the v2.1 cut with your local Star Wars.mp3 recording')
    p.add_argument('--draft',action='store_true')
    p.add_argument('--out',type=Path)
    p.add_argument('--rescore',action='store_true',help='Regenerate all cues, including the two original stems')
    p.add_argument('--audio-only',action='store_true')
    p.add_argument('--picture',type=Path,help='Reuse an already rendered 117-second silent picture')
    a=p.parse_args()
    if a.opening_music:
        a.opening_music=a.opening_music.resolve()
        if not a.opening_music.is_file():p.error('Opening music file not found')
    os.chdir(ROOT)
    Path('look').mkdir(exist_ok=True)
    out=a.out or Path('Kestra-draft.mp4' if a.draft else 'Kestra-rebuilt.mp4')
    if out.exists() and not a.audio_only:p.error('Use --out to specify a new file')
    sound(a.rescore,a.opening_music)
    chapters()
    if a.audio_only:return
    pic=a.picture or Path('look/Kestra-draft.mp4' if a.draft else 'look/Kestra-picture.mp4')
    if a.picture is None:
        run(sys.executable,'prologue.py','--width',1344 if a.draft else 3840,
            '--samples',5 if a.draft else 24,'--full','--out',pic)
    run('ffmpeg','-nostdin','-loglevel','error','-n','-i',pic,'-i','look/Kestra-mix.wav',
        '-i','look/Kestra-chapters.txt','-map','0:v:0','-map','1:a:0','-map_chapters',2,
        '-map_metadata',2,'-c:v','copy','-c:a','aac','-b:a','320k','-movflags','+faststart',out)
    print(out.resolve())
if __name__=='__main__':main()
