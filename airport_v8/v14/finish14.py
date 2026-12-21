"""Final cue-locked replacement and technical gate."""
import json,subprocess as sp,sys,time
from pathlib import Path
import edit14 as e
R=Path(__file__).parent;E=R/'edit'
while not (R/'shot_plan14.json').exists() or not e.OUT.exists() or not (R/'tracking14.mp4').exists():time.sleep(2)
# Wait for the initial assembly to finish; use staging for atomic master.
while 'Airport_V14_Pilote_Romain_1080p.mp4' not in (R/'edit.log').read_text():time.sleep(2)
plan=json.loads((R/'shot_plan14.json').read_text())
for i,start,frames in [(40,0,244),(41,244,73)]:
 dst=E/f'{i:02}_tracking.mp4'
 e.run(['-ss',str(start/24),'-i',R/'tracking14.mp4','-frames:v',frames,'-an','-c:v','libx264','-threads','2','-preset','ultrafast','-crf','20','-pix_fmt','yuv420p',dst])
 plan[i].update(v14_kind='cue_tracking',v14_source='tracking14.mp4',v14_evidence=[[232.45,'Remise',''],[234.35,'Chargement',''],[236.05,'Transfert',''],[237.1,'Restitution','']])
(R/'shot_plan14.json').write_text(json.dumps(plan,indent=2,ensure_ascii=False))
clips=[]
for r in plan:
 i=r['index']
 if i in (40,41):p=E/f'{i:02}_tracking.mp4'
 elif r['v14_kind']=='retained':p=e.V/'edit'/f'{i:02}.mp4'
 else:p=E/f'{i:02}.mp4'
 # Normalize older full-range clips before concatenation. Mixed pixel formats can reset filters.
 meta=e.probe(p)['streams'][0]
 if meta.get('pix_fmt')!='yuv420p':
  correct=E/f'{i:02}_normalised.mp4'
  e.run(['-i',p,'-vf','scale=1920:1080:in_range=auto:out_range=tv,format=yuv420p,setpts=N/(24*TB)','-frames:v',r['end_frame']-r['start_frame'],'-an','-c:v','libx264','-threads','4','-preset','ultrafast','-crf','21','-pix_fmt','yuv420p',correct]);p=correct
 clips.append(p)
(E/'concat_final.txt').write_text(''.join(f"file '{p.resolve()}'\n" for p in clips))
e.run(['-f','concat','-safe','0','-i',E/'concat_final.txt','-c','copy',E/'picture_final.mp4'])
tmp=e.OUT.with_suffix('.tmp.mp4')
e.run(['-threads','4','-reinit_filter','0','-i',E/'picture_final.mp4','-i',e.BASE,'-map','0:v','-map','1:a:0','-map','1:s:0','-vf','format=yuv420p,setpts=N/(24*TB)','-frames:v','7200','-c:v','libx264','-threads','6','-preset','ultrafast','-crf','23','-pix_fmt','yuv420p','-fps_mode','passthrough','-c:a','copy','-c:s','copy','-movflags','+faststart','-metadata','title=La Mécanique du Réel | Airport V14',tmp]);tmp.replace(e.OUT)
# Output from ultrafast is no-B-frame H.264; normalize each packet timestamp precisely.
source=e.probe(e.OUT)['streams'][0]
assert source['has_b_frames']==0 and source['time_base']=='1/12288'
final=e.OUT.with_suffix('.mux.mp4')
e.run(['-i',e.OUT,'-i',e.BASE,'-map','0:v','-map','1:a:0','-map','1:s:0','-c','copy','-bsf:v','setts=pts=N*512:dts=N*512:duration=512','-t','300','-movflags','+faststart',final]);final.replace(e.OUT)
m=e.probe(e.OUT);v=next(s for s in m['streams'] if s['codec_type']=='video');a=next(s for s in m['streams'] if s['codec_type']=='audio')
valid=(v['width']==1920 and v['height']==1080 and int(v['nb_frames'])==7200 and float(v['duration'])==300 and float(a['duration'])==300 and any(s['codec_type']=='subtitle' for s in m['streams']))
result={'technical_pass':valid,'editorial_pass':False,'resolution':[v['width'],v['height']],'frames':int(v['nb_frames']),'video_duration':float(v['duration']),'audio_duration':float(a['duration']),'fps':v['r_frame_rate'],'audio_reused':True,'subtitles':True,'changes_seconds':sum(r['end_frame']-r['start_frame'] for r in plan if r['v14_kind']!='retained')/24,'new_motion_seconds':sum(r['end_frame']-r['start_frame'] for r in plan if r['v14_kind']=='new_motion')/24,'tracking_seconds':317/24}
(R/'qa14.json').write_text(json.dumps(result,indent=2));print(result,flush=True)
if not valid:raise ValueError('Rendering specs not met')
