"""Phrase-to-shot audit. Timings from the existing SRT, not forced-aligned audio."""
import re,json,csv
from pathlib import Path
R=Path(__file__).parent; S=Path('/mnt/data/Airport_V13_FR.srt')
def sec(s):
 h,m,x=s.replace(',','.').split(':');return 3600*int(h)+60*int(m)+float(x)
cues=[]
for block in S.read_text().strip().split('\n\n'):
 lines=block.splitlines();a,b=lines[1].split(' --> ');cues.append((int(lines[0]),sec(a),sec(b),' '.join(lines[2:])))
# Human storyboard targets by cue; each describes the actual desired observable proof.
G=[
 (1,2,'Tapis en mouvement puis vide, absence de valise rouge'),
 (3,5,'Divergence passager/bagage sans révéler le point de rupture puis retour en arrière'),
 (6,8,'Pesée, balance et valeur fictive 18 kg'),
 (9,10,'Étiquette imprimée, reçu détenu par le passager'),
 (11,12,'Identifiant du bagage relié à un dossier et non à un visage'),
 (13,14,'Rideau, passage vers caméra subjective'),
 (15,17,'Déplacement du bagage sur rouleaux et moteurs, continuité spatiale'),
 (18,20,'Vue d’ensemble des tapis et circuits convergents'),
 (21,22,'Deux bagages associés à deux itinéraires'),
 (23,26,'Étiquette et numéro, relation numéro/dossier du voyage'),
 (27,28,'Deux valises suivent un tapis puis bifurquent physiquement'),
 (29,30,'Entrée vers le contrôle, sans détails de fonctionnement sensibles'),
 (31,34,'Reconstitution générique d’un contrôle volumique, signalée comme telle'),
 (35,36,'Explication visuelle de la reconstruction à partir de plusieurs angles'),
 (37,40,'Représentation du contenu et examen complémentaire par agent'),
 (41,45,'Retour au réseau; identification, décision, orientation; couleur non déterminante'),
 (46,50,'Étiquette repliée, détour fictif et intervention humaine (sans détail de contournement)'),
 (51,53,'Identité rétablie; nouveau problème : départ pas encore prêt'),
 (54,57,'Bagage immobile puis libéré dans le stockage, temps + destination'),
 (58,60,'Tarmac, transport et chargement direct ou conteneur'),
 (61,62,'Répartition de masse dans le plan de chargement générique'),
 (63,65,'Avion décolle; valise et passager voyagent ensemble'),
 (66,69,'Correspondance; déchargement et changement de circuit'),
 (70,74,'Deux parcours séparés, départ du second avion, point de rupture fictif'),
 (75,76,'Retour au tapis vide et question de localisation'),
 (77,80,'Quatre étapes de suivi IATA illustrées, événements activés à la narration'),
 (81,86,'Trace d’événement plutôt que GPS; dernière trace ≠ preuve d’absence de chargement'),
 (87,91,'Dossier, reçu, itinéraire; contacter le service bagages et conserver la référence'),
 (92,96,'Réacheminement, attente, retrouvailles et reçu comme lien'),
 (97,100,'Retour au comptoir et rideau puis conclusion des deux parcours')
]
# Explicit limits keyed by cue (do not certify all visuals without watching and listening).
limits={3:'Carte de trajets en V13; la phrase commence encore sur le tapis.',8:'Valeur ajoutée en carton, balance non lisible.',9:'Plan d’étiquette; action d’impression non démontrée de façon continue.',10:'Reçu distingué par libellé, pas de prise réelle de la main.',16:'Moteurs présents mais peu détaillés.',20:'Flux convergents génériques, pas de comptoir identifiable.',30:'Vues de principe seulement.',37:'Examen humain non filmé en détail.',38:'Pas de démonstration physique continue du volume.',42:'Lecture signalée, pas de capture instrumentale.',46:'Illustration fixe du repli; aucune preuve d’un vrai cas.',49:'Procédure montrée de façon schématique.',52:'Transition stockage partiellement anticipée.',59:'Les conteneurs ULD ne disposent pas d’un plan distinct suffisamment clair.',60:'Chargement direct illustré, comparaison ULD incomplète.',61:'Schéma illustratif, pas un calcul de centrage.',67:'Pas de vrai plan passager à la porte.',68:'Vue de déchargement fixe; action peu explicite.',73:'Départ montré, fermeture réelle de la porte non visible.',75:'Tapis en mouvement, pas une preuve de tapis vide continu.',85:'Graphique prudent, mais aucune vraie donnée de suivi.',92:'Reconstitution de stockage réutilisée pour réacheminement.',95:'Le reçu revient par montage, pas en main dans une scène continue.',98:'Reprise du rideau précédent.',100:'Conclusion graphique reprise.'}
plan=json.loads((R/'shot_plan14.json').read_text())
out=Path('/mnt/data/Airport_V14_Audit_100_segments.csv')
with out.open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,delimiter=';');w.writerow(['Segment','Début (s)','Fin (s)','Narration','Preuve visuelle attendue','Plans V14 (numérotation 1–54)','Type de modification','Réserve / test à faire'])
 for n,a,b,t in cues:
  r=[x for x in plan if min(b,x['end_frame']/24)>max(a,x['start_frame']/24)]
  goal=next(x[2] for x in G if x[0]<=n<=x[1]);k=' + '.join(dict.fromkeys(x['v14_kind'] for x in r))
  w.writerow([n,round(a,3),round(b,3),t,goal,', '.join(str(x['index']+1) for x in r),k,limits.get(n,'Correspondance éditoriale à confirmer à l’écoute; repères issus du SRT.')])
print(len(cues),'segments',out)
