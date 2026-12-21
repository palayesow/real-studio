"""Reusable motion graphics: temporal evidence, scan-volume illustration, causal arrows.
FullHD rendered with Pillow. All labels and timing are narrative/illustrative.
"""
from PIL import Image,ImageDraw,ImageFont
import numpy as np, math, subprocess as sp,sys
from pathlib import Path
R=Path(__file__).resolve().parent;W,H=1920,1080
BG=(12,22,31); PANEL=(22,37,50); GRID=(31,48,61); TEXT=(239,244,246); MUTED=(144,170,184); RED=(236,79,90); CYAN=(96,211,225); GOLD=(248,190,108); GREEN=(92,219,164)
F='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';B=F.replace('.ttf','-Bold.ttf');fs={}
def font(n,b=False):
 k=(n,b)
 if k not in fs:fs[k]=ImageFont.truetype(B if b else F,n)
 return fs[k]
def tx(d,x,y,s,sz=40,col=TEXT,b=False,anchor='la'):d.text((x,y),s,font=font(sz,b),fill=col,anchor=anchor)
def ln(d,pts,col=GRID,w=4):d.line(pts,fill=col,width=w,joint='curve')
def rect(d,b,fill=PANEL,outline=None,r=22):d.rounded_rectangle(b,r,fill=fill,outline=outline,width=2)
def dot(d,p,r,c):x,y=p;d.ellipse((x-r,y-r,x+r,y+r),fill=c)
def arrow(d,p,q,c,w=7):
 ln(d,[p,q],c,w);x,y=q;s=math.atan2(y-p[1],x-p[0]);d.polygon([q,(x-20*math.cos(s-.55),y-20*math.sin(s-.55)),(x-20*math.cos(s+.55),y-20*math.sin(s+.55))],fill=c)
def ease(x):x=max(0,min(1,x));return x*x*(3-2*x)
def bag(d,x,y,c=RED,s=1):
 w,h=102*s,65*s;rect(d,(x-w/2,y-h/2,x+w/2,y+h/2),c,r=int(10*s))
 rect(d,(x-16*s,y-h/2-13*s,x+16*s,y-h/2+3*s),BG,c,int(5*s))
 for dx in (-27,0,27):ln(d,[(x+dx*s,y-h/2+10*s),(x+dx*s,y+h/2-9*s)],BG,max(2,int(3*s)))
 for dx in [-30,30]:dot(d,(x+dx*s,y+h/2+4*s),5*s,BG)
def base(title,desc):
 im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
 for x in range(100,1830,60):ln(d,[(x,310),(x,930)],(20,34,44),1)
 for y in range(310,930,60):ln(d,[(100,y),(1820,y)],(20,34,44),1)
 tx(d,90,64,'LA MÉCANIQUE DU RÉEL',24,CYAN,True);tx(d,90,124,title,62,TEXT,True);tx(d,92,214,desc,30,MUTED);ln(d,[(90,266),(1830,266)],GRID,2)
 return im,d
def line_progress(d,p,q,f,c,w=9):ln(d,[p,q],GRID,w);ln(d,[p,(p[0]+(q[0]-p[0])*f,p[1]+(q[1]-p[1])*f)],c,w)
def figure(d,x,y,c=CYAN):
 dot(d,(x,y-25),12,c);ln(d,[(x,y-11),(x,y+21)],c,9);ln(d,[(x-19,y),(x+19,y)],c,7);ln(d,[(x-15,y+38),(x,y+19),(x+15,y+38)],c,7)
def frame(mode,t,dur):
 f=t/dur;g=ease(f)
 if mode=='hook':
  im,d=base('Deux vols. Une disparition.','Dans notre scénario fictif, vous partez ensemble.')
  xs=[330,970,1600];ys=[470,720]
  for y in ys:ln(d,[(xs[0],y),(xs[-1],y)],GRID,11)
  for x,l in zip(xs,['Départ','Correspondance','Arrivée']):tx(d,x,370,l,35,TEXT,True,'mm')
  line_progress(d,(330,470),(1600,470),ease(f*1.7),CYAN);figure(d,330+1270*ease(f*1.7),470)
  # deliberately do not disclose the place where the bag was lost.
  line_progress(d,(330,720),(1600,720),min(.28,ease(f*1.7)*.28),RED);bag(d,330+1270*min(.28,ease(f*1.7)*.28),720)
  tx(d,100,470,'TOI',32,CYAN,True,'lm');tx(d,100,720,'VALISE',32,RED,True,'lm')
  if f>.4:dot(d,(1600,720),38,GOLD);tx(d,1600,720,'?',42,BG,True,'mm');tx(d,960,890,'Où se sont séparés les deux voyages ?',43,GOLD,True,'mm')
 elif mode=='identity':
  im,d=base('Une identité numérique','Exemple fictif : le numéro relie le bagage à son itinéraire.')
  rect(d,(160,360,790,810));bag(d,290,575,RED,2.25)
  tx(d,435,408,'REÇU BAGAGE',25,MUTED,True);tx(d,435,475,'004 781',56,TEXT,True)
  for i,w in enumerate([5,2,8,4,2,6,3,2,9,3,4,8,2,4,7,3,2,5,6,2,4]):
   x=435+i*13;ln(d,[(x,600),(x,700)],TEXT,w)
  arrow(d,(810,580),(1080,580),CYAN,9);dot(d,(810+270*g,580),10,CYAN)
  rect(d,(1100,360,1760,810));tx(d,1145,412,'DOSSIER DE VOYAGE',30,CYAN,True)
  for i,(a,b) in enumerate([('Identifiant','004 781'),('Itinéraire','Vol 1 → Vol 2'),('Destination','Arrivée prévue')]):
   if f>.08+i*.22:tx(d,1145,510+i*102,a,28,MUTED);tx(d,1450,510+i*102,b,34,TEXT,True)
 elif mode=='split':
  im,d=base('Même tapis. Deux destinations.','Le système oriente selon les informations associées au bagage.')
  p=(290,570);q=(845,570);a=(1550,400);b=(1550,760)
  ln(d,[p,q,a],GRID,27);ln(d,[q,b],GRID,27)
  for end,c,label in [(a,CYAN,'VOL A'),(b,RED,'VOL B')]:
   arrow(d,q,end,c,8);rect(d,(1510,end[1]-45,1740,end[1]+45),BG,c);tx(d,1625,end[1],label,32,c,True,'mm')
  for i,(end,c,k) in enumerate([(a,CYAN,0),(b,RED,.12)]):
   u=ease((f-k)*1.25);pp=(p[0]+(q[0]-p[0])*min(u*2,1),570) if u<.5 else (q[0]+(end[0]-q[0])*(u-.5)*2,q[1]+(end[1]-q[1])*(u-.5)*2);bag(d,*pp,c,.93)
  rect(d,(720,350,980,430),PANEL,AMBER if False else GOLD);tx(d,850,390,'LECTURE → TRI',28,GOLD,True,'mm')
 elif mode=='volume':
  im,d=base('Des angles vers un volume','Illustration de principe — aucun écran de contrôle réel.')
  # Show object as schematic cross-sections, then a reconstructed isometric form.
  cx,cy=555,580;r=230
  d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=GRID,width=21)
  for i in range(12):
   a=2*math.pi*i/12;dot(d,(cx+r*math.cos(a),cy+r*math.sin(a)),9,CYAN if i<=int(f*12) else GRID)
  bag(d,cx,cy,RED,2.0)
  a=2*math.pi*f;ln(d,[(cx+r*math.cos(a),cy+r*math.sin(a)),(cx-r*math.cos(a),cy-r*math.sin(a))],GOLD,5)
  arrow(d,(850,580),(1050,580),CYAN,8)
  for i in range(min(8,int(f*12)+1)):
   x=1160+i*26;y=430-i*11;d.polygon([(x,y+65),(x+300,y+5),(x+370,y+170),(x+70,y+235)],fill=(25+i*5,72+i*7,89+i*7),outline=CYAN)
   if i%2==0:rect(d,(x+110,y+70,x+240,y+124),GOLD,r=10)
  tx(d,555,880,'Angles successifs',35,TEXT,True,'mm');tx(d,1410,880,'Représentation volumique',35,TEXT,True,'mm')
 elif mode=='time':
  im,d=base('Le bon vol, au bon moment','Le stockage temporaire ajoute une deuxième décision : quand libérer ?')
  for i,y in enumerate([425,605,785]):
   tx(d,160,y,f'VOL {i+1}',30,MUTED,True,'lm');ln(d,[(365,y),(1620,y)],GRID,16)
   for x in [590,840,1090,1340]:bag(d,x,y,RED if i==1 and x==840 else (91,113,129),.83)
   if i==1:
    rect(d,(1410,y-65,1725,y+65),BG,GREEN if f>.57 else GOLD);tx(d,1565,y,'LIBÉRÉ' if f>.57 else 'EN ATTENTE',30,GREEN if f>.57 else GOLD,True,'mm')
    if f>.57:bag(d,840+545*ease((f-.57)/.43),y,RED,.89)
  tx(d,960,906,'La destination reste la même. Le moment change.',36,TEXT,True,'mm')
 elif mode=='mass':
  im,d=base('Le chargement est aussi un plan de masse','Vue conceptuelle — les positions réelles dépendent de l’appareil.')
  rect(d,(185,395,1735,840),PANEL,GRID,105)
  for i in range(8):
   x=270+i*160;rect(d,(x,455,x+145,775),BG,GRID,15)
   if f>i*.06:bag(d,x+72,620,RED if i==3 else (97,133,155),1.15)
  ln(d,[(960,365),(960,866)],GOLD,4);tx(d,960,925,'Répartition suivant le plan de chargement',36,GOLD,True,'mm')
 elif mode in ('transfer','reunion'):
  reunion=mode=='reunion'
  im,d=base('Deux circuits, un départ' if not reunion else 'Les deux voyages se rejoignent','Exemple fictif — le temps passe différemment pour le passager et son bagage.')
  xs=[330,970,1590]
  for x,l in zip(xs,['Vol 1','Correspondance','Vol 2']):tx(d,x,382,l,33,TEXT,True,'mm')
  for y in [500,755]:ln(d,[(xs[0],y),(xs[-1],y)],GRID,12)
  tx(d,105,500,'TOI',30,CYAN,True,'lm');tx(d,105,755,'VALISE',30,RED,True,'lm')
  up=ease(f*1.45);down=ease(f) if reunion else min(.48,ease(f*1.4)*.48)
  line_progress(d,(330,500),(1590,500),up,CYAN);line_progress(d,(330,755),(1590,755),down,RED)
  figure(d,330+1260*up,500);bag(d,330+1260*down,755)
  if f>.54 and not reunion:tx(d,1590,585,'À TEMPS',28,GREEN,True,'mm');tx(d,970,850,'Toujours en transfert',31,GOLD,True,'mm')
  if reunion and f>.85:tx(d,1590,850,'RÉUNIS',32,GREEN,True,'mm')
 elif mode=='evidence':
  im,d=base('Quatre étapes de suivi','Résolution 753 · compagnies membres de l’IATA.')
  xs=[255,725,1195,1665];y=595;ln(d,[(xs[0],y),(xs[-1],y)],GRID,10)
  for i,(x,lab) in enumerate(zip(xs,['Remise','Chargement','Transfert','Restitution'])):
   active=f>.05+i*.22;c=GREEN if active else MUTED;dot(d,(x,y),56,PANEL);d.ellipse((x-54,y-54,x+54,y+54),outline=c,width=6);tx(d,x,y,'✓' if active else str(i+1),45,c,True,'mm');tx(d,x,735,lab,37,TEXT,True,'mm')
  tx(d,960,905,'Une suite d’événements, pas une carte GPS.',36,CYAN,True,'mm')
 elif mode=='last':
  im,d=base('Ce que l’on sait. Et ce que l’on ignore.','Le dernier événement confirmé est un indice, pas une preuve du vol manqué.')
  boxes=[(140,420,630,750),(715,420,1205,750),(1290,420,1780,750)]
  for i,(x,y,X,Y) in enumerate(boxes):
   c=GREEN if i<2 else GOLD;rect(d,(x,y,X,Y),PANEL,c);tx(d,(x+X)//2,y+56,['VOL 1','TRANSFERT','VOL 2'][i],31,MUTED,True,'mm')
   tx(d,(x+X)//2,y+152,'✓' if i<2 else '?',74,c,True,'mm');tx(d,(x+X)//2,y+265,'Confirmé' if i<2 else 'Non confirmé',36,c,True,'mm')
  if f>.5:tx(d,960,880,'Dernière trace confirmée : aéroport de correspondance',33,TEXT,True,'mm')
 elif mode=='claim':
  im,d=base('Le reçu devient la clé de recherche','En cas de bagage manquant, contacter le service bagages de la compagnie.')
  rect(d,(160,350,740,820),PANEL,CYAN);tx(d,220,415,'REÇU BAGAGE',32,CYAN,True);tx(d,220,482,'004 781',58,TEXT,True)
  for i in range(32):ln(d,[(220+i*12,620),(220+i*12,720)],TEXT,2+i%5)
  arrow(d,(770,590),(1000,590),CYAN,9)
  rect(d,(1030,350,1760,820),PANEL,GRID);tx(d,1090,415,'DOSSIER DE RECHERCHE',32,TEXT,True)
  for i,l in enumerate(['Référence du bagage','Itinéraire du passager','Coordonnées de livraison']):
   if f>.12+i*.22:dot(d,(1110,535+i*105),12,GREEN);tx(d,1140,535+i*105,l,35,TEXT,False,'lm')
 else:raise ValueError(mode)
 return im
def render(mode,dur):
 p=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','12','-i','-','-vf','fps=24','-an','-c:v','libx264','-threads','2','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',str(R/(mode+'13.mp4'))],stdin=sp.PIPE)
 for i in range(round(dur*12)):p.stdin.write(frame(mode,i/12,dur).tobytes())
 p.stdin.close();assert p.wait()==0;print(mode,flush=True)
if __name__=='__main__':
 for mode,d in [('hook',4.5),('identity',7),('split',8),('volume',10),('time',8),('mass',5),('transfer',8),('evidence',10),('last',8),('claim',8),('reunion',8)]:
  if (R/(mode+'13.mp4')).exists() and (R/(mode+'13.mp4')).stat().st_size>10000 and mode in ['hook','identity']:continue
  render(mode,d)
