"""Low-level original foley aligned to visual events, not recorded airport sound."""
import math,wave,numpy as np
from pathlib import Path
R=Path(__file__).resolve().parent;sr=48000;N=300*sr
rng=np.random.default_rng(81);stereo=np.zeros((N,2),np.float32)
def add(t,sig,pan=0):
 a=int(t*sr);n=min(len(sig),N-a)
 if n>0:stereo[a:a+n]+=sig[:n,None]*np.array([math.sqrt((1-pan)/2),math.sqrt((1+pan)/2)],dtype=np.float32)
def tick(t,pan,amp=.018,fr=180):
 u=np.arange(int(.17*sr))/sr
 sig=(.57*np.sin(2*np.pi*(fr*u-260*u*u))+.43*rng.normal(0,1,len(u)))*np.exp(-u*30)*amp
 add(t,sig,pan)
def whirr(t,d,amp=.008,hz=58):
 u=np.arange(int(d*sr))/sr;env=np.minimum(1,np.minimum(u/.22,(d-u)/.45)).clip(0,1)
 add(t,(np.sin(2*np.pi*hz*u)+.25*np.sin(2*np.pi*(hz+3)*u)+.2*np.sin(4*np.pi*hz*u))*env*amp)
def soft(t,d=.66,amp=.015):
 u=np.arange(int(sr*d))/sr;env=np.sin(np.pi*u/d)**2
 add(t,(np.sin(2*np.pi*(80*u+85*u*u))*.7+rng.normal(0,1,len(u))*.3)*env*amp)
# mechanical motifs, not alerts; align with narrative and avoid high level competing with Romain
for a,b in [(38,50),(117,134),(166,172),(179,185),(270,275)]:
 whirr(a,b-a,.0055)
 for t in np.arange(a+.25,b-.2,.58):tick(t,.55*math.sin(t*1.8),.010)
for t in [93.9,101.0,122.3,140.0,166.1,206.3,220.9,275.0]:soft(t,.63,.012)
for t in [228,231,234,240,244,257,263]:tick(t,0,.010,310)
# Tense but subtle pulse during separation; no added music, preserve existing score.
for t in [210,212,214,216,218,219.5]:soft(t,.55,.010)
with wave.open(str(R/'foley13.wav'),'wb') as w:w.setparams((2,2,sr,0,'NONE','not compressed'));w.writeframes((np.clip(stereo,-1,1)*32767).astype('<i2').tobytes())
