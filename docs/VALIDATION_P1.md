# EVA Unit 7 - Validation initiale ROS 2

Responsable : Aya Touti (P1)
Date : 29/12/2026

## 1. Validation de l'environnement

| Test | Resultat |
|---|---|
| Ubuntu 24.04 LTS | OK |
| ROS 2 Jazzy | OK |
| Compilation colcon | OK |
| Lancement du dashboard | OK |
| Visualisation rqt_graph | OK |

## 2. Validation des frequences

| Topic | Attendue | Mesuree | Resultat |
|---|---|---|---|
| /vehicle/speed | 20 Hz | 20 Hz | OK |
| /vehicle/battery | 1 Hz | 1 Hz | OK |
| /vehicle/mode | 5 Hz | 4.999 Hz | OK |
| /planning/path | 2 Hz | 2 Hz | OK |
| /perception/obstacles | 10 Hz | 10 Hz | OK |

## 3. Validation des types de messages

| Topic | Type | Resultat |
|---|---|---|
| /vehicle/speed | Float32 | OK |
| /vehicle/battery | BatteryState | OK |
| /vehicle/mode | String | OK |
| /vehicle/alert | String | OK |
| /planning/path | Path | OK |
| /perception/obstacles | PoseArray | OK |
| /hmi/mode_request | String | OK |
| /hmi/emergency_stop | Bool | OK |
| /hmi/voice_text | String | OK |

## 4. Validation QoS

- Reliability : RELIABLE sur /vehicle/speed.
- Durability : VOLATILE sur /vehicle/speed.
- History : KEEP_LAST selon la configuration du code.
- Depth : 10, verifiee dans les modules Python.

## 5. Tests fonctionnels

| Test | Resultat |
|---|---|
| Reception de la vitesse | OK |
| Reception de la batterie | OK |
| Reception du mode de conduite | OK |
| Affichage des alertes batterie | OK |
| Transmission de l'arret d'urgence | OK |
| Transmission du rearmement | OK |
| Confirmation vitesse nulle pendant l'arret | OK (0.0 km/h) |
| Commande vocale | A valider avec P5 |
| Latence de bout en bout | A valider avec P6 |

## 6. Commandes de verification

    ros2 node list
    ros2 topic list -t
    ros2 topic echo /vehicle/speed
    ros2 topic echo /vehicle/battery
    ros2 topic echo /vehicle/mode
    ros2 topic echo /hmi/emergency_stop
    ros2 topic hz /vehicle/speed
    ros2 topic hz /vehicle/battery
    ros2 topic hz /vehicle/mode
    ros2 topic hz /planning/path
    ros2 topic hz /perception/obstacles
    ros2 topic info /vehicle/speed --verbose
    rqt_graph

## 7. Conclusion

L'architecture ROS 2 initiale est operationnelle.
Les types et les frequences des topics sont conformes
au contrat d'interfaces v0.1.

Les mesures de frequence ne constituent pas une mesure
de latence de bout en bout.

La validation finale sera realisee apres integration
des contributions des six membres.


## 8. Validation complementaire de l'arret d'urgence

- Activation de l'arret d'urgence : OK.
- Deceleration progressive jusqu'a 0.0 km/h : OK.
- Maintien du mode MANUAL : OK.
- Affichage de l'alerte critique : OK.
- Rearmement et reprise de la vitesse : OK.
- Vitesse observee apres rearmement : environ 44 km/h.
- Temps d'arret : reste a mesurer avec P2 et P6.

Ces tests concernent uniquement le vehicule simule.

## Validation apres integration des six parties

Environnement : Ubuntu 24.04, WSL2, ROS 2 Jazzy.
Les six contributions sont integrees dans main.

- Compilation ROS 2 : OK.
- Tests de logique P2 : 7/7.
- Tests unitaires P5 : 11/11.
- Reconnaissance vocale et activation autonome : observees.
- Probleme de batterie oscillante resolu : double instance du simulateur.

### Mesures finales

| Mesure | Moyenne | p95 | Maximum |
|---|---|---|---|
| Commande | 1.77 ms | 2.63 ms | 2.91 ms |
| Intervalle vitesse | 50.01 ms | 50.95 ms | 52.15 ms |
| Dessin vitesse | 0.56 ms | 0.98 ms | 21.38 ms |
| Dessin carte | 1.47 ms | 3.21 ms | 14.18 ms |

Commandes : 30/30 reponses.
Objectif de latence de commande inferieure a 50 ms : atteint.

Donnees brutes : docs/tests/integration_finale/mesures.csv
Graphique : docs/tests/integration_finale/graphique.svg

Limites : mesures en simulation, hors latence de l'ecran physique.
Taux d'erreur vocal, ergonomie utilisateur, essais sur banc reel
et tests vocaux negatifs au microphone a completer.

## Validation vocale avec microphone - 31/12/2026

- Activation avec confirmation : OK.
- Retour vocal en mode manuel : OK.
- Confirmation negative "pas confirmer" : OK (2 essais observes).
- Annulation explicite : OK.
- Activation sans mot de reveil : OK, demande refusee.
- Confirmation apres expiration du delai : OK, ignoree.

Bilan : les six scenarios fonctionnels ont ete observes.
Une campagne repetee reste necessaire pour mesurer le taux
de fiabilite statistique et le taux d'erreur de reconnaissance.


## Verification finale des frequences - 31/12/2026

| Topic | Attendue | Mesuree | Intervalle min | Intervalle max |
|---|---|---|---|---|
| /vehicle/speed | 20 Hz | 19.999 Hz | 48 ms | 53 ms |
| /vehicle/battery | 1 Hz | 1.000 Hz | 997 ms | 1003 ms |
| /vehicle/mode | 5 Hz | 5.000 Hz | 198 ms | 202 ms |
| /perception/obstacles | 10 Hz | 9.999 Hz | 97 ms | 102 ms |
| /planning/path | 2 Hz | 2.000 Hz | 498 ms | 502 ms |

Les cinq frequences sont conformes.
Les interruptions signalees par P6 n'ont pas ete reproduites
durant ces mesures courtes.

