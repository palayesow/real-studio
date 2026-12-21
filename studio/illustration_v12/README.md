# REAL Studio — Airport V12
Pilote d'évaluation, 5:00 / 1080p / 24 i/s. Reconstitution générique, sans achat.
## Installation / reprise
Extraire l'atelier V11 puis cette archive **dans le même dossier parent**, en conservant airport_v8/v10, v11, v12 et pilot. Python 3, NumPy, Pillow, ModernGL + EGL/llvmpipe, FFmpeg/FFprobe. Les fichiers de voix et archives vidéo ne sont pas stockés dans GitHub. L'atelier V11 contient les fichiers de voix, médias et géométrie de base; le clip arrival.webm est dans pilot. Les nouvelles animations sont incluses ici pour éviter tout recalcul.
- illustration.py : moteur temps réel HD, géométrie procédurale et maillage valise précédemment créé avec Blender bpy, ombres projetées, shader métal/rugosité, caméra et annotations de coupe. Aucun modèle commercial.
- graphics12.py : cartes causales animées, trajectoire et points de suivi. Exécution : python graphics12.py.
- montage12.py : plan de montage image, temps hérités de Romain V11; le fichier SRT est conservé. Les nouveaux médias sont déjà rendus.
- sound12.py : bruitages originaux générés localement. finalize12.py ajoute ces bruitages à la piste Romain/mix V11.
- visual_gate12.py : contrôle structural et séparation score éditorial / validation technique.
- Pour reconstruire un plan : python illustration.py <mode> <durée> <fps>; modes pov, network, scanner, scanreveal, sort, storage, release, plane, load, follow, etc. Les coupes sont illustratives, pas des modèles de machines ou avion spécifiques.
- Pour refaire le montage, rendre les ressources manquantes et exécuter montage12.py, sound12.py et finalize12.py. Adapter OUT et ROOT aux chemins locaux si nécessaire.
## Provenance
Les clips réels précédemment documentés V11 sont réutilisés avec leurs crédits à l'écran : Benoît Prieur (Maurice, CC0), Shyamal (Vizag, CC0), LeoTor (Toronto, CC BY 4.0, extrait muet), photo de Dawson45 (Chicago O'Hare, CC0). Illustrations fixes antérieures identifiées à l'écran comme reconstitutions, pas comme archives. Consulter le README V11 pour les liens canoniques. Aucune nouvelle analyse vidéo payante ni génération ElevenLabs.
## Qualité
Le seuil éditorial 9,5/10 et le top 2 sur chaque critère sont des cibles, pas un résultat garanti. La validation structurelle ne démontre pas la rétention, le photoréalisme ni l'excellence auprès de spectateurs.
