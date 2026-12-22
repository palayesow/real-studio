# REAL Studio — Langage de commandes (v1.0)

Glossaire conversationnel pour les vidéos longues, les Shorts et les pilotes, en français ou anglais. Ces commandes sont des raccourcis de demande à l'assistant; elles ne sont pas une CLI de production autonome. Le code de contrôle existant est appelé quand il s'applique et est accessible.

## Syntaxe

`realstudio /commande[+option...] [sujet, projet, instructions libres]` (alias `RS`, insensible à la casse pour le préfixe et la commande).

Exemples :
- `RS /research+check moteurs hybrides Toyota — marché FR`
- `RS /hook+check Hybrides V17`
- `RS /hook-pilot+check Hybrides V17 — reprendre le hook approuvé`
- `RS /storyboard+fix épisode F1 — 16:9, FR, 12 minutes`
- `RS /check hook, illustrations — version V17`
- `RS /full+check Mercure — format=long, langue=FR, durée=12 min`

Accepter instructions libres et paramètres facultatifs : format=short|long, langue=fr|en, durée, version, public, cible ou objectif, résolution/aspect et voix selon le projet. Hériter des décisions validées dans le projet explicitement désigné ou en cours; ne pas sélectionner silencieusement un projet ambigu. Si un prérequis indispensable est absent, le retrouver dans les fichiers accessibles ou demander le minimum nécessaire. Ne jamais inventer de fichier, pièce jointe, source, rendu, accès ni résultats. Les demandes courtes n'annulent pas les autres contraintes de production.

## Modificateurs combinables

| Option | Effet |
| --- | --- |
| +check | Exécuter les contrôles applicables et produire un rapport avec preuves, grille, scores justifiés, non-vérifié et décision. Ne pas changer un fichier existant sans demande de correction. |
| +fix | Corriger les défauts détectés dans une nouvelle version, puis contrôler à nouveau. Poursuivre raisonnablement jusqu'au seuil ou expliquer ce qui bloque. |
| +compare | Comparer plusieurs solutions originales, ou plusieurs versions explicitement désignées, avec une même grille et un choix motivé. |
| +brief | Livrer une synthèse actionnable, sans omettre les limites ou le statut de validation. |
| +deep | Approfondir la recherche, les preuves et les détails sans changer les permissions ni acheter des crédits. |

Les options se cumulent (ex. /hook+check+fix). Chaque commande de conception ou production applique **par défaut** les standards REAL Studio pertinents. +check demande le rapport détaillé; +fix autorise la révision et le retest. Aucun modificateur ne change les autorisations de publication, d'achat, de partage, de licence, ni les étapes déjà validées contre la volonté de l'utilisateur.

## Commandes — du sujet au master

| Étape | Commande | Livrable |
| --- | --- | --- |
| 1. Opportunité | /ideas | Idées originales, potentiel de demande, angles et faisabilité. |
| 1. Recherche | /research | Dossier sourcé : faits, incertitudes, questions du public, terminologie, pistes visuelles. |
| 1. Concurrence | /competitors | Comparatif des références et des vidéos pertinentes : titres, miniatures, angles, storytelling, illustrations et ce que les données permettent d'établir; opportunités non couvertes. |
| 1. Audience | /audience | Public, besoins, commentaires et questions authentiques paraphrasés/sourcés, objections, attentes et promesse. Distinguer entre réel et exemple fictif. |
| 2. Positionnement | /angle | Angles alternatifs, point de vue éditorial, promesse centrale, question dramatique, titre de travail, choix justifié. |
| 2. Packaging | /packaging | Titres et miniatures originaux, candidats A/B, promesse et correspondance avec la vidéo. Propositions, pas changement sur YouTube. |
| 2. Accroche | /hook | Minimum trois variantes motivées, meilleur hook écrit, visuel clé, quatre pistes synchronisées, bonnes pratiques utilisées et grille conceptuelle; +check détaille le contrôle point par point. |
| 2. Pilote d'accroche | /hook-pilot | MP4 de l'accroche réelle si outils/ressources disponibles, voix/image/texte/son, durée appropriée et preuve de contrôle du pilote. Si impossibilité, signaler le manque sans présenter un storyboard comme vidéo. |
| 3. Narration | /story | Architecture narrative complète : promesse, questions, progression, contrastes, enjeux, climax, payoff et transitions. |
| 3. Script | /script | Script voix off avec chapitres, scènes, rythme, transitions, boucles et preuves. FR/EN adaptés au public si demandé, pas simple traduction mécanique. |
| 3. Révision | /script-check | Audit ligne par ligne du script, faiblesses, notes et corrections proposées. Alias /check script. |
| 4. Storyboard | /storyboard | Découpage scène par scène, voix, visuel exact, texte, son, timing, intention, transitions et besoins d'assets. |
| 4. Illustrations | /visuals | Plan visuel phrase par phrase avec références, type d'asset et justification; pour la version disponible, évaluer la correspondance réelle et les défauts. |
| 4. Ressources | /assets | Inventaire des assets réutilisables, manquants, provenance, licences, crédits et options de production. Aucun achat sans autorisation. |
| 4. Démonstration | /scene-pilot | Rendu MP4 d'une scène ou d'un mécanisme explicitement choisi : coupe, rayon X, expérience, simulation ou scène réelle selon le besoin. |
| 5. Pilote | /pilot | Extrait représentatif réellement produit et rendu : hook + suite ou premières scènes définies, audio, images, transitions; noter les limites. |
| 5. Voix et son | /voice | Voix off et/ou mix selon le brief et les moyens autorisés; vérifier prononciation, diction, volume, silences et synchronisation. |
| 5. Production | /produce | Produire et assembler l'épisode selon les étapes validées (montage de travail visionnable, pas automatiquement un master validé). |
| 6. Relecture | /review | Salle de revue ou support de remarques sur la version précise; conserver notes horodatées, état et exports si les outils le permettent. |
| 6. Correction | /revise | Appliquer les remarques utilisateur et les corrections convenues à une nouvelle version, vérifier les changements et les régressions. |
| 6. Master | /final | Master complet de la vidéo, contrôles réels et fichiers convenus (MP4, SRT, rapport de QA, crédits selon brief); livrer une version non validée explicitement si un contrôle manque. |
| 7. Déclinaisons | /shorts | Proposer des Shorts originaux à partir du long ou du sujet, hooks autonomes, titres, angles, et rendus si demandés et possibles. |
| 7. Publication | /publish-kit | Dossier de publication : titres A/B, miniatures, description, chapitres, mots-clés, sous-titres et crédits, selon format. Aucun changement public. |
| 7. Publication | /publish | Préparer/mettre en œuvre la publication uniquement après autorisation applicable sur chaîne cible, version exacte, titres/miniatures/visibilité et horaire; respecter les règles des outils. |
| 8. Apprentissage | /analytics | Données accessibles de la chaîne : CTR, impressions, vu/balayé, rétention et décrochages comparés à des vidéos pertinentes; proposer hypothèses et actions, pas de causalité gratuite. |
| Transversal | /check | Audit du périmètre précisé (hook, script, storytelling, illustrations, audio, montage, faits, final) ; sans précision, Full Quality Gate. |
| Transversal | /full | Cycle complet de la recherche au master, en conservant les jalons de validation nécessaires (angle/hook, pilote, master). Ne pas publier. |
| Transversal | /status | Résumé des versions, livrables disponibles, validations, blocages et prochaine action. |
| Transversal | /help | Afficher le glossaire à jour. |

## Contrôle et rapport d'audit

Avant toute production, consulter le standard Hook Gate, le gate illustration et les autres standards à jour du dépôt. Pour /hook : le choix du visuel précède le script; au moins trois variantes couvrent les six familles pertinentes, puis sélection motivée. Distinguer note de concept (sur texte/plan; certaines dimensions audiovisuelles restent non vérifiées) et validation pilote (fichier exact examiné et hash). Tenir les notes et manifestes réels dans le dossier privé, non dans le dépôt public. Utiliser `studio/hook_gate.py`, `studio/illustration_gate.py` et `studio/production_gate.py` aux stades concernés.

**Full Quality Gate** (alias /check ou /check full) : revue éditoriale et technique de toutes les dimensions applicables. Vérifier les axes ci-dessous et ajouter les critères spécifiques au format et au contenu. Les autres axes ne sont pas, à ce stade, des programmes certifiant automatiquement une qualité narrative.

| Dimension | Exigence de revue |
| --- | --- |
| Demande / audience | Question réelle, public identifié, valeur distincte; références vérifiées. |
| Recherche / faits | Sources et limites, affirmations chiffrées justifiées, simulations identifiées, pas d'invention. |
| Packaging | Promesse du titre/miniature et hook cohérents, sans clic trompeur, payoff effectif. |
| Hook | Règles, défauts bloquants et barème exact du standard Hook Gate. |
| Storytelling / rétention | Progression de questions et réponses, tension, émotion justifiée, obstacles, variation, relances et climax; chaque scène a une fonction et apporte de la valeur. |
| Pédagogie | Explication accessible, concepts introduits au bon moment, analogies justes, réponse complète. |
| Illustration | Correspondance précise narration/visuel, mécanismes visibles, réalisme et cohérence, droits et crédits; gate illustration. |
| Audio / montage | Voix intelligible, synchronisation, respirations, transitions utiles, lisibilité mobile, immersion sans distraction. |
| Master | Export conforme au brief, intégrité, son, durée et proportions, absence de défaut bloquant; relecture de l'ouverture et vérification du payoff final. |

Pour un audit, livrer :
1. Nom/version exacte, stade, périmètre, sources et fichier visualisé (si disponible).
2. Pour **chaque pratique applicable**, tableau `Critère | Application concrète | Preuve / timecode | Statut | Note /10`. Statuts : réussi, à revoir, non vérifié, non applicable (motivé). Une note qualitative doit être justifiée; ne jamais noter un élément audiovisuel non visionné comme réussi.
3. Score global pondéré du hook si les critères sont évalués et décision suivant le Hook Gate; notes éditoriales par axe pour les autres dimensions. Objectif de production ≥9,5/10, chaque axe critique ≥9/10 et aucun défaut bloquant; ne pas calculer une moyenne globale définitive si des axes critiques sont non vérifiés. Les notes de concept sont provisoires. Aucune prévision de viralité.
4. Liste des risques, corrections prioritaires et version suivante. Avec +fix, appliquer, vérifier le nouveau rendu, et indiquer avant/après lorsque les deux notes sont réellement fondées.
5. Verdict: concept à réviser, concept prêt pour pilote, pilote à réviser/prêt pour validation, master à réviser/prêt pour validation. Ne pas confondre revue interne et accord de publication.

Pour /hook-pilot, /scene-pilot, /pilot, /produce et /final, une promesse de production n'est pas un livrable : inspecter le fichier rendu et fournir un lien vérifié. Conserver les notes et retours utilisateur; aucune nouvelle version n'écrase une version approuvée sans demande.

Les familles de hook, les scores et les limites de contrôles doivent suivre [HOOK_STANDARD.md](HOOK_STANDARD.md). En cas d'évolution, privilégier les instructions à jour de ce dépôt; /help affiche les nouvelles commandes. Ne jamais faire passer une convention de chat pour une commande native ni une revue qualitative pour une certification automatique.
