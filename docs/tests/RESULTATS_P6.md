# Resultats des tests - tache P6

- Date : 30/12/2026
- Environnement : WSL2, Ubuntu 24.04, ROS 2 Jazzy, systeme simule
- Lancement : `ros2 launch eva_dashboard eva.launch.py` (sans la voix)

## 1. Latence demande de mode -> confirmation

Commande : `ros2 run eva_dashboard latency_probe --ros-args -p trials:=30`

| Essais | Reponses | Min | Moyenne | p95 | Max | Objectif < 50 ms |
|---|---|---|---|---|---|---|
| 30 | 30 | 1,18 ms | 2,52 ms | 4,33 ms | 4,86 ms | Atteint |

Cette mesure porte sur la boucle ROS 2. Elle ne mesure pas le temps d'affichage a l'ecran.

## 2. Frequences des topics

Une mesure de 20 s par topic avec `ros2 topic hz`.

| Topic | Attendue | Mesuree | Plus grand ecart | Resultat |
|---|---|---|---|---|
| /vehicle/speed | 20 Hz | 20,00 Hz | 0,30 s | Moyenne conforme |
| /vehicle/mode | 5 Hz | 4,36 Hz | 2,93 s | A verifier |
| /perception/obstacles | 10 Hz | 8,57 Hz | 3,10 s | A verifier |
| /planning/path | 2 Hz | 2,00 Hz | 0,50 s | Conforme |
| /vehicle/battery | 1 Hz | 0,91 Hz | 3,69 s | A verifier |

Point ouvert : des coupures d'environ 3 a 4 s apparaissent sur trois topics. Un essai
precedent sur /vehicle/mode montrait aussi une coupure (3,05 s). La cause n'est pas
identifiee (systeme, WSL2 ou outil de mesure). A repeter avant de conclure.

## 3. Arret d'urgence logiciel

| Test | Resultat | Source |
|---|---|---|
| Activation (alerte CRITICAL) | OK | journal de cette session |
| Rearmement | OK | journal de cette session |
| Demande de mode refusee pendant l'arret | OK | journal du test P4 |
| Vitesse ramenee a 0 | OK | observation lors du test P4 |

Le temps d'arret n'a pas ete mesure.

## 4. Non teste

- Latence des donnees continues et du rendu a l'ecran
- Commande vocale
- Ergonomie avec des utilisateurs
- Banc vehicule reel

## 5. Mesures complementaires (30/12/2026, latency_probe etendu)

| Mesure | N | Moyenne | p95 | Max |
|---|---|---|---|---|
| Demande -> confirmation | 30 | 1,89 ms | 2,59 ms | 5,45 ms |
| Intervalle entre vitesses (attendu 50 ms) | 100 | 50,00 ms | 51,10 ms | 52,00 ms |
| Dessin de la vitesse | 100 | 0,94 ms | 1,56 ms | 9,15 ms |
| Dessin de la carte | 100 | 1,01 ms | 1,88 ms | 5,80 ms |

Le dessin est mesure dans une fenetre de test avec le tableau de bord de la branche
p6-validation. L'ecran physique et le trajet complet capteur -> ecran ne sont pas compris.
Aucune coupure de vitesse sur cet essai court (environ 5 s) : le point ouvert de la
section 2 reste a verifier.
Donnees brutes : mesures.csv. Graphique : graphique.svg.
La section 4 est mise a jour par cette section pour le dessin Qt.
Ergonomie : fiche prete (FICHE_ERGONOMIE.md), essais non realises.
