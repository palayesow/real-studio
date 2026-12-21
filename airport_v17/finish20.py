"""Finalize a short CPU Cycles shot; validate source frames before interpolation."""
import subprocess as sp
from pathlib import Path
from PIL import Image
import hashlib,json
R=Path(__file__).resolve().parent; D=R/'v19'/'roller20_motion'; W=R/'work'
def validate(d,expected,size):
 files=sorted(d.glob('*.png'))
 assert len(files)==expected,(len(files),expected)
 hashes=set()
 for i,p in enumerate(files):
  assert p.name==f'{i:04d}.png'
  with Image.open(p) as im:
   assert im.size==size,(p,im.size,size)
   im.verify()
  hashes.add(hashlib.sha256(p.read_bytes()).hexdigest())
 assert len(hashes)==expected,'duplicated frames'
 return dict(native_frames=len(files),native_resolution=list(size),unique_frames=len(hashes))
def main():
 stats=validate(D,16,(960,540));stats.update(native_fps=8,display_fps=24,display_resolution=[1920,1080],samples=8,interpolated=True)
 (R/'v20'/'cycles_qa.json').write_text(json.dumps(stats,indent=2))
 f="nlmeans=s=7:p=7:r=15,hqdn3d=1.2:1:1.5:1.5,tpad=stop_mode=clone:stop_duration=0.5,minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,scale=1920:1080:flags=lanczos,drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:text=Reconstitution 3D - Cycles:fontsize=36:fontcolor=white:box=1:boxcolor=0x101a24@0.85:boxborderw=12:x=(w-tw)/2:y=h-110,format=yuv420p"
 sp.run(['ffmpeg','-v','error','-y','-framerate','8','-i',str(D/'%04d.png'),'-vf',f,'-frames:v','48','-an','-c:v','libx264','-threads','3','-preset','veryfast','-crf','19','-bf','0','-video_track_timescale','12288',str(W/'roller20_cycles.mp4')],check=True)
if __name__=='__main__':main()
