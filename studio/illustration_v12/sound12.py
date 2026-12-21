"""Original foley, synthetic and royalty-free; no ElevenLabs spend.
Layer gently on existing Romain mix; soundtrack follows actual scene timestamps."""
from pathlib import Path
import numpy as np,json,wave,math
R=Path(__file__).resolve().parent;sr=48000;N=300*sr; rng=np.random.default_rng(12); stereo=np.zeros((N,2),dtype='f')
def add(sec,sig,pan=0):
 a=max(0,int(sec*sr));n=min(len(sig),N-a)
 if n>0:stereo[a:a+n]+=sig[:n,None]*np.array([math.sqrt((1-pan)/2), math.sqrt((1+pan)/2)],dtype='f')
def tick(t,pan,level=.017):
 u=np.arange(int(.16*sr))/sr;sig=(rng.normal(0,1,len(u))*.28+np.sin(2*np.pi*(184*u-350*u*u))*.72)*np.exp(-u*29)*level;add(t,sig,pan)
def hum(t,d,level=.010,base=80):
 u=np.arange(int(d*sr))/sr;env=np.minimum(1,np.minimum(u/.24,(d-u)/.4)).clip(0,1)
 sig=(np.sin(2*np.pi*base*u)+.25*np.sin(2*np.pi*base*2*u)+.18*np.sin(2*np.pi*(base+3)*u))*env*level;add(t,sig,0)
def sweep(t,d=1,level=.018):
 u=np.arange(int(d*sr))/sr;env=np.sin(np.pi*u/d)**2;sig=(.5*np.sin(2*np.pi*(95*u+220*u*u))+.5*rng.normal(0,1,len(u)))*env*level;add(t,sig,0)
rows=json.loads((R/'shot_plan.json').read_text())
for r in rows:
 a=r['start_frame']/24;b=r['end_frame']/24;n=r['asset']
 if n in ('pov','network','follow','sort','storage','release'):
  hum(a,b-a,.009,56)
  for t in np.arange(a+.14,b-.1,.42 if n=='pov' else .62):tick(t,.45*math.sin(t*1.7))
 if n in ('scanner','scanreveal'):hum(a,b-a,.01,95);sweep(a+.1,min(1.1,b-a))
 if n in ('load','plane'):hum(a,b-a,.009,47)
 if n in ('hookmap','transfer12','reunion12','tracking12'):sweep(a+.08,.65,.013)
# brief impact when conveyor stopped, then softer mechanics after plot resolution
tick(5.0,0,.04);sweep(200.5,.8,.015)
with wave.open(str(R/'foley.wav'),'wb') as w:w.setparams((2,2,sr,0,'NONE','not compressed'));w.writeframes((np.clip(stereo,-1,1)*32767).astype('<i2').tobytes())
