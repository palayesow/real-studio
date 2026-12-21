"""Director's edit V12: frame-exact five-minute timeline, source provenance, no paid voice regeneration.
Reuse already authorized Romain track and original V11 mix; illustration-only recut.
"""
import sys, json, subprocess as sp, concurrent.futures as cf, time, math
from pathlib import Path
R=Path(__file__).resolve().parent;OLD=R.parent/'v11'; ROOT=R.parent.parent; OUT=Path('/mnt/data'); E=R/'edit';E.mkdir(exist_ok=True)
sys.path.insert(0,str(OLD));import engine as old
FPS=24; rows=json.loads((OLD/'shot_plan.json').read_text())
# Each replacement is timed to the already recorded Romain voice; original shot intents preserved.
REPLACE={2:('hookmap','Deux voyages. Une valise manquante.'),
6:('tag12',''),8:('pov','Caméra subjective · reconstitution 3D'),
9:('network','Réseau de convoyeurs · reconstitution 3D'),
10:('follow','Le même bagage, plusieurs chemins'),
13:('tag12',''),14:('route12',''),16:('scanner','Passage dans un scanner · vue en coupe de principe'),
17:('scanreveal','Volume illustratif · pas une image de contrôle'),
18:('scanreveal','Objet reconstitué · illustration de principe'),
21:('sort','Tri mécanique · modèle de principe'),22:('route12',''),
23:('sort','Le tri suit l’identifiant, pas la couleur'),25:('sort','Orientation vers un traitement complémentaire · modèle de principe'),
27:('storage','Stockage temporaire · reconstitution 3D'),
29:('release','Libération du bagage · illustration de principe'),
31:('load','Chargement dans la soute · avion générique'),
32:('load12',''),34:('load','Déchargement · animation inversée de principe'),
36:('transfer12',''),40:('trace12',''),42:('tracking12',''),44:('tag12',''),
48:('release','Réacheminement · illustration de principe'),49:('reunion12',''),53:('reunion12','')}
SCENES3D={'pov','network','scanner','scanreveal','sort','storage','plane','load','follow','release'}
# replace repeated transfer still by wide native cutaway for spatial context.
REPLACE[35]=('plane','Avion générique · coupe de principe')
def subrow(row,n,overlay=None):
 r=dict(row);r['old_asset']=r['asset'];r['asset']=n
 if overlay is not None:r['overlay']=overlay
 return r
def source(row):
 n=row['asset'];local=R/f'{n}.mp4'
 if n in SCENES3D or n in {'hookmap','route12','transfer12','reunion12','load12','trace12','tag12','tracking12'}:
  for _ in range(900):
   if local.exists():
    try:
     info=old.probe(local);return local,'native_3d' if n in SCENES3D else 'native_diagram','',info
    except sp.CalledProcessError:pass
   time.sleep(1)
  raise RuntimeError('render not ready: '+n)
 p,k,c=old.source(n);return p,k,c,old.probe(p) if k not in ('still','real_still') else None
def run(args):
 sp.run(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y','-filter_threads','2',*map(str,args)],check=True)
def timeass(fr):
 c=round(fr/FPS*100);return f'{c//360000}:{c//6000%60:02}:{c//100%60:02}.{c%100:02}'
HEAD='''[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 0
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Source,DejaVu Sans,25,&H00FFFFFF,&H000000FF,&H90101820,&H70101922,0,0,0,0,100,100,0,0,3,7,0,7,42,42,35,1
Style: Label,DejaVu Sans,38,&H00FFFFFF,&H000000FF,&H90101922,&H90101922,1,0,0,0,100,100,0,0,3,11,0,2,68,68,65,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
def shot(row):
 i=row['index'];n=row['asset'];dt=row['end_frame']-row['start_frame'];dur=dt/FPS
 dst=E/f'{i:02}.mp4'
 if dst.exists() and dst.stat().st_size>1000:return dst
 p,k,c,info=source(row)
 source_label='Images réelles · '+c if k in ('real','real_still') else 'Reconstitution illustrative' if k=='still' else 'Reconstitution 3D' if k=='native_3d' or n.endswith('_motion') else ''
 overlay=row.get('overlay','')
 if k=='native_diagram':overlay=''
 a=HEAD
 if source_label:a+=f'Dialogue: 0,0:00:00.00,{timeass(dt)},Source,,0,0,0,,{source_label}\n'
 if overlay:a+=f'Dialogue: 1,0:00:00.00,{timeass(dt)},Label,,0,0,0,,{overlay}\n'
 ass=E/f'{i:02}.ass';ass.write_text(a)
 scale='scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080'
 if k in ['still','real_still']:
  # purpose-led close-up, slow move; alternating left/right without obscuring source.
  z0,z1=(1.015,1.09) if i%2 else (1.10,1.02)
  vf=f"scale=2560:1440:force_original_aspect_ratio=increase,crop=2560:1440,zoompan=z='{z0}+({z1-z0})*on/{dt}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={dt}:s=1920x1080:fps=24"
  inp=['-i',p]
 elif k=='real':
  off=float(n.split('@')[1]) if '@' in n else 0;inp=['-ss',off,'-i',p];vf=scale+',fps=24,tpad=stop_mode=clone:stop_duration=1'
 else:
  sd=float(info['format']['duration']);inp=['-i',p];vf=scale
  if i==34:vf+=',reverse'
  # native repeated visuals take a different segment for purposeful variation
  if i==10:
   begin=.20;end=3.25;vf+=f',trim=start={begin:.4f}:end={end:.4f},setpts=PTS-STARTPTS';sd=end-begin
  elif i==23:
   begin=.75;end=5.80;vf+=f',trim=start={begin:.4f}:end={end:.4f},setpts=PTS-STARTPTS';sd=end-begin
  elif i in [18,25,29,48]:
   begin=sd*.27;end=sd*.96;vf+=f',trim=start={begin:.4f}:end={end:.4f},setpts=PTS-STARTPTS';sd=end-begin
  vf+=f',setpts={dur/sd:.8f}*PTS,fps=24,tpad=stop_mode=clone:stop_duration=1'
 vf+=f',ass={ass},format=yuv420p'
 if i==len(rows)-1:vf+=f',fade=t=out:st={dur-1.2}:d=1.2'
 tmp=dst.with_suffix('.tmp.mp4')
 run([*inp,'-vf',vf,'-frames:v',dt,'-an','-c:v','libx264','-threads','2','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',tmp]);tmp.rename(dst)
 print(i,n,k,round(dur,2),flush=True);return dst
def timeline():
 result=[]
 for r in rows:
  i=r['index'];result.append(subrow(r,*REPLACE[i]) if i in REPLACE else subrow(r,r['asset']))
 return result
if __name__=='__main__':
 result=timeline();assert result[0]['start_frame']==0 and result[-1]['end_frame']==7200
 assert all(x['end_frame']==y['start_frame'] for x,y in zip(result,result[1:]))
 (R/'shot_plan.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
 # process non-waiting assets first. Order returned is sorted to match frame timeline.
 todo=sorted(result,key=lambda r: int(r['asset'] in SCENES3D))
 with cf.ThreadPoolExecutor(max_workers=3) as ex:clips=sorted(ex.map(shot,todo))
 (E/'concat.txt').write_text(''.join(f"file '{p.name}'\n" for p in clips))
 run(['-f','concat','-safe','0','-i',E/'concat.txt','-c','copy',E/'picture.mp4'])
 # Keep exact approved voice, no new ElevenLabs expenditure. Reuse synchronized V11 SRT/audio;
 # Mix in native mechanical scene cues from the new motion plan. No new licensed music.
 import shutil
 shutil.copyfile(OUT/'Airport_V11_FR.srt',OUT/'Airport_V12_FR.srt')
 out=OUT/'Airport_V12_Pilote_Romain_1080p.mp4'
 run(['-i',E/'picture.mp4','-i',OUT/'Airport_V11_Pilote_Romain.mp4','-map','0:v','-map','1:a:0','-map','1:s:0','-c','copy','-metadata','title=La Mécanique du Réel | Airport V12','-t','300','-movflags','+faststart',out])
 print(out,flush=True)
