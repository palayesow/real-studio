"""Frame-exact cut/replace using licensed/previous V12 video and Romain mix.
No need to regenerate or obtain voice. Inputs must be 1080p native or marked as inherited.
"""
from pathlib import Path
import json,subprocess as sp,concurrent.futures as cf,sys,math,time
R=Path(__file__).resolve().parent;ROOT=R.parent.parent;OUT=Path('/mnt/data');E=R/'edit';E.mkdir(exist_ok=True)
V12=ROOT/'Airport_V12_Pilote_Romain_1080p.mp4';SRT=ROOT/'Airport_V12_FR.srt'
ROWS=json.loads((R.parent/'v12/shot_plan.json').read_text())
# Specific phrase-to-illustration decisions; local sources are evaluated and fall back only to unchanged V12.
REPL={
2:('hook13.mp4','graph',''),3:('follow_hero.png','hero','Retour quelques heures plus tôt'),
6:('identity13.mp4','graph',''),8:('pov.mp4','motion','Caméra subjective · trajet reconstitué'),
9:('network.mp4','motion','Plusieurs circuits · vue générale'),
10:('follow.mp4','motion','Une valise parmi les autres'),13:('identity13.mp4','graph',''),
14:('split13.mp4','graph',''),
16:('scanner.mp4','motion','Passage dans le tunnel'),
17:('scanreveal.mp4','motion','Coupe de principe · aucun écran réel'),
18:('volume13.mp4','graph',''),19:('scanner_clean.png','hero','Vue illustrative du dispositif'),
21:('sort.mp4','motion','Le lecteur puis la décision de tri'),
22:('split13.mp4','graph',''),23:('sort_hero.png','hero','L’aiguillage change la trajectoire'),
25:('sort.mp4','motion','Réorientation · scénario fictif'),
28:('time13.mp4','graph',''),29:('release.mp4','motion','Libération selon le vol'),
31:('load.mp4','motion','Chargement en soute · avion générique'),
32:('mass13.mp4','graph',''),34:('load_clean.png','hero','Déchargement · vue de principe'),
36:('transfer13.mp4','graph',''),40:('evidence13.mp4','graph',''),
42:('last13.mp4','graph',''),44:('identity13.mp4','graph',''),45:('claim13.mp4','graph',''),
48:('release.mp4','motion','Réacheminement · scénario fictif'),49:('reunion13.mp4','graph',''),
53:('reunion13.mp4','graph','')}
def run(args):sp.run(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y','-filter_threads','2',*map(str,args)],check=True)
def probe(path):
 try:
  return json.loads(sp.check_output(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(path)],stderr=sp.DEVNULL))
 except:return None
def available(p):
 if not p.is_file() or p.stat().st_size<1024:return False
 if p.suffix=='.png':
  from PIL import Image
  try:
   with Image.open(p) as im:im.verify()
   return True
  except:return False
 return probe(p) is not None
def timeline():
 rows=[]
 for x in ROWS:
  row=dict(x);i=x['index'];row['asset_v12']=x['asset'];row['new_kind']='base';row['source']=V12.name
  if i in REPL:
   name,k,label=REPL[i];p=R/name
   if available(p):row.update(asset=name,new_kind=k,source=name,overlay=label)
   else:row['deferred']=name
  rows.append(row)
 return rows
def encode(row):
 i=row['index'];dt=row['end_frame']-row['start_frame'];dur=dt/24
 dst=E/f'{i:02}.mp4';finger=E/f'{i:02}.json'
 if dst.exists() and finger.exists() and json.loads(finger.read_text())==row:return dst
 if row['new_kind']=='base':
  # V12 is a concatenation of independently encoded shots, each beginning on an IDR.
  # Copy only after confirming exact duration and frame count, with decode/reencode fallback.
  tmp=dst.with_suffix('.tmp.mp4')
  inp=['-ss',f"{row['start_frame']/24+0.000002:.6f}",'-i',V12]
  run([*inp,'-map','0:v:0','-frames:v',dt,'-an','-c:v','copy',tmp])
  meta=probe(tmp)['streams'][0]
  if int(meta.get('nb_frames',0))==dt and abs(float(meta['duration'])-dur)<.001:
   tmp.replace(dst);finger.write_text(json.dumps(row,ensure_ascii=False));print(i,'base stream copy',flush=True);return dst
  tmp.unlink(missing_ok=True)
  inp=['-ss',f"{row['start_frame']/24:.6f}",'-i',V12];vf='fps=24,format=yuv420p'
 else:
  p=R/row['source'];k=row['new_kind']
  if k=='hero':
   # slow camera-like move on a genuine still (not presented as a moving 3D simulation)
   z0,z1=(1.005,1.085) if i%2 else (1.09,1.015)
   vf=f"scale=2560:1440:flags=lanczos,zoompan=z='{z0}+({z1-z0})*on/{dt}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={dt}:s=1920x1080:fps=24"
   inp=['-i',p]
  else:
   sd=float(probe(p)['format']['duration']);vf='scale=1920:1080:flags=lanczos'
   inp=['-i',p]
   # second use begins after the first and focuses on the relevant event.
   if i in (13,22,25,44,48):
    start=sd*.18;end=sd*.97;vf+=f',trim=start={start:.5f}:end={end:.5f},setpts=PTS-STARTPTS';sd=end-start
   vf+=f',setpts={dur/sd:.9f}*PTS,fps=24,tpad=stop_mode=clone:stop_duration=1'
  if k in ('motion','hero'):
   label=row.get('overlay','').replace("'", "’").replace(':','\\:')
   # readable source attribution, not claim of actual facility.
   vf+=f",drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:text='Reconstitution 3D':x=48:y=37:fontsize=24:fontcolor=white:box=1:boxcolor=0x10202D@0.88:boxborderw=12"
   if label:vf+=f",drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:text='{label}':x=(w-tw)/2:y=h-111:fontsize=35:fontcolor=white:box=1:boxcolor=0x10202D@0.85:boxborderw=14"
  if i==53:vf+=f',fade=t=out:st={max(.1,dur-1.2)}:d=1.2'
  vf+=',format=yuv420p'
 tmp=dst.with_suffix('.tmp.mp4')
 run([*inp,'-vf',vf,'-frames:v',dt,'-an','-c:v','libx264','-threads','2','-preset','superfast','-crf','20','-pix_fmt','yuv420p',tmp])
 tmp.replace(dst);finger.write_text(json.dumps(row,ensure_ascii=False));print(i,row['new_kind'],row['asset'],flush=True);return dst
def assemble():
 rows=timeline()
 assert rows[0]['start_frame']==0 and rows[-1]['end_frame']==7200
 assert all(a['end_frame']==b['start_frame'] for a,b in zip(rows,rows[1:]))
 (R/'shot_plan13.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
 with cf.ThreadPoolExecutor(max_workers=4) as ex:clips=list(ex.map(encode,rows))
 (E/'concat.txt').write_text(''.join(f"file '{p.name}'\n" for p in clips))
 run(['-f','concat','-safe','0','-i',E/'concat.txt','-c','copy',E/'picture.mp4'])
 # mix Romain retained byte-for-byte from V12; SRT is synced to the unchanged recording.
 out=OUT/'Airport_V13_Pilote_Romain_1080p.mp4'
 run(['-i',E/'picture.mp4','-i',V12,'-map','0:v','-map','1:a:0','-map','1:s:0','-c','copy','-metadata','title=La Mécanique du Réel | Airport V13','-t','300','-movflags','+faststart',out])
 print(out,flush=True)
if __name__=='__main__':assemble()
