"""Deterministic original foley layers; no recorded source or generated paid credits.
These are non-diegetic/illustrative cues under reconstructed footage, not evidence.
"""
import wave
from pathlib import Path
import numpy as np
from scipy.signal import butter,sosfilt
R=Path(__file__).resolve().parent;SR=48000;L=300*SR
rng=np.random.default_rng(20);st=np.zeros((L,2),np.float32)
def band(n,lo,hi):
    return sosfilt(butter(3,[lo,hi],btype='bandpass',fs=SR,output='sos'),rng.standard_normal(n))
def add(start,arr,peak,pan=0):
    arr=np.asarray(arr);arr/=max(np.max(abs(arr)),1e-9);arr*=peak
    i=int(round(start*SR));n=min(len(arr),L-i)
    st[i:i+n,0]+=arr[:n]*(1-pan*.25);st[i:i+n,1]+=arr[:n]*(1+pan*.25)
def window(t,d):return np.minimum(1,t/.13)*np.minimum(1,(d-t)/.19)
def roller(start,d,peak):
    t=np.arange(int(SR*d))/SR
    # rolling motor/bearing texture, no loud alarm or fabricated airport recording
    a=band(len(t),80,850)*(.7+.2*np.sin(2*np.pi*3.2*t))
    a+=(.03*np.sin(2*np.pi*76*t)+.016*np.sin(2*np.pi*152*t))
    add(start,a*window(t,d),peak)
def accent(start,d,peak):
    t=np.arange(int(SR*d))/SR;env=np.sin(np.pi*t/d)**2
    add(start,band(len(t),300,2200)*env,peak)
roller(43.38,3.42,.024)
roller(47.0,3.20,.019)
accent(238.27,.22,.017)
accent(239.01,.22,.017)
accent(239.76,.22,.017)
accent(249.83,.35,.019)
# No additional processing of the narration; original master mixed at unity.
outfile=R/'v20'/'foley20.wav'
with wave.open(str(outfile),'wb') as f:
 f.setnchannels(2);f.setsampwidth(2);f.setframerate(SR);f.writeframes((np.clip(st,-1,1)*32767).astype('<i2').tobytes())
print('Foley peak dBFS',20*np.log10(np.max(np.abs(st))),'duration',L/SR)
