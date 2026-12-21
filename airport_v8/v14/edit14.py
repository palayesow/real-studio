"""Frame-locked V14 edit: cue-specific overlays and mechanical close-ups.
Preserves original voice and attributions; output 5 minutes, 1080p/24.
New overlays are not security-system depictions; all examples are fictional.
"""
import os,sys,json,subprocess as sp,math,concurrent.futures as cf
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
R=Path(__file__).resolve().parent; V=R.parent/'v13'; E=R/'edit';E.mkdir(exist_ok=True)
BASE=Path(os.environ.get('AIRPORT_V13','/mnt/data/Airport_V13_Pilote_Romain_1080p.mp4'))
SRT=Path(os.environ.get('AIRPORT_V13_SRT','/mnt/data/Airport_V13_FR.srt'))
OUT=Path(os.environ.get('AIRPORT_V14_OUT','/mnt/data/Airport_V14_Pilote_Romain_1080p.mp4'))
rows=json.loads((V/'shot_plan13.json').read_text())
# A: complete replacement by new procedural close-up; B: selected alternate footage
# with native-source labels. C: time-synchronized overlay, no duplicate full-screen graph.
# Text is intentionally terse and appears only while the voice discusses that idea.
# (source, optional header, optional timed evidence cards [absolute seconds,label,heading]).
MOD={
 1:('base',[(6.30,'PASSAGER','Arrivé à destination'),(6.30,'BAGAGE','Absent')]),
 3:('base',[(13.5,'ENQUÊTE','Quelques heures plus tôt')]),
 4:('base',[(17.5,'DÉPART','Enregistrement')]),
 5:('base',[(20.92,'EXEMPLE','18 kg'),(23.08,'ÉTIQUETTE','Identifiant unique'),(25.45,'REÇU','À conserver')]),
 7:('base',[(36.96,'POINT DE VUE','À hauteur de valise')]),
 9:('base',[(53.54,'CHANGEMENT D’ÉCHELLE','Des circuits superposés')]),
 10:('base',[(59.67,'ORIENTATION','Deux destinations')]),
 11:('base',[(62.75,'DÉCISION','Un itinéraire par bagage')]),
 12:('base',[(65.67,'LE LIEN','Le numéro du bagage')]),
 14:('sortclose.mp4',[(77.60,'RECONSTITUTION 3D','Un embranchement, deux itinéraires'),(80.92,'TRI','Séparation des parcours')]),
 15:('base',[(85.4,'SÛRETÉ','Contrôle avant embarquement')]),
 17:('base',[(93.92,'RECONSTITUTION 3D','Représentation de principe')]),
 19:('base',[(110.21,'RECONSTITUTION 3D','Contrôle du contenu')]),
 20:('base',[(114.22,'EXAMEN COMPLÉMENTAIRE','Si nécessaire')]),
 21:('base',[(117.1,'SORTIE DU CONTRÔLE','Retour au réseau'),(120.58,'LECTURE','Identité du bagage')]),
 22:('sortclose.mp4',[(122.3,'RECONSTITUTION 3D','Identification → décision'),(125.58,'ORIENTATION','Deux trajectoires')]),
 23:('base',[(130.42,'DESTINATION','La couleur ne décide pas')]),
 25:('base',[(141.0,'CAS FICTIF','Traitement d’un bagage non identifié')]),
 26:('base',[(146.92,'INTERVENTION','Identité retrouvée')]),
 27:('base',[(152.50,'STOCKAGE','Le vol n’est pas encore prêt')]),
 28:('bufferclose.mp4',[(158.92,'RECONSTITUTION 3D','En attente'),(163.90,'LIBÉRATION','Quand le vol est traité')]),
 29:('base',[(166.42,'DEUX VARIABLES','Destination + moment')]),
 31:('base',[(179.67,'RECONSTITUTION 3D','Chargement direct en soute')]),
 33:('base',[(189.96,'VOL 1','Passager et bagage ensemble')]),
 34:('base',[(196.08,'CORRESPONDANCE','Déchargement • vue de principe')]),
 35:('base',[(201.50,'AÉROPORT INTERMÉDIAIRE','Changement de circuit')]),
 36:('base',[(209.92,'PASSAGER','À temps'),(212.42,'BAGAGE','Toujours en transfert')]),
 37:('base',[(215.54,'DÉPART DU VOL 2','Le bagage n’est pas confirmé')]),
 38:('base',[(219.2,'CAS FICTIF','Les deux voyages se séparent')]),
 39:('base',[(222.38,'ENQUÊTE','Où chercher ?')]),
 41:('base',[(236.0,'QUATRE ÉVÉNEMENTS','Remise · chargement · transfert · restitution')]),
 43:('base',[(246.5,'DERNIER ÉVÉNEMENT CONFIRMÉ','Aéroport de correspondance')]),
 44:('base',[(251.6,'PRUDENCE','Absence de trace ≠ preuve de vol manqué')]),
 46:('base',[(262.8,'BAGAGE MANQUANT','Service bagages de la compagnie')]),
 47:('base',[(266.8,'À CONSERVER','Étiquette et référence du dossier')]),
 48:('bufferclose.mp4',[(269.9,'RECONSTITUTION 3D','Bagage réacheminé')]),
 51:('base',[(286.1,'NOUVEAU DÉPART','Deux voyages commencent')]),
 52:('base',[(289.8,'LE RIDEAU','L’entrée du monde invisible')]),
}
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; B=FONT.replace('.ttf','-Bold.ttf')
def overlay(i,k,head,line):
 p=R/f'label_{i:02}_{k}.png'
 im=Image.new('RGBA',(1920,1080),(0,0,0,0));d=ImageDraw.Draw(im)
 f=ImageFont.truetype(B,24);g=ImageFont.truetype(B,34)
 # Keep existing upper-left provenance and bottom annotations clear.
 w=max(d.textlength(head,font=f),d.textlength(line,font=g))+72;w=max(410,min(w,1240))
 x=int(1864-w);y=96
 d.rounded_rectangle((x,y,1864,y+126),radius=13,fill=(13,24,32,232),outline=(75,117,130,220),width=2)
 d.rounded_rectangle((x,y,x+7,y+126),radius=3,fill=(97,211,225,255))
 d.text((x+27,y+19),head,font=f,fill=(110,213,225,255))
 d.text((x+27,y+57),line,font=g,fill=(242,246,249,255))
 im.save(p);return p
def run(args):sp.run(['ffmpeg','-v','error','-nostdin','-y','-filter_complex_threads','1',*map(str,args)],check=True)
def probe(p):return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]))
def export(row):
 i=row['index'];a,b=row['start_frame'],row['end_frame'];dt=b-a;dur=dt/24
 src=V/'edit'/f'{i:02}.mp4'
 if i not in MOD:
  return src,{**row,'v14_kind':'retained','v14_source':str(src.name),'v14_evidence':[]}
 name,cards=MOD[i];dst=E/f'{i:02}.mp4'
 if name!='base':src=R/name
 if not src.exists():raise RuntimeError(f'Waiting for asset {src}')
 m=probe(src);sd=float(m['streams'][0]['duration'])
 # Keep exact durations; new render sources are time-scaled, not claimed to be real-time industrial operations.
 args=['-i',src];v=f'[0:v]setpts={dur/sd:.10f}*PTS,fps=24,tpad=stop_mode=clone:stop_duration=1,trim=end_frame={dt},setpts=PTS-STARTPTS[v0]'
 for k,(t,head,line) in enumerate(cards):
  p=overlay(i,k,head,line);args+=['-i',p]
  start=max(0,t-a/24);end=(cards[k+1][0]-a/24 if k+1<len(cards) and cards[k+1][0]>t else dur)
  if i==1 and k==0: # two-status card sequencing rather than layering
   end=min(dur,start+1.3)
  if i==1 and k==1:start=min(dur,start+1.3)
  v+=f";[v{k}][{k+1}:v]overlay=0:0:enable='between(t,{start:.3f},{end:.3f})'[v{k+1}]"
 if i==53:v+=';[v'+str(len(cards))+']fade=t=out:st='+str(max(0,dur-1))+':d=1[vf]'
 lab='vf' if i==53 else 'v'+str(len(cards))
 run([*args,'-filter_complex',v,'-map','['+lab+']','-frames:v',dt,'-an','-c:v','libx264','-threads','2','-preset','ultrafast','-crf','20','-pix_fmt','yuv420p',dst])
 return dst,{**row,'v14_kind':'new_motion' if name!='base' else 'cue_overlay','v14_source':name,'v14_evidence':cards}
def main():
 # Process independently changed shots before the final native renders finish.
 import time
 ready=[r for r in rows if r['index'] not in MOD or MOD[r['index']][0]=='base']
 pending=[r for r in rows if r not in ready]
 result={}
 with cf.ThreadPoolExecutor(max_workers=4) as pool:
  for p,r in pool.map(export,ready):result[r['index']]=(p,r);print(r['index'],r['v14_kind'],flush=True)
  deadline=time.time()+360
  while pending:
   step=[r for r in pending if (R/MOD[r['index']][0]).exists()]
   if not step:
    if time.time()>deadline:raise RuntimeError('Render timed out')
    time.sleep(2);continue
   for p,r in pool.map(export,step):result[r['index']]=(p,r);print(r['index'],r['v14_kind'],flush=True)
   pending=[r for r in pending if r not in step]
 clips=[result[i][0] for i in range(len(rows))];plan=[result[i][1] for i in range(len(rows))]
 (R/'shot_plan14.json').write_text(json.dumps(plan,indent=2,ensure_ascii=False))
 (E/'concat.txt').write_text(''.join(f"file '{p.resolve()}'\n" for p in clips))
 run(['-f','concat','-safe','0','-i',E/'concat.txt','-c','copy',E/'picture.mp4'])
 run(['-i',E/'picture.mp4','-i',BASE,'-map','0:v','-map','1:a:0','-map','1:s:0','-c','copy','-t','300','-movflags','+faststart','-metadata','title=La Mécanique du Réel | Airport V14',OUT]);print(OUT,flush=True)
if __name__=='__main__':main()
