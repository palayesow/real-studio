"""Evidence-led animated tracking visual. Source: IATA Resolution 753.
The example is fictional; no operational airport layout, exact times or GPS claim.
Native 1920x1080 24fps. Text sized for TV; no text smaller than 37px.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import subprocess as sp, math
R=Path(__file__).resolve().parent; W=R/'work'
WIDTH,HEIGHT=1920,1080;FPS=24
START,END=5717,6112 # 03:58.2083–04:14.6667
BG='#101923'; WHITE='#f0f4f8'; DIM='#aab9c7'; CYAN='#70d3dc'; RED='#ee6269'; GOLD='#e7b660'
def font(n,b=True):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',n)
F={n:font(n) for n in [37,42,46,52,58,68,84]}
def txt(d,x,y,s,n=46,c=WHITE,anchor='la'):d.text((x,y),s,font=F[n],fill=c,anchor=anchor)
def pill(d,x,y,w,h,colour,text):
 d.rounded_rectangle((x,y,x+w,y+h),radius=16,fill='#1e313e',outline=colour,width=3)
 txt(d,x+w/2,y+h/2,text,42,colour,'mm')
def bag(d,x,y,scale=1,fill=RED):
 z=lambda a:round(a*scale);d.rounded_rectangle((x-z(54),y-z(34),x+z(54),y+z(39)),radius=z(9),fill=fill,outline='#f9a4a4',width=z(3))
 d.rounded_rectangle((x-z(17),y-z(48),x+z(17),y-z(32)),radius=z(6),outline=fill,width=z(6))
 for off in [-33,0,33]:d.line((x+z(off),y-z(27),x+z(off),y+z(32)),fill='#ad3c47',width=z(3))
 for off in [-37,37]:d.ellipse((x+z(off)-z(5),y+z(38),x+z(off)+z(5),y+z(48)),fill=DIM)
def check(d,x,y):
 d.ellipse((x-39,y-39,x+39,y+39),fill='#20434a',outline=CYAN,width=4)
 d.line([(x-18,y),(x-4,y+14),(x+22,y-15)],fill=CYAN,width=7,joint='curve')
def dash(d,x1,x2,y,color=GOLD):
 for x in range(int(x1),int(x2),31):d.line((x,y,min(x+16,x2),y),fill=color,width=5)
def smooth(x):x=max(0,min(1,x));return x*x*(3-2*x)
def frame(t):
 im=Image.new('RGB',(WIDTH,HEIGHT),BG);d=ImageDraw.Draw(im)
 # shared headings, ample safe zones
 txt(d,110,85,'LE SUIVI DU BAGAGE',37,CYAN)
 txt(d,110,150,'Des traces, pas une position GPS.',68)
 txt(d,110,250,'Exemple fictif • standard IATA, résolution 753',37,DIM)
 d.line((110,312,1810,312),fill='#314251',width=2)
 xs=[240,705,1170,1640];y=520
 labs=['Remise','Chargement','Transfert','Restitution']
 # First three events confirmed, fourth pending. During the reveal, show separate next flight as a second hypothetical event.
 if t<6.083:
  # Three illustrative digital receipts; each revealed on the narration.
  for i,(x,lab) in enumerate(zip([120,696,1272],['Remise','Chargement','Transfert'])):
   active=t>=i*.75
   d.rounded_rectangle((x,365,x+528,755),radius=28,fill='#1c2c39',outline=CYAN if active else '#445363',width=4)
   txt(d,x+32,403,lab,52,WHITE)
   txt(d,x+32,487,'Valise rouge',42,DIM)
   if active:
    check(d,x+264,602)
    txt(d,x+264,694,'Événement enregistré',37,CYAN,'mm')
   else:txt(d,x+264,620,'En attente',42,DIM,'mm')
  txt(d,960,845,'Des reçus numériques, pas un point qui se déplace.',46,WHITE,'mm')
 else:
  # Transfer is the last confirmed record, not a continuous position.
  tx=770;nextx=1450
  txt(d,tx,370,'DERNIÈRE TRACE',42,CYAN,'mm');bag(d,tx,462,1.1);check(d,tx,566)
  txt(d,tx,650,'Aéroport de correspondance',46,WHITE,'mm')
  d.line((110,566,tx-45,566),fill=CYAN,width=5)
  dash(d,tx+55,nextx-55,566)
  d.ellipse((nextx-45,521,nextx+45,611),outline=GOLD,width=4);txt(d,nextx,566,'?',58,GOLD,'mm')
  txt(d,nextx,650,'Chargement vol 2',46,WHITE,'mm')
  txt(d,nextx,715,'Non confirmé',42,GOLD,'mm')
  if t<11.625:
   txt(d,960,842,'La dernière trace est un indice.',52,WHITE,'mm')
  else:
   txt(d,960,842,'Absence de trace ≠ preuve d’absence.',52,GOLD,'mm')
 txt(d,110,973,'Source : IATA • Résolution 753, guide de mise en œuvre',37,DIM)
 return im
def main():
 for name,a,b in [('receipts20',5717,5863),('evidence20',5996,6112)]:
  p=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','24','-i','-','-an','-c:v','libx264','-threads','3','-preset','veryfast','-crf','19','-bf','0','-pix_fmt','yuv420p','-video_track_timescale','12288',str(W/(name+'.mp4'))],stdin=sp.PIPE)
  for i in range(a,b):p.stdin.write(frame((i-START)/FPS).tobytes())
  p.stdin.close();assert p.wait()==0
if __name__=='__main__':main()
