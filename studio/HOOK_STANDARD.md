# REAL Studio · Standard d'accroche 1.0

Adaptation originale des idées de Kallaway, [How to create hooks better than 99% of people](https://youtu.be/nok9rnFQcb4), à la vulgarisation et au documentaire. Ce sont des heuristiques de création, pas des lois scientifiques ni une promesse de viralité.

## 1 — Avant d'écrire : visual first
- Définir le public, sa question, le bénéfice (comprendre, résoudre, se divertir) et la promesse exacte. Aligner titre/miniature avec le contenu réel.
- Sélectionner d'abord le plan spectaculaire mais compréhensible, disponible/licite ou réalisable. Préférer un phénomène réel lorsqu'il illustre précisément la phrase, sinon coupe, visualisation, animation ou schéma identifié comme tel. Si aucun plan fort ne fonctionne, changer l'angle; pas de motion décorative.
- Montrer ce visuel dès l'ouverture : mouvement lisible, pas de chaos. Préparer au minimum trois accroches distinctes sur le même sujet. Comparer visuel, contraste, effort et valeur; expliquer le choix.

## 2 — Construire la curiosité
Contexte clair (le sujet + pourquoi il me concerne) → rupture (attente, problème, paradoxe) → retournement (nouvelle piste qui mérite une explication). Le contraste peut être explicite ou évident à l'image; pas de « mais » forcé. Une phrase peut suffire si les trois fonctions sont remplies. Un mini-cycle résout une question puis déclenche la suivante; ne pas empiler des promesses sans réponse.

Les six familles à tester et combiner :
- Visionnaire : aujourd'hui vs demain; distinguer hypothèse et certitude.
- Expérimentateur : démonstration concrète, observée ou simulation signalée.
- Professeur : rendre un mécanisme ou une décision compréhensible.
- Magicien : image/mouvement inattendu et lisible, combinable avec les autres.
- Enquêteur : révéler un détail méconnu à partir de preuves.
- Contradicteur : ancienne croyance vs réalité documentée, sans homme de paille.

Les ingrédients : sujet explicite, action, résultat concret, contraste; preuve et temps uniquement quand utiles et justifiés. Employer des termes simples, phrases courtes et actives; une analogie culturelle ou quotidienne peut faciliter l'entrée. Pour un sujet technique, viser une compréhension sans prérequis (niveau enfant de dix ans, sans sacrifier la précision). Bénéfice spectateur avant jargon ou présentation de la chaîne.

## 3 — Réalisation : quatre pistes synchronisées
Construire un mini-storyboard horodaté phrase par phrase :
| Piste | Exigence |
|---|---|
| Image | Le mécanisme ou fait concret annoncé est visible au bon moment; le mouvement guide le regard. |
| Voix | Sujet + contraste compréhensibles immédiatement, rythme staccato au début puis variation naturelle. |
| Texte | 3–5 mots lisibles par accent si utile; ne pas surcharger ni répéter chaque phrase, hors sous-titres d'accessibilité. |
| Son | Musique/effets au service du sens et en synchronisation; jamais au détriment de la voix. Le silence peut être intentionnel. |

Chronologie indicative REAL Studio : Short, sujet au plus tard à 2 s (viser 0–1 s) et première valeur à 4 s; long format, sujet au plus tard à 5 s et première valeur à 30 s (viser bien avant). Pour les deux, visuel clé dans la première seconde. Une première valeur est une info, preuve ou image qui apprend quelque chose, pas une annonce que la vidéo va apporter de la valeur. Raccourcir toute introduction ou supprimer les préambules. Chaque question ouverte doit avoir une réponse avant la fin.

## 4 — Revue réelle et décision
Faire trois passes du pilote : sans audio (compréhension du sujet, contraste et texte), voix seule (clarté et densité), ensemble (cohérence avec image, texte, son). Tester aussi sur écran mobile et vérifier les faits, nuances, droit d'usage, correspondance titre/miniature et paiement de la promesse dans le scénario. Pour un pilote partiel, préciser le payoff prévu et le revérifier dans le master avant publication. Une validation sur fichier modifié est caduque.

Les quatre défauts qui bloquent :
- Retard : sujet ou première valeur trop tardifs.
- Confusion : interprétations multiples, jargon, ou image mal alignée.
- Irrelevance : pas de raison pour le public ciblé de continuer.
- Désintérêt : aucune tension, comparaison, surprise ou question.

### Barème interne, sur 10
| Axe | Poids |
|---|---:|
| Clarté immédiate | 15 % |
| Pertinence pour le public | 10 % |
| Contraste et curiosité | 20 % |
| Impact du premier visuel | 15 % |
| Alignement image, voix, texte, son | 20 % |
| Rythme et première valeur | 10 % |
| Promesse tenue et exactitude | 10 % |

Chaque note doit être justifiée par un extrait/instant, observation ou preuve. Objectif global ≥9,5, aucun axe <9. Les quatre défauts et contrôles non réalisés bloquent. Aucun modèle automatique ne peut certifier ces notes ni prédire la viralité.

## 5 — Utilisation
Depuis la racine du dépôt :
```sh
python3 studio/hook_gate.py init --format short hook.json
# compléter hook.json avant la conception, format long pour un épisode
python3 studio/hook_gate.py check hook.json
python3 studio/hook_gate.py digest pilote.mp4
# après vraie revue du pilote : remplir review, durée, hash et preuves
python3 studio/hook_gate.py check hook.json --stage pilot --pilot pilote.mp4 --report hook_qa.json
python3 -m unittest discover -s tests -p 'test_hook_gate.py'
```
Code 0 = critères du stade remplis, 1 = révision, 2 = entrée illisible. Le fichier de test vierge échoue volontairement. Les déclarations factuelles, l'alignement audiovisuel, les scores et la durée sont saisis par le relecteur; le script vérifie leur présence et cohérence, pas leur véracité. Le hash lie la revue au fichier mais ne prouve pas qu'il a été visionné. Les archives existantes ne sont pas réécrites. Les anciens scripts individuels n'appellent pas automatiquement le gate; tout **nouveau** workflow doit l'appeler via AGENTS.md et production_gate.py.

## 6 — Mesure après publication
Quand les données propres à la chaîne sont disponibles, comparer Shorts à des Shorts de durée et ancienneté proches (vu vs balayé, rétention initiale et durée moyenne); longues vidéos à des longues de sujet/âge proches (CTR séparé de la rétention à 30 s, durée moyenne, décrochements). Identifier l'hypothèse du hook et ce que disent réellement les données. Ne pas attribuer une différence au seul hook sans contrôler contexte et packaging. Itérer les futurs épisodes; aucune promesse de résultats.
