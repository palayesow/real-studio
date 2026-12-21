"""Narration-locked tracking illustration. All imagery is reused from our own pilot;
illustrative scene thumbnails, not evidence of any real tracked journey."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import subprocess as sp,io,math
R=Path(__file__).parent;V=R.parent/'v13'/'edit'
F='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';B=F.replace('.ttf','-Bold.ttf')
def font(n,b=False):return ImageFont.truetype(B if b else F,n)
def get(n):
 b=sp.check_output(['ffmpeg','-v','error','-ss','1','-i',str(V/f'{n:02}.mp4'),'-frames:v','1','-vf','scale=384:216','-f','image2pipe','-vcodec','mjpeg','-']);return Image.open(io.BytesIO(b)).convert('RGB')
ims=[get(n) for n in [4,31,43,50]];labels=['Remise au départ','Chargement','Transfert','Restitution'];times=[232.45,234.35,236.05,237.1]
c0=225.;end=238.2083333;count=round((end-c0)*24)
def frame(t):
 im=Image.new('RGB',(1920,1080),(12,21,29));d=ImageDraw.Draw(im)
 d.text((90,85),'LE SUIVI : QUATRE ÉVÉNEMENTS',font=font(48,1),fill=(239,246,248))
 d.text((90,158),'Résolution 753 • compagnies membres de l’IATA',font=font(30),fill=(145,187,201))
 d.line((90,225,1830,225),fill=(70,95,106),width=2)
 for i in range(4):
  x=91+i*455;on=t>=times[i];col=(97,219,165) if on else (110,130,139)
  d.rounded_rectangle((x,305,x+414,805),radius=18,fill=(23,38,49),outline=col,width=3)
  im.paste(ims[i],(x+15,330))
  d.text((x+20,582),labels[i],font=font(29,1),fill=(242,246,248) if on else (132,155,169))
  d.ellipse((x+20,655,x+76,711),outline=col,width=4)
  d.text((x+48,683),'✓' if on else str(i+1),font=font(29,1),fill=col,anchor='mm')
  if on:d.text((x+92,682),'Événement de suivi',font=font(22),fill=col,anchor='lm')
  else:d.text((x+92,682),'Étape à suivre',font=font(22),fill=col,anchor='lm')
 d.text((90,885),'Images d’illustration • le suivi enregistre des événements, pas une position GPS.',font=font(32),fill=(181,207,218))
 return im
p=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','1920x1080','-framerate','24','-i','-','-an','-c:v','libx264','-threads','2','-preset','ultrafast','-crf','20','-pix_fmt','yuv420p',str(R/'tracking14.mp4')],stdin=sp.PIPE)
# Static phase changes avoid rerendering Pillow text every frame.
cache={}
for i in range(count):
 t=c0+i/24;k=sum(t>=v for v in times)
 if k not in cache:cache[k]=frame(t).tobytes()
 p.stdin.write(cache[k])
p.stdin.close();assert p.wait()==0
