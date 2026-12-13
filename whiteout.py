"""Rebuild the short from the source in this directory."""
from pathlib import Path
import sys, subprocess, argparse, os, shutil

def main():
    os.chdir(Path(__file__).resolve().parent)
    p=argparse.ArgumentParser(description="Whiteout | render and mux")
    p.add_argument('--draft', action='store_true', help='1344 by 576, five temporal samples')
    p.add_argument('--rescore', action='store_true', help='regenerate score and effects from code')
    p.add_argument('--audio-only', action='store_true', help='write the 24-bit mix without rendering frames')
    p.add_argument('--out', type=Path, help='name of the new MP4')
    a=p.parse_args()
    video=a.out or Path('Downfall-draft.mp4' if a.draft else 'Downfall-rebuilt.mp4')
    if video.exists() and not a.audio_only: p.error('Choose an unused file name with --out.')
    if not a.audio_only and not shutil.which('ffmpeg'):p.error('FFmpeg is required on PATH.')
    Path('look').mkdir(exist_ok=True)
    mix='look/Final-mix.wav'
    stems=['look/Music-stem.flac','look/Effects-stem.flac']
    if a.rescore or not all(Path(f).exists() for f in stems):
        for fn in ['soundstage.py','mix.py']:
            subprocess.run([sys.executable,fn],check=True)
    else:
        import soundfile as sf
        music,fs=sf.read(stems[0])
        fx,fs2=sf.read(stems[1])
        if fs!=fs2 or music.shape!=fx.shape:raise ValueError('Unexpected stem format')
        sf.write(mix,music+fx,fs,subtype='PCM_24')
    if a.audio_only:return
    width,shadow,samples=(1344,3072,5) if a.draft else (3840,5120,24)
    tmp='look/Rebuild-silent.mp4'
    subprocess.run([sys.executable,'render.py','--width',str(width),'--ss',str(shadow),'--samples',str(samples),'--fps','30','--out',tmp],check=True)
    subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-n','-i',tmp,'-i',mix,'-i','chapters.txt','-map_chapters','2',
                    '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','320k',
                    '-movflags','+faststart','-metadata','title=Whiteout | Downfall',str(video)],check=True)
    print(video.resolve())
if __name__=='__main__':main()
