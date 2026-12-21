from pathlib import Path
import subprocess as sp, json, wave, numpy as np, math
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'edit';OUT.mkdir(exist_ok=True)
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
REG='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FPS=24; W=1280; H=720
titles=['Où disparaît ta valise ?','À hauteur de valise','Le convoyeur','Le réseau invisible','Une identité unique','Suivre son trajet','Le contrôle','Voir sans ouvrir','Contrôle complémentaire','Le tri vers le bon vol','Le retour au tapis','Et si elle ne revenait pas ?']
sub=['RECONSTITUTION 3D','CAMÉRA SUBJECTIVE','RECONSTITUTION 3D','RECONSTITUTION 3D','ÉTIQUETTE BAGAGE','TRAÇABILITÉ','RECONSTITUTION 3D','SCHÉMA SIMPLIFIÉ · NON À L’ÉCHELLE','RECONSTITUTION 3D','ORIENTATION DES BAGAGES','IMAGES RÉELLES · MAURICE','RECONSTITUTION 3D']
def run(args):sp.run(['ffmpeg','-hide_banner','-loglevel','error','-y',*map(str,args)],check=True)
def esc(t):return t.replace('\\','\\\\').replace(':','\\:').replace("'",'’').replace('%','\\%')
def textfilter(t,font,size,x,y,color='white',alpha='1'):
 return f"drawtext=fontfile={font}:text='{esc(t)}':fontsize={size}:fontcolor={color}:x={x}:y={y}:alpha='{alpha}'"
def overlays(i,part,real=False):
 # lower third with minimal information; first shot only gets title.
 lab=sub[i] if real or i!=10 else 'RECONSTITUTION 3D'
 lab=lab if i!=10 or real else 'RECONSTITUTION 3D'
 main=titles[i]
 return [
 "drawbox=x=0:y=0:w=iw:h=85:color=black@0.22:t=fill",
 "drawbox=x=42:y=38:w=5:h=28:color=0xE2B05B:t=fill",
 textfilter(lab,REG,19,58,40,'0xF5F5F5'),
 "drawbox=x=0:y=590:w=iw:h=130:color=black@0.48:t=fill",
 textfilter(main,FONT,36,55,622),
 textfilter('LA MÉCANIQUE DU RÉEL',REG,15,56,673,'0xE2B05B'),
 *([textfilter('Benoît Prieur · Wikimedia Commons · CC0',REG,16,'w-tw-45',674)] if real else []),
 ]
def clip(i,part,dur,real=False):
 name=f'{i+1:02}{part}'
 output=OUT/f'{name}.mp4'
 if part=="b" and i in (3,5,9) and output.exists():return output
 if real:
  filt=['scale=1280:720:force_original_aspect_ratio=increase','crop=1280:720','fps=24',*overlays(i,part,True),'format=yuv420p']
  run(['-ss','2','-i',ROOT/'arrival.webm','-t',dur,'-an','-vf',','.join(filt),'-c:v','libx264','-preset','veryfast','-crf','19',output])
 else:
  infile=ROOT/'frames'/f'{name}.png'
  if not infile.exists():infile=ROOT/'frames'/f'{i+1:02}a.png'
  graded=OUT/f'{name}-graded.png'
  run(['-i',infile,'-vf','nlmeans=s=8:p=7:r=11,eq=contrast=1.08:brightness=-0.045:saturation=1.06:gamma=0.94','-frames:v','1',graded])
  infile=graded
  z="1.02+0.07*on/"+str(int(dur*FPS)) if part=='a' else "1.09-0.05*on/"+str(int(dur*FPS))
  filt=['scale=1920:1080',f"zoompan=z='{z}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={round(dur*FPS)}:s=1280x720:fps=24",*overlays(i,part),'format=yuv420p']
  run(['-i',infile,'-t',dur,'-vf',','.join(filt),'-c:v','libx264','-preset','veryfast','-crf','19',output])
 return output
# 120 seconds exactly; two distinct compositions per beat.
clips=[]
for i in range(12):
 clips.append(clip(i,'a',4 if i==10 else 5))
 clips.append(clip(i,'b',6 if i==10 else 5,real=(i==10)))
listing=OUT/'concat.txt';listing.write_text(''.join(f"file '{p.name}'\n" for p in clips))
run(['-f','concat','-safe','0','-i',listing,'-c','copy',OUT/'video.mp4'])
# Process each original French narration segment. Fit to beat, retaining breathing room.
sr=48000; full=np.zeros(sr*120,dtype=np.float32)
for i in range(12):
 wav=ROOT/f'voice{i:02}.wav'
 dur=float(sp.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(wav)]))
 speed=max(1,dur/9.25)
 data=sp.check_output(['ffmpeg','-v','error','-i',str(wav),'-af',f'atempo={speed},highpass=f=85,lowpass=f=7700,acompressor=threshold=0.16:ratio=2','-f','f32le','-ac','1','-ar',str(sr),'-'])
 a=np.frombuffer(data,dtype=np.float32);a=a/(np.max(np.abs(a))+1e-6)*.53
 start=int(sr*(i*10+.32));a=a[:min(len(a),len(full)-start)];full[start:start+len(a)]+=a
# Original sound effects: mechanical low-frequency hum, subtle rhythmic clicks, transition whooshes, scan beeps.
rng=np.random.default_rng(42);t=np.arange(len(full))/sr
bed=.017*np.sin(2*np.pi*52*t)+.010*np.sin(2*np.pi*104*t)+.005*np.sin(2*np.pi*156*t)
bed+=rng.normal(0,.006,len(full))
# tension develops gradually with understated low musical tones
bed+=.013*np.sin(2*np.pi*110*t)*(0.55+.45*np.sin(2*np.pi*.07*t))
for sec in np.arange(0,120,.5):
 idx=int(sec*sr);n=min(int(.075*sr),len(full)-idx);u=np.arange(n)/sr
 bed[idx:idx+n]+=.022*np.sin(2*np.pi*230*u)*np.exp(-u*65)
for sec in (9.7,19.7,29.7,39.7,49.7,59.7,69.7,79.7,89.7,99.7,109.7):
 idx=int(sec*sr);n=int(.27*sr);u=np.arange(n)/sr
 bed[idx:idx+n]+=.035*rng.normal(0,1,n)*np.sin(np.pi*u/.27)**2
for sec in (43,53,72,76,93):
 idx=int(sec*sr);n=int(.13*sr);u=np.arange(n)/sr
 bed[idx:idx+n]+=.075*np.sin(2*np.pi*940*u)*np.sin(np.pi*u/.13)**2
fade=np.minimum(1,np.minimum(t/.35,(120-t)/.8));mix=np.clip((full+bed)*fade,-.95,.95)
with wave.open(str(OUT/'mix.wav'),'wb') as f:
 f.setnchannels(1);f.setsampwidth(2);f.setframerate(sr);f.writeframes((mix*32767).astype('<i2').tobytes())
run(['-i',OUT/'video.mp4','-i',OUT/'mix.wav','-c:v','copy','-af','loudnorm=I=-16:TP=-1.5:LRA=9','-c:a','aac','-b:a','192k','-movflags','+faststart','-t','120',ROOT/'Airport_V6_Pilote.mp4'])
lines=json.loads((ROOT/'voice.json').read_text())
def ts(v):
 ms=round(v*1000);return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
(ROOT/'Airport_V6.srt').write_text(''.join(f'{i+1}\n{ts(i*10+.32)} --> {ts(i*10+9.7)}\n{line}\n\n' for i,line in enumerate(lines)))
