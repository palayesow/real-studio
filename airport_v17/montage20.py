"""Replace bounded frame intervals; keep master audio and timed captions intact."""
import json,subprocess as sp,os,concurrent.futures as cf
from pathlib import Path
R=Path(__file__).resolve().parent;W=R/'work';E=W/'edit20';E.mkdir(exist_ok=True)
BASE=R.parent/'recovery'/'Airport_V19_Pilote_Romain_1080p.mp4';OUT=Path('/mnt/data/Airport_V20_Pilote_Romain_1080p.mp4');MIX=R/'v20'/'mix20.m4a'
def run(a):sp.run(['ffmpeg','-v','error','-nostdin','-y',*map(str,a)],check=True)
def probe(p):return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]))
# Exact 24fps frame boundaries. New assets used in their applicable narrative moments.
# Original cutaway and original real footage stay in the film; two-step outside/inside ULD.
# All ranges [start,end), expressed in frames.
plan=[
 (0,655,'old',None,0),
 (655,703,'new','roller20_cycles.mp4',0),
 (703,1041,'old',None,703),
 (1041,1126,'new','hall20_pov.mp4',0),
 (1126,1209,'new','hall20_reveal.mp4',0),
 (1209,5218,'old',None,1209),
 (5218,5302,'new','payoff20.mp4',0),
 (5302,5717,'old',None,5302),
 (5717,5863,'new','receipts20.mp4',0),
 (5863,5996,'old',None,5863),
 (5996,6112,'new','evidence20.mp4',0),
 (6112,7200,'old',None,6112),
]
assert all(a[1]==b[0] for a,b in zip(plan,plan[1:])) and plan[0][0]==0 and plan[-1][1]==7200
# Generate exact frame cut clips via accurate seek if source start isn't a keyframe.
keys=set(round(float(l.split(',')[0])*24) for l in sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts_time,flags','-of','csv=p=0',str(BASE)],text=True).splitlines() if ',K' in l)
def enc(item):
 i,(a,b,kind,name,off)=item;n=b-a;src=BASE if kind=='old' else W/name;dst=E/f'{i:02d}.mp4';tmp=E/f'{i:02d}_tmp.mp4'
 if kind=='old' and off not in keys:
  # For the final long retained section, recode only until next original key, copy remainder.
  nextkey=min((k for k in keys if off<k<b),default=b)
  if nextkey<b:
   part=E/f'{i:02d}_head.mp4';tail=E/f'{i:02d}_tail.mp4'
   recode(src,off,nextkey-off,part)
   copy(src,nextkey,b-nextkey,tail)
   l=E/f'{i:02d}_parts.txt';l.write_text(f"file '{part.resolve()}'\nfile '{tail.resolve()}'\n")
   run(['-f','concat','-safe','0','-i',l,'-map','0:v:0','-c','copy','-bsf:v','setts=pts=N*512:dts=N*512:duration=512','-video_track_timescale','12288',dst])
  else:recode(src,off,n,dst)
 else:copy(src,off,n,dst)
 v=probe(dst)['streams'][0];assert int(v['nb_frames'])==n,(i,n,v['nb_frames']);print(i,kind,n,flush=True);return dst
def recode(src,off,n,dst):
 run(['-ss',f'{off/24:.9f}','-i',src,'-map','0:v:0','-frames:v',n,'-an','-vf','format=yuv420p,setpts=N/(24*TB)','-c:v','libx264','-threads','3','-preset','veryfast','-crf','19','-bf','0','-r','24','-video_track_timescale','12288',dst])
def copy(src,off,n,dst):
 run(['-ss',f'{off/24:.9f}','-i',src,'-map','0:v:0','-frames:v',n,'-an','-c','copy','-bsf:v','setts=pts=N*512:dts=N*512:duration=512','-video_track_timescale','12288',dst])
def main():
 (W/'plan20.json').write_text(json.dumps(plan,indent=2))
 with cf.ThreadPoolExecutor(max_workers=3) as pool:clips=list(pool.map(enc,enumerate(plan)))
 l=E/'concat.txt';l.write_text(''.join(f"file '{p.resolve()}'\n" for p in clips))
 run(['-f','concat','-safe','0','-i',l,'-i',BASE,'-i',MIX,'-map','0:v:0','-map','2:a:0','-map','1:s:0','-c','copy','-bsf:v','setts=pts=N*512:dts=N*512:duration=512','-video_track_timescale','12288','-movflags','+faststart','-metadata','title=La Mécanique du Réel | Airport V20',OUT])
 s=probe(OUT)['streams'];v=s[0];a=s[1];assert int(v['nb_frames'])==7200 and float(v['duration'])==300.0 and float(a['duration'])==300 and v['width']==1920 and v['height']==1080
 (W/'qa20.json').write_text(json.dumps({'technical_pass':True,'video_frames':7200,'duration_seconds':300,'resolution':[1920,1080],'fps':24,'audio_duration':float(a['duration']),'new_frames':sum(b-a for a,b,k,_,_ in plan if k=='new'),'new_shots':6,'audio_and_subtitle_source':'V19 narration and captions; AAC reencoded with local foley, captions copied'},indent=2))
if __name__=='__main__':main()

