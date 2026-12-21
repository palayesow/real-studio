"""Two visual cold-open variants with exactly the same existing narration.
No added media, no invented performance data; keep source attribution burned in.
"""
from pathlib import Path
import subprocess as sp
R=Path(__file__).resolve().parent; W=R/'v18'/'hook';W.mkdir(exist_ok=True,parents=True);BASE=Path('/mnt/data/Airport_V17_Pilote_Romain_1080p.mp4')
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def run(a):sp.run(['ffmpeg','-hide_banner','-loglevel','error','-y',*map(str,a)],check=True)
def cut(name,start,frames,vf=''):
 p=W/(name+'.mp4');f='format=yuv420p,setpts=N/(24*TB)'+(','+vf if vf else '')
 run(['-ss',start/24,'-i',BASE,'-frames:v',frames,'-an','-vf',f,'-c:v','libx264','-threads',3,'-crf',19,'-preset','veryfast','-bf',0,'-r',24,'-video_track_timescale',12288,p]);return p
# 0–2.79 real; empty belt aligned to spoken "s'arrête" until 6.29; 
# 6.29–9.71 visual proof of flight, then mystery diagram and flashback.
real=cut('real',0,67)
empty=cut('empty',99,84)
flight=cut('flight',4560,82)
route=cut('route',233,65)
back=cut('back',298,75)
# Exact 373 frames = 15.5417, original audio starts at same position.
def join(name,paths):
 p=W/(name+'.mp4');l=W/(name+'.txt');l.write_text(''.join(f"file '{x.resolve()}'\n" for x in paths))
 run(['-f','concat','-safe',0,'-i',l,'-i',BASE,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-t',373/24,'-bsf:v','setts=pts=N*512:dts=N*512:duration=512','-video_track_timescale',12288,'-movflags','+faststart',p]);return p
# A: linear evidence, use actual footage. B: split-screen (same shot lengths).
# Use source images uncut inside two 960x540 viewports; no attribution is lost.
p=W/'split.mp4'
run(['-i',flight,'-ss',99/24,'-i',BASE,'-filter_complex',f"[0:v]scale=952:536[left];[1:v]scale=952:536[right];[left][right]hstack=inputs=2,pad=1920:1080:8:262:color=0x101b24,drawtext=fontfile={FONT}:text='TOI':fontsize=60:fontcolor=0x8edce8:x=70:y=139,drawtext=fontfile={FONT}:text='TA VALISE':fontsize=60:fontcolor=0xff6267:x=1030:y=139,drawtext=fontfile={FONT}:text='Arrivé à destination':fontsize=38:fontcolor=white:x=70:y=830,drawtext=fontfile={FONT}:text='Absente':fontsize=38:fontcolor=white:x=1030:y=830,format=yuv420p[v]",'-map','[v]','-an','-frames:v',82,'-c:v','libx264','-threads',3,'-crf',19,'-preset','veryfast','-bf',0,'-r',24,'-video_track_timescale',12288,p])
join('Hook_A',[real,empty,flight,route,back])
join('Hook_B',[real,empty,p,route,back])
