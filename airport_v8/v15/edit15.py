"""V15 exact-frame assembly. Reuses V14 assets, adds cargo comparison and unloading.
All output clips H264 no B frames, same 1080p/24 time base; no full master re-encode.
"""
import json,subprocess as sp,concurrent.futures as cf,time,os,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent;V=R.parent/'v14';P=R.parent/'v13';E=R/'edit';E.mkdir(exist_ok=True)
BASE=Path(os.environ.get('AIRPORT_V14','/mnt/data/Airport_V14_Pilote_Romain_1080p.mp4'));OUT=Path(os.environ.get('AIRPORT_V15_OUT','/mnt/data/Airport_V15_Pilote_Romain_1080p.mp4'))
rows=json.loads((V/'shot_plan14.json').read_text())
def run(a):sp.run(['ffmpeg','-v','error','-nostdin','-y','-filter_threads','1',*map(str,a)],check=True)
def probe(p):return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]))
def source(r):
 i=r['index']
 if i in (40,41):return V/'edit'/f'{i:02}_tracking.mp4'
 if r['v14_kind']=='retained':return P/'edit'/f'{i:02}.mp4'
 return V/'edit'/f'{i:02}.mp4'
# Use clean V13 footage on several overannotated shots; no new claim on source.
CLEAN={3,7,9,11,12,17,19,20,23,26,27,29,33,38,39,43,44,46,47,51,52}
def build():
 out=[]
 def add(a,b,kind,p,label='',offset=0):
  out.append({'start_frame':a,'end_frame':b,'kind':kind,'source':str(p),'label':label,'offset':offset})
 for r in rows:
  i=r['index'];a=r['start_frame'];b=r['end_frame']
  if i==30:
   add(a,4219,'trim',source(r),offset=0);add(4219,4311,'still',R/'uld15.png','Chargement par conteneur • vue de principe')
  elif i==31:
   add(4311,4384,'still',R/'bulk15.png','Chargement direct • vue de principe')
   add(4384,4514,'retime',P/'edit'/'32.mp4','Disposition des bagages • schéma')
  elif i==32:continue
  elif i==34:add(a,b,'gate',R/'gate15.mp4','')
  elif i==35:add(a,b,'motion',R/'unload.mp4','Reconstitution 3D • déchargement')
  elif i==22:add(a,b,'retime',P/'edit'/'22.mp4','') # restore explanatory path, avoid same new sort shot twice
  elif i==48:add(a,b,'retime',P/'edit'/'48.mp4','') # alternate, no repeated new buffer camera
  elif i in CLEAN:add(a,b,'clean',P/'edit'/f'{i:02}.mp4')
  else:add(a,b,'preserved',source(r))
 assert out[0]['start_frame']==0 and out[-1]['end_frame']==7200 and all(a['end_frame']==b['start_frame'] for a,b in zip(out,out[1:]))
 for i,r in enumerate(out):r['index']=i
 return out
def gate():
 # clear original 2D wayfinding schematic, no airport-specific map.
 import math
 f='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';B=f.replace('.ttf','-Bold.ttf')
 def font(s,b=0):return ImageFont.truetype(B if b else f,s)
 p=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','24','-i','-','-an','-c:v','libx264','-threads','2','-preset','ultrafast','-crf','21','-pix_fmt','yuv420p',str(R/'gate15.mp4')],stdin=sp.PIPE)
 for i in range(121):
  t=i/120;im=Image.new('RGB',(1920,1080),(14,26,35));d=ImageDraw.Draw(im)
  d.text((96,76),'CORRESPONDANCE',font=font(52,1),fill=(240,245,247));d.text((96,146),'Le passager change de porte',font=font(31),fill=(153,190,204))
  d.rounded_rectangle((130,323,1790,825),radius=35,fill=(26,43,55),outline=(86,119,132),width=3)
  for x in range(190,1700,175):
   d.rounded_rectangle((x,340,x+112,440),radius=12,fill=(56,76,91));d.rounded_rectangle((x,706,x+112,807),radius=12,fill=(56,76,91))
  x0=280;x1=1600;y=575;d.line((x0,y,x1,y),fill=(75,104,117),width=18);x=x0+(x1-x0)*t;d.line((x0,y,x,y),fill=(102,220,228),width=18)
  for a,l in [(x0,'Arrivée vol 1'),(x1,'Porte vol 2')]:
   d.ellipse((a-38,y-38,a+38,y+38),fill=(19,30,40),outline=(102,220,228),width=5);d.text((a,665),l,font=font(35,1),fill=(238,245,247),anchor='mm')
  d.ellipse((x-18,y-97,x+18,y-61),fill=(102,220,228));d.line((x,y-60,x,y-14),fill=(102,220,228),width=12);d.line((x-30,y-46,x+30,y-46),fill=(102,220,228),width=12);d.line((x-24,y+20,x,y-14,x+24,y+20),fill=(102,220,228),width=12)
  d.text((98,965),'Schéma fictif, sans représentation d’un aéroport précis.',font=font(25),fill=(149,169,180))
  p.stdin.write(im.tobytes())
 p.stdin.close();assert p.wait()==0
def enc(r):
 a,b=r['start_frame'],r['end_frame'];n=b-a;z=r['index'];kind=r['kind'];src=Path(r['source']);dst=E/f'{z:02}.mp4'
 if dst.exists() and probe(dst)['streams'][0].get('nb_frames')==str(n):return dst
 if not src.exists():raise FileNotFoundError(src)
 label=r['label'];ft='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
 args=[];vf='format=yuv420p,setpts=N/(24*TB)'
 if kind=='still':
  # Show actual new Cycles still with slow camera crop; not claimed as moving 3D.
  clean=R/(src.stem+'_clean.png')
  if not clean.exists():run(['-i',src,'-vf','nlmeans=s=1.7:p=7:r=9','-frames:v','1',clean])
  args=['-i',clean];vf=f"scale=2240:1260,zoompan=z='1.015+0.045*on/{n}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={n}:s=1920x1080:fps=24,format=yuv420p"
 elif kind in ('motion','retime','gate'):
  d=float(probe(src)['streams'][0]['duration']);args=['-i',src];vf=f'setpts={n/24/d:.9f}*PTS,fps=24,tpad=stop_mode=clone:stop_duration=1,format=yuv420p'
 else:
  args=['-i',src];s=probe(src)['streams'][0]
  if kind!='trim' and s.get('has_b_frames')==0 and s.get('pix_fmt')=='yuv420p' and s.get('time_base')=='1/12288' and int(s.get('nb_frames',-1))==n:
   run([*args,'-map','0:v','-an','-c','copy','-bsf:v','setts=pts=N*512:dts=N*512:duration=512',dst]);return dst
  vf='scale=1920:1080:in_range=auto:out_range=tv,format=yuv420p,setpts=N/(24*TB)'
 if label:vf+=f",drawtext=fontfile={ft}:text='{label}':fontsize=36:fontcolor=white:box=1:boxcolor=0x101e29@0.88:boxborderw=14:x=(w-tw)/2:y=h-116"
 tmp=dst.with_suffix('.tmp.mp4')
 run([*args,'-vf',vf,'-frames:v',n,'-an','-c:v','libx264','-threads','2','-preset','ultrafast','-crf','23','-pix_fmt','yuv420p','-r','24','-fps_mode','cfr',tmp])
 s=probe(tmp)['streams'][0];assert int(s['nb_frames'])==n,(z,s['nb_frames'],n);assert s['has_b_frames']==0 and s['time_base']=='1/12288'
 run(['-i',tmp,'-c','copy','-bsf:v','setts=pts=N*512:dts=N*512:duration=512',dst]);tmp.unlink();return dst
def main():
 plan=build();(R/'shot_plan15.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2))
 if not (R/'gate15.mp4').exists():gate()
 ready=[r for r in plan if Path(r['source']).exists()];pending=[r for r in plan if r not in ready]
 with cf.ThreadPoolExecutor(max_workers=3) as x:
  for p in x.map(enc,ready):print(p.name,flush=True)
  while pending:
   ok=[r for r in pending if Path(r['source']).exists()]
   if not ok:time.sleep(3);continue
   for p in x.map(enc,ok):print(p.name,flush=True)
   pending=[r for r in pending if r not in ok]
 clips=[E/f"{r['index']:02}.mp4" for r in plan]
 (E/'concat.txt').write_text(''.join(f"file '{p.resolve()}'\n" for p in clips))
 # All output files are no-B-frame and packet normalized before concat; final remux assignments verify duration.
 tmp=OUT.with_suffix('.tmp.mp4');run(['-f','concat','-safe','0','-i',E/'concat.txt','-i',BASE,'-map','0:v','-map','1:a:0','-map','1:s:0','-c','copy','-bsf:v','setts=pts=N*512:dts=N*512:duration=512','-t','300','-movflags','+faststart','-metadata','title=La Mécanique du Réel | Airport V15',tmp])
 s=probe(tmp)['streams'];v=s[0];a=s[1];valid=int(v['nb_frames'])==7200 and float(v['duration'])==300 and float(a['duration'])==300 and v['avg_frame_rate']=='24/1' and v['width']==1920 and v['height']==1080 and any(s['codec_type']=='subtitle' for s in s)
 result={'technical_pass':valid,'video_duration':float(v['duration']),'audio_duration':float(a['duration']),'frames':int(v['nb_frames']),'fps':v['avg_frame_rate'],'resolution':[v['width'],v['height']],'shots':len(plan),'new_still_motion_graph_seconds':round(sum(r['end_frame']-r['start_frame'] for r in plan if r['kind'] in ('still','motion','gate'))/24,3),'editorial_pass':False}
 (R/'qa15.json').write_text(json.dumps(result,indent=2));print(result,flush=True);assert valid;tmp.replace(OUT)
if __name__=='__main__':main()
