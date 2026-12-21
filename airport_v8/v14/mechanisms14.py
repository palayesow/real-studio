"""REAL Studio V14: cause-and-effect close-ups. Generic illustrative equipment; not an OEM model.
Uses V13 original mesh and shader, native resolution, 24 fps. No purchased assets.
"""
from pathlib import Path
import sys,math, numpy as np, subprocess as sp, time
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R.parent/'v13'))
import motion13 as m
V=np.array

def setup(mode):
 m.register('bag',np.load(R.parent/'v10/bag.npy'))
 x=m.Mesh(); x.cube((0,0,-.16),(13,11,.3),m.FLOOR)
 for p in range(-6,7,2):
  x.cube((p,0,.005),(.012,10,.012),(.04,.05,.055,0));x.cube((0,p,.006),(12,.012,.014),(.04,.05,.055,0))
 if mode=='sortclose':
  m.belt(x,[(-5,0,1.0),(0,0,1.0),(4.8,0,1.0)],1.2)
  m.belt(x,[(0,0,1.0),(1.2,-1.65,1.0),(4.8,-3.5,1.0)],1.2)
  # guardrails, drive and steel pusher assembly; visible on opposite side of junction
  for p in [-2.5,-1.8]:
   for y in [-.8,.8]:x.cube((p,y,1.7),(.085,.09,1.45),m.EDGE)
   x.cube((p,0,2.45),(.10,1.8,.13),m.EDGE)
  x.cube((-2.15,0,2.36),(.45,.84,.12),m.STEEL)
  x.cube((-2.15,0,2.28),(.37,.57,.026),m.GLASS)
  x.cube((.1,.98,1.16),(.68,.65,.35),m.STEEL)
  for i in range(7):x.cube((-.18+i*.09,.99,1.36),(.024,.57,.07),m.EDGE)
  paddle=m.Mesh();paddle.cube((0,-.25,0),(.65,.55,.16),m.AMBER);paddle.cylinder((0,.04,0),.076,.50,m.EDGE,(0,1,0));m.register('paddle',paddle.arr())
 elif mode=='bufferclose':
  for z in [1.05,2.20,3.35]:m.belt(x,[(-4.5,0,z),(4.5,0,z)],1.2)
  for a in [-4.6,-1.5,1.5,4.6]:
   for y in [-.75,.75]:x.cube((a,y,1.9),(.10,.12,3.8),m.EDGE);x.cube((a,y,.06),(.26,.26,.12),m.EDGE)
  for a in [-4.6,4.6]:
   x.cube((a,0,3.9),(.13,1.6,.12),m.AMBER)
  for z in [1.45,2.60,3.75]:x.cube((4.65,-.83,z),(.12,.10,.20),m.STEEL)
  lamp=m.Mesh();lamp.cylinder((0,0,0),.075,.11,m.WHITE,(1,0,0));m.register('lamp',lamp.arr());
  # separate outlet indicated schematically, no claim of real routing
  m.belt(x,[(4.5,0,2.2),(5.6,-.35,2.2)],1.2)
 else:raise ValueError(mode)
 m.register('scene14',x.arr())

def frame(mode,f):
 items=[]
 def bag(p,a=0,color=(.55,.014,.022),s=1):items.append(('bag',m.transform(p,a,s),color))
 if mode=='sortclose':
  # blue bag continues along straight route; red bag is guided toward the branch.
  b=-3.9+8.4*f;bag((b,0,1.075),color=(.025,.09,.23),s=.90)
  u=max(0,min(1,(f-.15)/.85));p=m.path_sample([(-4.8,0,1.075),(0,0,1.075),(1.2,-1.65,1.075),(4.6,-3.4,1.075)],u*10.2)
  q=m.path_sample([(-4.8,0,1.075),(0,0,1.075),(1.2,-1.65,1.075),(4.6,-3.4,1.075)],u*10.2+.2)
  bag(p,math.atan2(q[1]-p[1],q[0]-p[0]))
  pulse=max(0,1-abs(f-.57)/.14);items.append(('paddle',m.transform((.1,.78-.43*pulse,1.30)),None))
  eye=(5.2-1.2*f,-6.8-.2*f,5.1);target=(-.25,-.9,1.05);lens=1.55
 else:
  for z in [1.125,2.275,3.425]:
   for a in [-3.4,-1.6,1.8,3.5]:
    if z==2.275 and a>=1.8:continue
    bag((a,0,z),color=(.034,.10,.19) if a>0 else (.17,.13,.06),s=.80)
  u=m.smoothstep(max(0,(f-.38)/.62));bag((-.65+5.85*u,0,2.275))
  eye=(4.5-1.2*f,-8.2,4.8-.5*f);target=(.45,0,2.05);lens=1.6
 return m.drawlist('scene14',items,eye,target,lens,f*8,9)

def main(mode,dur):
 setup(mode);out=R/(mode+'.mp4');p=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{m.W}x{m.H}','-framerate','24','-i','-','-vf','vflip','-an','-c:v','libx264','-threads','2','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',str(out)+'.tmp.mp4'],stdin=sp.PIPE)
 for i in range(round(dur*24)):p.stdin.write(frame(mode,i/(dur*24)))
 p.stdin.close();assert p.wait()==0;Path(str(out)+'.tmp.mp4').replace(out);print(mode,'complete',flush=True)
if __name__=='__main__':main(sys.argv[1],float(sys.argv[2]))
