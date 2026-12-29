# Contrat d'interfaces – Tableau de bord EVA

**Version 0.1** — Ce document est la référence commune de l'équipe. Tout changement (nom de topic, type, unité) passe par P1 et fait monter la version.

## 1. Règles générales

- Ubuntu 24.04 + **ROS 2 Jazzy**, Python 3.
- QoS par défaut de rclpy : `RELIABLE`, profondeur 10.
- **Un seul propriétaire par topic** (colonne « Publie »). On ne publie pas sur un topic qui n'est pas le sien, sauf `/hmi/mode_request` (publié par plusieurs sources, voir plus bas).
- Unités : vitesse en **km/h**, distances en **mètres**, température en **°C**, tension en **V**, batterie en **fraction 0.0 – 1.0** (convention ROS, pas 0–100).
- Repère de la scène : `base_link` = repère du véhicule, **x vers l'avant, y vers la gauche**, origine au véhicule.

## 2. Topics

| Topic | Type | Publie | S'abonnent | Fréquence | Contenu |
|---|---|---|---|---|---|
| `/vehicle/speed` | `std_msgs/Float32` | `vehicle_sim` (P2) | dashboard (P4), latence (P6) | 20 Hz | Vitesse en km/h, ≥ 0 |
| `/vehicle/battery` | `sensor_msgs/BatteryState` | `vehicle_sim` (P2) | dashboard | 1 Hz | `percentage` (0–1), `voltage` (V), `temperature` (°C) |
| `/vehicle/mode` | `std_msgs/String` | `vehicle_sim` (P2) | dashboard, latence (P6) | 5 Hz **et** à chaque changement | **Mode réellement actif** : `MANUAL`, `ASSISTED` ou `AUTONOMOUS` |
| `/vehicle/alert` | `std_msgs/String` | `vehicle_sim` (P2) | dashboard | à l'événement | Format `NIVEAU\|texte`, NIVEAU ∈ `INFO`, `WARNING`, `CRITICAL` |
| `/planning/path` | `nav_msgs/Path` | `scene_sim` (P3) | dashboard / carte | 2 Hz | Trajectoire planifiée, `frame_id = base_link` |
| `/perception/obstacles` | `geometry_msgs/PoseArray` | `scene_sim` (P3) | dashboard / carte | 10 Hz | Position (x, y) des obstacles, `frame_id = base_link` |
| `/hmi/mode_request` | `std_msgs/String` | dashboard (P4), `voice_cmd` (P5) | `vehicle_sim` (P2), latence (P6) | à l'événement | Mode **demandé** : `MANUAL`, `ASSISTED` ou `AUTONOMOUS` |
| `/hmi/emergency_stop` | `std_msgs/Bool` | dashboard (P4) | `vehicle_sim` (P2) | à l'événement | `true` = arrêt d'urgence logiciel, `false` = réarmement |
| `/hmi/voice_text` | `std_msgs/String` | `voice_cmd` (P5) | dashboard (P4) | à l'événement | Dernière phrase reconnue (retour visuel) |

## 3. Règles de comportement

1. **Demande ≠ ordre.** L'interface et la voix publient une *demande* sur `/hmi/mode_request`. Seul `vehicle_sim` (futur module de contrôle) décide.
2. **L'écran affiche `/vehicle/mode`**, jamais le mode demandé.
3. `vehicle_sim` **refuse** une demande dans ces cas, et publie une alerte `WARNING` :
   - mode inconnu ;
   - arrêt d'urgence actif ;
   - `AUTONOMOUS` avec batterie < 15 %.
4. Batterie < 20 % → alerte `WARNING`. En `AUTONOMOUS` sous 15 % → retour automatique à `ASSISTED` et alerte `CRITICAL`.
5. Arrêt d'urgence logiciel → vitesse ramenée à 0, mode `MANUAL`, alerte `CRITICAL`.
6. **Sur le banc EVA réel**, un arrêt d'urgence **physique**, indépendant du logiciel, doit toujours rester à portée de main. Le bouton à l'écran ne le remplace pas.

## 4. Interface Python entre P3 et P4

La carte est un widget Qt fourni par P3 (`eva_dashboard/map_widget.py`) et intégré par P4 :

```python
MapWidget.set_path(points)        # points = [(x, y), ...] en mètres, repère base_link
MapWidget.set_obstacles(points)   # idem
```

## 5. Tester sa brique seul (sans les autres)

Terminal 1 : lancer votre nœud. Terminal 2 : une des commandes ci-dessous.

**P4 (dashboard) – simuler le véhicule à la main :**

```bash
ros2 topic pub -r 10 /vehicle/speed std_msgs/msg/Float32 "{data: 42.0}"
ros2 topic pub -r 5  /vehicle/mode  std_msgs/msg/String  "{data: 'AUTONOMOUS'}"
ros2 topic pub -r 1  /vehicle/alert std_msgs/msg/String  "{data: 'WARNING|Test alerte'}"
```

**P2 (vehicle_sim) – simuler l'interface :**

```bash
ros2 topic pub --once /hmi/mode_request std_msgs/msg/String "{data: 'AUTONOMOUS'}"
ros2 topic pub --once /hmi/emergency_stop std_msgs/msg/Bool "{data: true}"
ros2 topic echo /vehicle/mode
ros2 topic echo /vehicle/alert
```

**P5 (voix) – vérifier ce qui sort :**

```bash
ros2 topic echo /hmi/mode_request
ros2 topic echo /hmi/voice_text
```

**P3 (scène) :**

```bash
ros2 topic echo /perception/obstacles
ros2 topic hz /planning/path
```

**Outils généraux :** `ros2 topic list`, `ros2 topic hz <topic>`, `ros2 topic delay <topic>` (nécessite un header), `rqt_graph`, `rqt_plot`.

## 6. Évolution du contrat

- Toute demande de changement : message à P1 avec le topic, l'ancien et le nouveau format, et la raison.
- P1 met à jour ce fichier, incrémente la version et prévient l'équipe.
- Quand les vrais modules EVA seront branchés, leurs topics seront ramenés à ces noms avec des *remappings* dans le fichier de lancement, sans toucher au code du dashboard.

## 7. Historique

| Version | Date | Changement |
|---|---|---|
| 0.1 | – | Version initiale |
