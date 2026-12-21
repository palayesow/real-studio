"""Visual payoff to hook B, preserve factual caveat and burned-in source credit.
Timecode 03:37.417–03:40.917, no new external media or text narration.
"""
from pathlib import Path
import subprocess as sp
R=Path(__file__).resolve().parent;W=R/'work';BASE=Path('/mnt/data/Airport_V18_Pilote_Romain_1080p.mp4')
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def run(a):sp.run(['ffmpeg','-v','error','-y',*map(str,a)],check=True)
# use exact 84-frame narrative reveal; left original airplane footage, right illustrative bag.
run(['-ss',217.4166667,'-i',BASE,'-ss',117.125,'-i',BASE,'-filter_complex',f"[0:v]scale=952:536,setpts=PTS-STARTPTS[l];[1:v]scale=952:536,setpts=PTS-STARTPTS[r];[l][r]hstack=inputs=2,pad=1920:1080:8:262:color=0x101b24,drawtext=fontfile={FONT}:text='TOI':fontsize=60:fontcolor=0x8edce8:x=70:y=139,drawtext=fontfile={FONT}:text='TA VALISE':fontsize=60:fontcolor=0xff6267:x=1030:y=139,drawtext=fontfile={FONT}:text='Vol 2 - parti':fontsize=42:fontcolor=white:x=70:y=830,drawtext=fontfile={FONT}:text='Encore en transfert':fontsize=42:fontcolor=white:x=1030:y=830,drawtext=fontfile={FONT}:text='Dans notre histoire fictive':fontsize=32:fontcolor=0xa8b5c1:x=(w-tw)/2:y=1010,format=yuv420p[v]",'-map','[v]','-frames:v',84,'-an','-c:v','libx264','-threads',3,'-crf',19,'-preset','veryfast','-bf',0,'-r',24,'-video_track_timescale',12288,W/'payoff19.mp4'])
