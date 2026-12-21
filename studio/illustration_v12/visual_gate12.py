"""REAL Studio causal illustration gate, independent of the render backend.
Editorial scores require human/audience evidence; technically valid != release-ready.
"""
import json, subprocess as sp, argparse
from pathlib import Path
FPS=24
def probe(p):
 return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]))
def check(rows,video=None,threshold=9.5):
 errors=[];warnings=[]; f=0; native=0
 for row in rows:
  i=row['index']
  if row['start_frame']!=f or row['end_frame']<=f:errors.append(f'frame discontinuity {i}')
  if not row.get('intent') or not row.get('narration'):errors.append(f'missing visual intent {i}')
  f=row['end_frame']
  if row['asset'] in {'pov','network','scanner','scanreveal','sort','storage','plane','load','follow','release','hookmap','route12','transfer12','reunion12','load12','trace12','tag12','tracking12'}:native+=row['end_frame']-row['start_frame']
  if 'score' not in row:warnings.append(f'plan {i}: editorial judgement not independently validated')
  elif row['score']<threshold:warnings.append(f'plan {i}: target not met')
 if f!=7200:errors.append('duration is not exactly 7200 frames')
 meta={}
 if video:
  p=probe(video);v=next(x for x in p['streams'] if x['codec_type']=='video');a=next((x for x in p['streams'] if x['codec_type']=='audio'),None)
  meta={'width':v['width'],'height':v['height'],'fps':v['r_frame_rate'],'frames':v.get('nb_frames'),'duration':float(v['duration']),'audio':a is not None}
  if (v['width'],v['height'])!=(1920,1080) or v['r_frame_rate']!='24/1':errors.append('output format')
  if abs(float(v['duration'])-300)>.04 or int(v.get('nb_frames',0))!=7200:errors.append('output length')
  if not a:errors.append('missing audio')
 return dict(structural_pass=not errors,release_pass=not errors and not warnings,errors=errors,warnings=warnings,native_new_seconds=native/FPS,video=meta)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('timeline');p.add_argument('--video');p.add_argument('--output');a=p.parse_args()
 result=check(json.loads(Path(a.timeline).read_text()),a.video);data=json.dumps(result,ensure_ascii=False,indent=2);print(data)
 if a.output:Path(a.output).write_text(data)
 raise SystemExit(0 if result['structural_pass'] else 1)
