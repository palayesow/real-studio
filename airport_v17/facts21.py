"""Original fact graphics. IATA 740/753; SITA Baggage IT Insights 2025 (2024 data)."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import subprocess as sp
R=Path(__file__).resolve().parent;W=R/'work';BASE=Path('/mnt/data/Airport_V20_Pilote_Romain_1080p.mp4')
fontpath='/usr/share/fonts/truetype/dejavu/DejaVuSans'
def f(n,b=True):return ImageFont.truetype(fontpath+('-Bold' if b else '')+'.ttf',n)
BG='#101923';C='#70d3dc';B='#f0f4f8';D='#b8c7d3';R1='#f16067';G='#e7b660'
def text(d,x,y,t,n=45,color=B,b=True,anchor='la'):d.text((x,y),t,font=f(n,b),fill=color,anchor=anchor)
def ident(t):
 im=Image.new('RGB',(1920,1080),BG);d=ImageDraw.Draw(im)
 text(d,120,80,'UNE VALISE, UNE IDENTITÉ',68);text(d,120,185,'Étiquette schématique • exemple fictif',40,D)
 d.rounded_rectangle((120,295,855,840),radius=24,fill='#e5e9e9')
 text(d,166,340,'DESTINATION',39,'#44535d');text(d,166,400,'DXB',96,'#172230')
 text(d,166,550,'IDENTIFIANT BAGAGE',39,'#44535d');text(d,166,612,'0 123 456789',65,'#172230')
 for i in range(47):
  x=167+i*13;d.rectangle((x,710,x+(10 if i%3==0 else 4),770),fill='#172230')
 # animated focus, never present the dummy identifier as a functioning tag
 focus=(145,536,825,798) if t>=3.1 else (145,322,825,515)
 d.rounded_rectangle(focus,radius=16,outline=R1 if t>=3.1 else '#2a8493',width=7)
 d.line((880,565,1025,565),fill=C,width=7);d.polygon([(1025,550),(1050,565),(1025,580)],fill=C)
 d.rounded_rectangle((1080,295,1800,840),radius=24,fill='#1b2c39',outline='#365360',width=3)
 if t<3.1:
  text(d,1125,365,'Destination',55,C);text(d,1125,470,'Où va le bagage ?',54);text(d,1125,590,'Le code de l’aéroport',43,D);text(d,1125,655,'ne suffit pas à l’identifier.',43,D)
 else:
  text(d,1125,365,'10 chiffres',75,C);text(d,1125,495,'Quel bagage ?',59);text(d,1125,600,'Clé permettant de retrouver',42,D);text(d,1125,660,'les données associées.',42,D)
 text(d,120,950,'Source : IATA, guide Résolution 753 — numéro d’identification du bagage (LPN).',36,D)
 return im
def render_ident():
 out=W/'identity21.mp4';p=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','24','-i','-','-an','-c:v','libx264','-threads','3','-preset','veryfast','-crf','19','-bf','0','-pix_fmt','yuv420p','-video_track_timescale','12288',str(out)],stdin=sp.PIPE)
 for i in range(271):p.stdin.write(ident(i/24).tobytes())
 p.stdin.close();assert p.wait()==0
def stat_card(kind):
 im=Image.new('RGBA',(1920,1080),(0,0,0,0));d=ImageDraw.Draw(im)
 # side panel inscribed in safe area; source attribution integrated, opaque for TV readability
 d.rounded_rectangle((1090,185,1835,815),radius=25,fill=(14,25,35,245),outline=C,width=3)
 text(d,1130,224,'DONNÉES MONDIALES · 2024',36,C)
 if kind=='transfer':
  text(d,1130,317,'41 %',112,G);text(d,1130,478,'des incidents de bagages',42);text(d,1130,540,'étaient liés au transfert.',42)
  text(d,1130,655,'Part des incidents, pas des',34,D);text(d,1130,705,'bagages transportés.',34,D)
 else:
  text(d,1130,317,'> 66 %',102,C);text(d,1130,478,'des bagages mal acheminés',39);text(d,1130,537,'Dossiers résolus et clôturés',36);text(d,1130,590,'en 48 h via WorldTracer.',39)
  text(d,1130,690,'Pas une garantie de livraison.',34,D)
 text(d,1130,756,'SITA · Baggage IT Insights 2025',32,D)
 return im
def stat(kind,a,b):
 p=W/(kind+'21.png');stat_card(kind).save(p)
 sp.run(['ffmpeg','-v','error','-y','-ss',f'{a/24:.9f}','-i',str(BASE),'-i',str(p),'-filter_complex','[0:v]scale=1008:568,pad=1920:1080:48:240:color=0x101923[bg];[bg][1:v]overlay=0:0:format=auto,format=yuv420p[v]','-map','[v]','-frames:v',str(b-a),'-an','-c:v','libx264','-threads','3','-preset','veryfast','-crf','19','-bf','0','-r','24','-video_track_timescale','12288',str(W/(kind+'21.mp4'))],check=True)
if __name__=='__main__':
 render_ident();stat('transfer',4949,5124);stat('resolve',6477,6636)
