"""Validate technical delivery, not artistic/audience quality."""
from pathlib import Path
import json,subprocess as sp,sys
R=Path(__file__).resolve().parent
def validate(rows,video=None):
 f=0;errors=[];counts={};deferred=[]
 for r in rows:
  if r['start_frame']!=f or r['end_frame']<=f:errors.append(f"gap/overlap/empty at {r['index']}")
  d=r['end_frame']-r['start_frame'];f=r['end_frame'];k=r.get('new_kind','base');counts[k]=counts.get(k,0)+d
  if r.get('deferred'):deferred.append({'plan':r['index'],'resource':r['deferred']})
 if f!=7200:errors.append('duration is not 7200 frames')
 info={}
 if video:
  p=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(video)]))
  v=next(s for s in p['streams'] if s['codec_type']=='video');a=next((s for s in p['streams'] if s['codec_type']=='audio'),None);srt=next((s for s in p['streams'] if s['codec_type']=='subtitle'),None)
  info={'dimensions':[v['width'],v['height']],'fps':v['r_frame_rate'],'frames':int(v['nb_frames']),'video_duration':float(v['duration']),'audio_duration':float(a['duration']) if a else 0,'subtitles':bool(srt)}
  if info['dimensions']!=[1920,1080] or info['fps']!='24/1' or info['frames']!=7200 or abs(info['video_duration']-300)>.04:errors.append('video specification')
  if abs(info['audio_duration']-300)>.04 or not srt:errors.append('audio/subtitle specification')
 return {'technical_pass':not errors,'editorial_release_pass':False,'errors':errors,'seconds':{k:round(v/24,3) for k,v in counts.items()},'new_seconds':round(sum(v for k,v in counts.items() if k!='base')/24,3),'deferred':deferred,'video':info}
if __name__=='__main__':
 rows=json.loads((R/'shot_plan13.json').read_text());result=validate(rows,sys.argv[1] if len(sys.argv)>1 else None)
 (R/'qa13.json').write_text(json.dumps(result,indent=2,ensure_ascii=False));print(json.dumps(result,indent=2,ensure_ascii=False));raise SystemExit(0 if result['technical_pass'] else 1)
