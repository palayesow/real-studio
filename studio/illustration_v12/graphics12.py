"""Native Full HD vector-style animated diagrams for causal explanation.
Positions in 1280x720 logical pixels; text/lines rasterized at 1.5x natively.
"""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import math,sys,subprocess as sp
R=Path(__file__).resolve().parent; W,H=1920,1080;S=1.5
BG='#0C1722'; PANEL='#152B3A'; WHITE='#EDF4F7'; MUTED='#9DB6C7'; CYAN='#61DBE9'; RED='#FF626E'; AMBER='#FFCA72'; DIM='#365266'; GREEN='#70E6AF'
FONTS={}
def pt(p):return tuple(round(v*S) for v in p)
def font(n,b=False):
 k=(n,b)
 if k not in FONTS:FONTS[k]=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',round(n*S))
 return FONTS[k]
def txt(d,p,s,size=24,c=WHITE,b=False,a='la'):d.text(pt(p),s,font=font(size,b),fill=c,anchor=a)
def line(d,pts,c=DIM,w=4):d.line([pt(p) for p in pts],fill=c,width=round(w*S),joint='curve')
def rect(d,x,y,w,h,c=PANEL,o=None,r=14):d.rounded_rectangle((*pt((x,y)),*pt((x+w,y+h))),radius=round(r*S),fill=c,outline=o,width=round(2*S))
def dot(d,x,y,r,c,outline=None):d.ellipse((*pt((x-r,y-r)),*pt((x+r,y+r))),fill=c,outline=outline,width=round(2*S))
def bag(d,x,y,c=RED,s=1):
 rect(d,x-26*s,y-16*s,52*s,34*s,c,r=8*s);rect(d,x-9*s,y-24*s,18*s,10*s,BG,c,3*s)
 for xx in [-14,0,14]:line(d,[(x+xx*s,y-9*s),(x+xx*s,y+11*s)],BG,2*s)
 dot(d,x-15*s,y+20*s,3*s,c);dot(d,x+15*s,y+20*s,3*s,c)
def person(d,x,y):dot(d,x,y-18,7,CYAN);line(d,[(x,y-10),(x,y+11)],CYAN,6);line(d,[(x-13,y),(x+13,y)],CYAN,5);line(d,[(x-10,y+22),(x,y+10),(x+10,y+22)],CYAN,5)
def smooth(x):x=max(0,min(1,x));return x*x*(3-2*x)
def point(path,f):
 seg=[math.dist(a,b) for a,b in zip(path,path[1:])];x=max(0,min(1,f))*sum(seg)
 for a,b,s in zip(path,path[1:],seg):
  if x<=s:return tuple(a[i]+(b[i]-a[i])*x/s for i in range(2))
  x-=s
 return path[-1]
def base(title,desc):
 im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
 for x in range(60,1250,45):line(d,[(x,200),(x,647)],'#122330',1)
 for y in range(200,648,45):line(d,[(60,y),(1220,y)],'#122330',1)
 txt(d,(60,45),'LA MÉCANIQUE DU RÉEL',15,CYAN,True);txt(d,(60,89),title,41,WHITE,True);txt(d,(62,148),desc,21,MUTED);line(d,[(60,187),(1220,187)],DIM,2)
 return im,d
def diagram(mode,t,dur):
 f=t/dur;sm=smooth(f)
 if mode in ['hookmap','transfer12','reunion12']:
  a=mode=='hookmap';r=mode=='reunion12'
  im,d=base('Deux voyages. Une valise.' if a else 'Deux voyages, une destination' if r else 'La correspondance : le point de rupture','Scénario fictif · itinéraire simplifié')
  xs=[200,640,1090];ys=[335,520]
  for y in ys:line(d,[(xs[0],y),(xs[-1],y)],DIM,9)
  for x,l in zip(xs,['Départ','Correspondance','Arrivée']):txt(d,(x,245),l,25,WHITE,True,'ms')
  for x in xs:
   for y in ys:dot(d,x,y,8,DIM)
  p=200+890*smooth(f*1.65);q=200+890*(sm if r else min(.34,smooth(f*1.3)*.34) if a else min(.50,smooth(f*1.3)*.50))
  line(d,[(200,335),(p,335)],CYAN,8);line(d,[(200,520),(q,520)],RED,8);person(d,p,335);bag(d,q,520)
  txt(d,(60,305),'TOI',22,CYAN,True);txt(d,(60,485),'VALISE',22,RED,True)
  if f>.6:
   txt(d,(1090,396),'À destination',22,CYAN,True,'ms')
   if not r:dot(d,1090,520,23,BG,AMBER);txt(d,(1090,520),'?',26,AMBER,True,'mm')
   else:txt(d,(1090,590),'Réunies',25,GREEN,True,'ms')
  if not r and f>.52:txt(d,(640,610),'Où se séparent leurs voyages ?' if a else 'Leur dernier point commun',25,AMBER,True,'ms')
 elif mode=='route12':
  im,d=base('Du code à la bonne destination','Principe de tri : une identité, une décision, une orientation.')
  paths=[[(120,423),(470,423),(650,300),(1130,300)],[(120,423),(470,423),(650,520),(1130,520)]]
  for p in paths:line(d,p,DIM,18)
  x,y=point(paths[1],sm);bag(d,x,y)
  x,y=point(paths[0],max(0,f-.10));bag(d,x,y,'#679AC4',.9)
  rect(d,300,350,110,140,BG,CYAN);txt(d,(355,315),'1. Lecture',23,CYAN,True,'ms')
  rect(d,480,225,265,70,PANEL,AMBER);txt(d,(613,260),'2. Décision',25,AMBER,True,'mm')
  txt(d,(1000,256),'Vol A',24,WHITE,True);txt(d,(1000,475),'Vol B',24,WHITE,True)
  if f>.42:line(d,paths[1][1:],RED,4);txt(d,(640,605),'3. L’aiguillage oriente la valise',27,RED,True,'ms')
 elif mode=='load12':
  im,d=base('Le poids est une donnée','Exemple de répartition · pas de plan de chargement opérationnel.')
  rect(d,150,310,980,200,PANEL,DIM,100)
  for i in range(8):
   rect(d,207+i*108,339,91,141,'#213D50',DIM,9)
   if f>(i*.085):bag(d,252+i*108,412,RED if i==3 else '#7299B2',1.1)
  line(d,[(640,283),(640,549)],AMBER,3);dot(d,640,550,6,AMBER)
  txt(d,(640,586),'Répartition selon le plan de chargement',26,WHITE,True,'ms')
 elif mode=='trace12':
  im,d=base('Quatre traces, pas un GPS','Résolution 753 · compagnies membres IATA')
  xs=[170,485,795,1110];y=390;line(d,[(xs[0],y),(xs[-1],y)],DIM,9)
  for i,(x,l) in enumerate(zip(xs,['Remise','Chargement','Transfert','Restitution'])):
   active=f>(i*.21)
   dot(d,x,y,38,PANEL,GREEN if active else DIM);txt(d,(x,y),'✓' if active else str(i+1),30,GREEN if active else MUTED,True,'mm');txt(d,(x,465),l,24,WHITE,True,'ms')
  txt(d,(640,598),'Un événement confirmé à chaque étape',26,MUTED,True,'ms')
 elif mode=='tag12':
  im,d=base('Une identité, pas une couleur','Exemple fictif · le reçu relie le bagage à son dossier.')
  rect(d,112,250,450,300,PANEL,CYAN,22);bag(d,195,398,RED,2.4)
  txt(d,(285,302),'IDENTIFIANT',20,MUTED,True);txt(d,(285,348),'004 781',38,WHITE,True)
  for i in range(28):line(d,[(285+i*7,413),(285+i*7,463)],WHITE,1+i%3)
  line(d,[(565,399),(755,399)],DIM,5);dot(d,565+190*sm,399,10,CYAN)
  rect(d,755,250,400,300,PANEL,DIM,22);txt(d,(790,290),'DOSSIER DE VOYAGE',22,CYAN,True)
  for i,s in enumerate(['Vol A → Vol B','Destination finale','Bagage accepté']):
   if f>.11+i*.19:txt(d,(790,355+i*63),s,27,WHITE,True)
 elif mode=='tracking12':
  im,d=base('La dernière trace confirmée','Dans notre histoire · suivi événementiel, pas une balise GPS.')
  xs=[170,485,795,1110];labs=['Déposée','Vol 1','Transfert','Vol 2'];y=390
  line(d,[(xs[0],y),(xs[-1],y)],DIM,8)
  line(d,[(xs[0],y),(xs[0]+(xs[2]-xs[0])*sm,y)],GREEN,7)
  for i,x in enumerate(xs):
   yes=f>i*.20 and i<3;dot(d,x,y,35,PANEL,GREEN if yes else AMBER if i==3 else DIM);txt(d,(x,y),'✓' if yes else '?',29,GREEN if yes else AMBER,True,'mm');txt(d,(x,300),labs[i],25,WHITE,True,'ms')
  if f>.5:rect(d,170,535,940,82,PANEL,DIM);txt(d,(640,576),'Vol 2 : aucune confirmation de chargement',26,AMBER,True,'mm')
 else:raise ValueError(mode)
 return im
if __name__=='__main__':
 for n,d in [('hookmap',5),('route12',7),('transfer12',9),('reunion12',8),('load12',6),('trace12',10),('tag12',7),('tracking12',8)]:
  p=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','1920x1080','-framerate','16','-i','-','-vf','fps=24','-an','-c:v','libx264','-threads','2','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',str(R/(n+'.mp4'))],stdin=sp.PIPE)
  for i in range(d*16):p.stdin.write(diagram(n,i/16,d).tobytes())
  p.stdin.close();assert p.wait()==0;print(n,flush=True)
