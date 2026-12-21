# Airport V6 — pilote zéro achat
Pilote de deux minutes pour La Mécanique du Réel. Branch `airport-v6-pilot`; aucune publication YouTube ni achat.

## Reproduire
1. Exécuter Airport V6 free resources (workflow déclenché par le fichier dédié). Décompresser l'artefact dans `pilot/` pour obtenir les WAV, `cc0/` et `arrival.webm`.
2. Créer `pilot/frames`, exécuter `blender -b --factory-startup --python pilot/render_v6.py` (Blender local 4.3.2 sans OIDN) ou le workflow bpy 4.5.0 avec Pillow. Le workflow CI active son débruiteur OpenImageDenoise.
3. Dépendances montage: Python, Pillow, numpy, FFmpeg et DejaVu Sans. `python pilot/diagrams.py`, puis `python pilot/montage_v6.py`.
4. Contrôler duration, codecs, 24 images, intégrité des fichiers, niveau audio. 
   
## Provenance
- Code et valise procédurale: Airport V5 du dépôt, enrichis en V6.
- Carousel: Grab3D https://grab3d.com/models/baggage-carousel/ (metadata API `CC0-1.0`). Importé dans la scène; stylisé.
- Sol: https://polyhaven.com/a/hangar_concrete_floor (CC0). Manifest SHA-256 vérifié à la collecte.
- Extrait réel: Benoît Prieur, Aéroport international Sir-Seewoosagur-Ramgoolam (bagages), 12 février 2018, CC0 1.0 Universal, https://commons.wikimedia.org/wiki/File:A%C3%A9roport_international_Sir-Seewoosagur-Ramgoolam_(bagages).webm ; SHA-1 0934a53ec72f5508af3d0fd8c6293f957b3c4470. Extrait muet recadré, crédit intégré.
- Narration originale, voix de travail eSpeak NG locale sur runner public, aucun appel TTS payant.
- Bande originale synthétisée en Python, aucun morceau tiers.
- Sources pédagogiques: https://www.iata.org/en/programs/ops-infra/baggage/baggage-tracking/ et https://www.tsa.gov/sites/default/files/checked_baggage_roadmap.pdf. Le parcours et la coupe sont des reconstitutions conceptuelles; ils ne décrivent pas une installation particulière. 

## Limites
Animatique: mouvements de caméra simulés en montage depuis deux rendus 3D par séquence, diagrammes 2D animés, extrait vidéo réel. Pas de mouvements 3D continus à 24 i/s; voix robotique provisoire; qualité preview non photoréaliste. La version publique devra améliorer les modèles, les environnements, les transitions et la voix. Aucune dépense sans validation du pilote.
