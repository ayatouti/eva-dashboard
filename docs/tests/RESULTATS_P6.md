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
