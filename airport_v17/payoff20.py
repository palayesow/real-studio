"""Reframe existing licensed footage, retaining inherited attribution explicitly.
No new external footage. Scenario is fictional."""
from pathlib import Path
import subprocess as sp
R=Path(__file__).resolve().parent; W=R/'work'; BASE=R.parent/'recovery'/'Airport_V16_Pilote_Romain_1080p.mp4'; V19=R.parent/'recovery'/'Airport_V19_Pilote_Romain_1080p.mp4'
font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
# Remove duplicated burnt-in caption at top of first image, reinstate attribution
# verbatim in a larger dedicated line. The crop is explicitly a reframing of prior footage.
f="[0:v]crop=1920:840:0:240,scale=880:384,setpts=PTS-STARTPTS[l];[1:v]crop=1920:900:0:30,scale=880:432,setpts=PTS-STARTPTS[r];[l]pad=880:432:0:24:color=0x111b25[lp];[lp][r]hstack=inputs=2,pad=1920:1080:80:280:color=0x111b25"
def txt(s,x,y,size,color='white'):
 return f",drawtext=fontfile={font}:text='{s}':x={x}:y={y}:fontsize={size}:fontcolor={color}"
f+=txt('TOI',80,105,72,'0x70d3dc')+txt('TA VALISE',960,105,72,'0xee6269')
f+=txt('Vol 2 parti',80,205,45)+txt('Encore en transfert',960,205,45)
f+=txt('Images réelles · LeoTor · Toronto',80,752,36,'0xc8d4df')+txt('CC BY 4.0 · extrait muet · recadré',80,800,36,'0xc8d4df')
f+=txt('Reconstitution 3D',960,752,36,'0xc8d4df')+txt('Dans notre histoire fictive','(w-tw)/2',950,42,'0xc8d4df')+',format=yuv420p[v]'
sp.run(['ffmpeg','-v','error','-y','-ss','217.4166667','-i',str(BASE),'-ss','117.125','-i',str(V19),'-filter_complex',f,'-map','[v]','-frames:v','84','-an','-c:v','libx264','-threads','3','-crf','19','-preset','veryfast','-bf','0','-r','24','-video_track_timescale','12288',str(W/'payoff20.mp4')],check=True)
