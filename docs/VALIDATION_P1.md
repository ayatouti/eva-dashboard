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
