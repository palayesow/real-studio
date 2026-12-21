from PIL import Image, ImageDraw, ImageFont
import math, subprocess as sp
from pathlib import Path
ROOT=Path(__file__).resolve().parent
W,H=1280,720
font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
reg='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def f(sz,b=True):return ImageFont.truetype(font if b else reg,sz)
BG='#0b1520'; TRACK='#324759'; EDGE='#637c8d'; CYAN='#5ec7dc'; GOLD='#e8b866'; RED='#df4950'; WHITE='#f1f5f8'
def node(d,x,y,label,active=False):
 d.rounded_rectangle((x-77,y-40,x+77,y+40),radius=10,fill='#203648' if active else '#172532',outline=GOLD if active else EDGE,width=2)
 d.text((x,y),label,font=f(18),fill=WHITE,anchor='mm')
def arrow(d,x,y):
 d.polygon([(x-9,y-8),(x+8,y),(x-9,y+8)],fill=GOLD)
def bag(d,x,y):
 d.rounded_rectangle((x-25,y-15,x+25,y+15),radius=7,fill=RED,outline='#ff9a94',width=2)
 d.line((x-13,y-8,x+13,y-8),fill='#f18480',width=2);d.line((x-13,y+8,x+13,y+8),fill='#a52530',width=2)
def line(d,pts,active=False):
 d.line(pts,fill=TRACK,width=20,joint='curve');d.line(pts,fill=GOLD if active else EDGE,width=3,joint='curve')
def interp(pts,p):
 lengths=[math.hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(pts,pts[1:])]; x=p*sum(lengths)
 for (a,b),l in zip(zip(pts,pts[1:]),lengths):
  if x<=l:return (a[0]+(b[0]-a[0])*x/l,a[1]+(b[1]-a[1])*x/l)
  x-=l
 return pts[-1]
def frame(kind,t):
 im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
 for x in range(0,W,48):d.line((x,0,x,H),fill='#101f2a')
 for y in range(0,H,48):d.line((0,y,W,y),fill='#101f2a')
 d.rectangle((45,42,50,73),fill=GOLD);d.text((65,44),'SCHÉMA SIMPLIFIÉ',font=f(19,False),fill=CYAN)
 title={'04':'Un réseau, plusieurs destinations','06':'La trace du bagage','10':'Un aiguillage, trois destinations'}[kind]
 d.text((55,100),title,font=f(40),fill=WHITE)
 if kind=='06':
  pts=[(160,335),(480,335),(800,335),(1120,335)]
  line(d,pts,True)
  labels=['DÉPÔT','CHARGEMENT','TRANSFERT','ARRIVÉE']
  for i,(x,y) in enumerate(pts):
   active=t>=i*1.1
   d.ellipse((x-23,y-23,x+23,y+23),fill=GOLD if active else TRACK,outline=EDGE,width=3)
   d.text((x,y+65),labels[i],font=f(18),fill=WHITE,anchor='mm')
   if active:d.text((x,y-64),'✓',font=f(25),fill=GOLD,anchor='mm')
  d.text((640,505),'Les quatre points de suivi IATA (si applicables)',font=f(23,False),fill=CYAN,anchor='mm')
 else:
  start=(140,345);merge=(460,345);junction=(710,345)
  paths=[[(140,345),merge,junction,(870,213),(1110,213)],[(140,345),merge,junction,(1110,345)],[(140,345),merge,junction,(870,477),(1110,477)]]
  for j,p in enumerate(paths):line(d,p,j==1)
  node(d,140,345,'ENTRÉE')
  node(d,460,345,'LECTURE')
  for j,y in enumerate([213,345,477]):node(d,1110,y,['VOL A','VOL B','VOL C'][j],j==1)
  for j,p in enumerate(paths):
   if j!=1: 
    x,y=interp(p,max(0,min(1,(t*.19+j*.22)%1)));d.rounded_rectangle((x-16,y-10,x+16,y+10),radius=4,fill='#7c9aab')
  x,y=interp(paths[1],min(1,t/4.5));bag(d,x,y)
  arrow(d,695,345)
  d.text((640,562),'La valise rouge suit son itinéraire attribué.',font=f(23,False),fill=CYAN,anchor='mm')
 d.line((55,612,1225,612),fill=EDGE,width=1)
 d.text((55,642),'LA MÉCANIQUE DU RÉEL',font=f(17,False),fill=GOLD)
 d.text((1225,642),'EXPLICATION CONCEPTUELLE',font=f(15,False),fill=WHITE,anchor='ra')
 return im
for kind in ['04','06','10']:
 dest=ROOT/'edit'/f'{kind}b.mp4';dest.parent.mkdir(exist_ok=True)
 proc=sp.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','24','-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',str(dest)],stdin=sp.PIPE)
 for i in range(120):proc.stdin.write(frame(kind,i/24).tobytes())
 proc.stdin.close();assert proc.wait()==0
